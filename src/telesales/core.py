"""Geschäftslogik ohne Framework-Abhängigkeiten.

Die Tool-Wrapper in tools.py sind bewusst dünn — alles Prüfbare liegt hier.
Regeln, die der Code owns (nicht das Modell):

- Preise und Paketdetails kommen ausschließlich aus dem Katalog (PACKAGES).
- Do-Not-Call wird vor jedem Verkaufs-Schritt geprüft; Verkaufs-Tools
  refusieren mit {"error": "do_not_call"}.
- Callback-Buchung ist zweistufig: erst Proposal (Code vergibt die ID),
  dann Buchung nur mit gültiger Proposal-ID und nur für Zukunfts-Termine.
- E-Mail-Adressen werden strukturell validiert.
- Auslassungen bei update_lead erhalten den bisherigen Wert (omission
  preserves); ungültige Enum-Werte werden abgelehnt.

In Produktion: CRM_STUB und PACKAGES durch echte API-Aufrufe ersetzen
(gleiche Signaturen behalten, dann bleiben Tools und Tests unverändert).
"""
from __future__ import annotations

import re
from datetime import datetime, timezone

from .state import VALID_INTEREST_LEVELS, VALID_OUTCOMES, CallbackProposal, LeadState

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

# Stub-Katalog: Fakten, keine Sätze. Preise in EUR.
PACKAGES: tuple[dict, ...] = (
    {
        "id": "basis",
        "name": "Basis",
        "price_eur": 299,
        "runtime_days": 30,
        "features": ["1 Stellenanzeige", "30 Tage Laufzeit", "Standard-Platzierung"],
    },
    {
        "id": "premium",
        "name": "Premium",
        "price_eur": 799,
        "runtime_days": 30,
        "features": [
            "3 Stellenanzeigen",
            "30 Tage Laufzeit",
            "Top-Platzierung",
            "Social-Media-Teaser",
        ],
    },
    {
        "id": "premium_plus",
        "name": "Premium Plus",
        "price_eur": 1490,
        "runtime_days": 60,
        "features": [
            "10 Stellenanzeigen",
            "60 Tage Laufzeit",
            "Top-Platzierung",
            "Social-Media-Teaser",
            "Persönlicher Ansprechpartner",
        ],
    },
)

# Stub-CRM: Key = normalisierter Firmenname.
CRM_STUB: dict[str, dict] = {
    "acme gmbh": {
        "company_name": "Acme GmbH",
        "industry": "Maschinenbau",
        "do_not_call": False,
    },
    "beispiel ag": {
        "company_name": "Beispiel AG",
        "industry": "IT-Dienstleistung",
        "do_not_call": False,
    },
    "sperrlisten ag": {
        "company_name": "Sperrlisten AG",
        "industry": "Handel",
        "do_not_call": True,
    },
}


def _norm(name: str) -> str:
    return name.strip().lower()


def _now(now: datetime | None) -> datetime:
    return now or datetime.now(timezone.utc)


def _sales_guard(state: LeadState) -> dict | None:
    """Verkaufssperre: auf der Sperrliste wird nichts angeboten."""
    if state.do_not_call:
        return {
            "error": "do_not_call",
            "message": "Firma steht auf der Sperrliste. Kein Verkaufsangebot.",
        }
    return None


def guard_sales_transfer(state: LeadState) -> dict | None:
    """Übergabe-Sperre (Issue #9): Verkauf nur nach identifizierter Firma und
    abgeschlossener Sperrlisten-Prüfung für genau diese Firma.

    Rückgabe: None = Übergabe erlaubt, sonst Fakten-Dict mit "error".
    agents.py gibt das Dict statt der Agent-Instanz zurück — das SDK führt
    dann keinen Handoff aus (generation.py: Agent-Return = Handoff, jeder
    andere Return = normale Tool-Ausgabe, das Modell antwortet darauf).
    """
    if not state.company_name:
        return {
            "error": "company_unknown",
            "message": "Firma noch nicht identifiziert: erst Firmennamen erfragen und check_do_not_call ausführen.",
        }
    if state.dnc_company != _norm(state.company_name):
        return {
            "error": "dnc_check_missing",
            "company_name": state.company_name,
            "message": "Sperrlisten-Prüfung für diese Firma fehlt: erst check_do_not_call ausführen.",
        }
    if state.do_not_call:
        return {
            "error": "do_not_call",
            "company_name": state.company_name,
            "message": "Firma steht auf der Sperrliste: keine Übergabe an den Vertrieb.",
        }
    return None


def _find_package(package_id: str) -> dict | None:
    return next((p for p in PACKAGES if p["id"] == package_id), None)


# ── CRM / Qualifizierung ──────────────────────────────────────────────────

def lookup_company(company_name: str) -> dict:
    """Firmendaten nachschlagen. Rückgabe: Fakten, keine Sätze."""
    entry = CRM_STUB.get(_norm(company_name))
    if entry is None:
        return {"found": False, "company_name": company_name}
    return {"found": True, **entry}


def check_do_not_call(state: LeadState, company_name: str) -> dict:
    """Sperrlisten-Prüfung. Setzt state.do_not_call (Code-owned).

    Der Flag gehört immer zu einer Firma (state.dnc_company, normalisiert):
    - Bekannte Firma: autoritative CRM-Antwort, setzt Firma + Flag neu.
    - Unbekannte Firma, gleiche wie zuletzt geprüft: keine neue Information,
      vorhandener Flag bleibt (unknown ist nicht „sauber").
    - Unbekannte, ANDERE Firma: der alte Flag gehört nicht zu ihr – er wird
      nicht übertragen (Graphify-Review PR #4), die neue Firma startet ohne
      Sperre und wird als aktuelle Lead-Firma geführt.
    """
    norm = _norm(company_name)
    entry = CRM_STUB.get(norm)
    if entry is not None:
        state.company_name = entry["company_name"]
        state.dnc_company = norm
        state.do_not_call = bool(entry["do_not_call"])
        return {
            "company_name": state.company_name,
            "do_not_call": state.do_not_call,
            "known": True,
        }

    if state.dnc_company == norm:
        effective = state.do_not_call  # gleiche Firma: Flag behalten
    else:
        state.company_name = company_name
        state.dnc_company = norm
        state.do_not_call = False  # andere Firma: alter Flag wird nicht übertragen
        effective = False
    return {
        "company_name": state.company_name,
        "do_not_call": effective,
        "known": False,
    }


def update_lead(
    state: LeadState,
    *,
    contact_name: str | None = None,
    contact_role: str | None = None,
    hiring_needs: str | None = None,
    hiring_volume: int | None = None,
    interest_level: str | None = None,
) -> dict:
    """Lead-Fakten aktualisieren. Nicht übergebene Felder bleiben unverändert."""
    if interest_level is not None and interest_level not in VALID_INTEREST_LEVELS:
        return {
            "error": "invalid_interest_level",
            "interest_level": interest_level,
            "valid": list(VALID_INTEREST_LEVELS),
        }
    if contact_name is not None:
        state.contact_name = contact_name
    if contact_role is not None:
        state.contact_role = contact_role
    if hiring_needs is not None:
        state.hiring_needs = hiring_needs
    if hiring_volume is not None:
        state.hiring_volume = hiring_volume
    if interest_level is not None:
        state.interest_level = interest_level
    return {"ok": True, "lead": state.snapshot()}


# ── Katalog / Verkauf ─────────────────────────────────────────────────────

def list_packages(state: LeadState) -> dict:
    guard = _sales_guard(state)
    if guard:
        return guard
    return {"packages": [dict(p) for p in PACKAGES]}


def get_package_details(state: LeadState, package_id: str) -> dict:
    """Paketdetails nachschlagen. Reine Lese-Operation: keine Mutation."""
    guard = _sales_guard(state)
    if guard:
        return guard
    pkg = _find_package(package_id)
    if pkg is None:
        return {"error": "unknown_package", "package_id": package_id}
    return {"package": dict(pkg)}


def send_offer(state: LeadState, package_id: str, email: str) -> dict:
    """Angebot per E-Mail versenden (Stub). Validiert Paket und E-Mail-Struktur."""
    guard = _sales_guard(state)
    if guard:
        return guard
    pkg = _find_package(package_id)
    if pkg is None:
        return {"error": "unknown_package", "package_id": package_id}
    if not EMAIL_RE.match(email):
        return {"error": "invalid_email", "email": email}
    state.offer_sent_to = email
    state.offer_package = package_id
    return {
        "status": "sent",
        "package_id": package_id,
        "package_name": pkg["name"],
        "price_eur": pkg["price_eur"],
        "email": email,
    }


# ── Terminbuchung (zweistufig) ────────────────────────────────────────────

def create_callback_proposal(
    state: LeadState, slot_iso: str, now: datetime | None = None
) -> dict:
    """Stufe 1: Termin vorschlagen. Der Code vergibt die Proposal-ID.

    Ein Proposal ist noch KEINE Buchung — gebucht wird erst in Stufe 2 nach
    ausdrücklicher Bestätigung des Anrufers (book_callback).
    """
    guard = _sales_guard(state)
    if guard:
        return guard
    try:
        slot = datetime.fromisoformat(slot_iso)
    except ValueError:
        return {"error": "invalid_slot_format", "slot_iso": slot_iso}
    interpreted_as = None
    if slot.tzinfo is None:
        # Naive Zeitangabe: als UTC interpretieren und transparent machen.
        slot = slot.replace(tzinfo=timezone.utc)
        interpreted_as = "utc"
    if slot <= _now(now):
        return {"error": "slot_in_past", "slot_iso": slot_iso}
    proposal_id = state.next_proposal_id()
    state.proposals[proposal_id] = CallbackProposal(
        proposal_id=proposal_id, slot_iso=slot.isoformat()
    )
    result = {
        "status": "proposed",
        "proposal_id": proposal_id,
        "slot_iso": slot.isoformat(),
    }
    if interpreted_as:
        result["interpreted_as"] = interpreted_as
    return result


def book_callback(
    state: LeadState, proposal_id: str, now: datetime | None = None
) -> dict:
    """Stufe 2: Proposal verbindlich buchen. Nur mit gültiger, offener ID.

    Eine neue Buchung ersetzt die aktive Buchung und gibt deren Proposal frei.
    """
    guard = _sales_guard(state)
    if guard:
        return guard
    proposal = state.proposals.get(proposal_id)
    if proposal is None:
        return {"error": "unknown_proposal", "proposal_id": proposal_id}
    if proposal.booked:
        return {"error": "already_booked", "proposal_id": proposal_id}
    slot = datetime.fromisoformat(proposal.slot_iso)
    if slot <= _now(now):
        return {"error": "slot_in_past", "slot_iso": proposal.slot_iso}
    previous = state.proposals.get(state.callback_proposal_id)
    if previous is not None and previous is not proposal:
        previous.booked = False
    proposal.booked = True
    state.callback_at = proposal.slot_iso
    state.callback_proposal_id = proposal_id
    return {
        "status": "booked",
        "proposal_id": proposal_id,
        "slot_iso": proposal.slot_iso,
    }


def cancel_callback(state: LeadState, proposal_id: str) -> dict:
    """Storniert eine gebuchte Rückruftermin-Buchung (Issue #10).

    Eigener, ausdrücklicher Lösch-Vorgang: Nur die Buchung zu dieser
    Proposal-ID wird storniert, alle anderen Lead-Fakten bleiben unverändert
    (omission preserves). Bewusst OHNE _sales_guard — auch eine fehlerhafte
    Buchung muss immer rückgängig gemacht werden können. Aufruf erst nach
    ausdrücklicher Bestätigung des Anrufers: Das Modell interpretiert die
    Bestätigung, der Code prüft die Buchung anhand der Code-vergebenen ID.
    """
    proposal = state.proposals.get(proposal_id)
    if proposal is None:
        return {"error": "unknown_proposal", "proposal_id": proposal_id}
    if (
        not proposal.booked
        or state.callback_at != proposal.slot_iso
        or state.callback_proposal_id != proposal_id
    ):
        return {
            "error": "not_booked",
            "proposal_id": proposal_id,
            "callback_at": state.callback_at,
        }
    slot_iso = proposal.slot_iso
    proposal.booked = False
    state.callback_at = None
    state.callback_proposal_id = None
    return {
        "status": "cancelled",
        "proposal_id": proposal_id,
        "slot_iso": slot_iso,
        "callback_at": state.callback_at,
    }


# ── Eskalation / Protokoll ────────────────────────────────────────────────

def request_human(state: LeadState, reason: str) -> dict:
    """Menschlichen Vertriebler anfordern (Stub: Fakten für die Übergabe)."""
    state.human_requested = True
    state.human_request_reason = reason
    return {"status": "transfer_requested", "reason": reason}


def log_call_outcome(state: LeadState, outcome: str) -> dict:
    """Gesprächsergebnis protokollieren. Enum-Validierung im Code."""
    if outcome not in VALID_OUTCOMES:
        return {
            "error": "invalid_outcome",
            "outcome": outcome,
            "valid": list(VALID_OUTCOMES),
        }
    state.call_outcome = outcome
    return {"ok": True, "call_outcome": outcome}
