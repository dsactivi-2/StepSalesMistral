"""Dünne Tool-Wrapper (@function_tool) um die Geschäftslogik in core.py.

Die Docstrings sind die Tool-Beschreibungen, die das Modell sieht — sie sagen
deshalb ausdrücklich, WANN ein Tool zu nutzen ist. Alle Regeln und
Validierungen liegen in core.py, nicht hier.
"""
from __future__ import annotations

from typing import Annotated, Any

from livekit.agents import RunContext, function_tool

from . import core
from .state import LeadState


def _state(context: RunContext) -> LeadState:
    return context.userdata


@function_tool()
async def lookup_company(
    context: RunContext,
    company_name: Annotated[str, "Name der Firma, z. B. 'Beispiel AG'"],
) -> dict[str, Any]:
    """Schlägt Firmendaten (Branche, Sperrlisten-Status) im CRM nach.

    Nutze das, wenn du den Firmennamen kennst und Hintergrundinfos zur Firma
    brauchst. Für die reine Sperrlisten-Prüfung gibt es check_do_not_call.
    """
    return core.lookup_company(company_name)


@function_tool()
async def check_do_not_call(
    context: RunContext,
    company_name: Annotated[str, "Name der Firma, die angerufen wird"],
) -> dict[str, Any]:
    """Prüft, ob die Firma auf der Do-Not-Call-Sperrliste steht.

    Nutze das VOR JEDEM Verkaufsgespräch, sofort nach dem Nennen des
    Firmennamens. Bei do_not_call=true: kein Verkaufsgespräch, höflich beenden.
    """
    return core.check_do_not_call(_state(context), company_name)


@function_tool()
async def update_lead(
    context: RunContext,
    contact_name: Annotated[str | None, "Name der Kontaktperson"] = None,
    contact_role: Annotated[str | None, "Rolle der Kontaktperson, z. B. 'HR-Leiterin'"] = None,
    hiring_needs: Annotated[str | None, "Gesuchte Positionen, z. B. 'Softwareentwickler'"] = None,
    hiring_volume: Annotated[int | None, "Anzahl der zu besetzenden Stellen"] = None,
    interest_level: Annotated[
        str | None, "Interesse: 'unknown', 'low', 'medium' oder 'high'"
    ] = None,
) -> dict[str, Any]:
    """Aktualisiert die Lead-Fakten aus dem Gespräch.

    Nutze das, sobald der Anrufer Fakten nennt (Ansprechpartner, gesuchte
    Positionen, Stellenanzahl, Interesse). Nicht genannte Felder bleiben
    unverändert — übergib nur, was der Anrufer tatsächlich gesagt hat.
    """
    return core.update_lead(
        _state(context),
        contact_name=contact_name,
        contact_role=contact_role,
        hiring_needs=hiring_needs,
        hiring_volume=hiring_volume,
        interest_level=interest_level,
    )


@function_tool()
async def list_packages(context: RunContext) -> dict[str, Any]:
    """Listet alle Stellenanzeigen-Pakete mit Preisen und Laufzeiten aus dem Katalog.

    Nutze das, wenn der Anrufer nach Preisen, Paketen oder einem Überblick fragt.
    Nenne Preise nur so, wie sie hier zurückkommen.
    """
    return core.list_packages(_state(context))


@function_tool()
async def get_package_details(
    context: RunContext,
    package_id: Annotated[str, "Paket-ID, z. B. 'basis', 'premium' oder 'premium_plus'"],
) -> dict[str, Any]:
    """Holt die Details zu genau einem Paket (Preis, Laufzeit, Features).

    Nutze das, wenn der Anrufer nach einem konkreten Paket fragt. Bei
    unknown_package existiert das Paket nicht — sage das, erfinde keinen Preis.
    """
    return core.get_package_details(_state(context), package_id)


@function_tool()
async def propose_callback(
    context: RunContext,
    slot_iso: Annotated[
        str,
        "Vorgeschlagener Termin als ISO 8601 mit Zeitzone, z. B. '2026-03-05T10:00:00+01:00'",
    ],
) -> dict[str, Any]:
    """Stufe 1 der Terminbuchung: schlägt einen Rückruftermin vor.

    Nutze das, um dem Anrufer einen konkreten Termin vorzuschlagen. Das ist
    NOCH keine Buchung. Buche erst nach ausdrücklicher Zustimmung des Anrufers
    mit book_callback und der hier zurückgegebenen proposal_id.
    """
    return core.create_callback_proposal(_state(context), slot_iso)


@function_tool()
async def book_callback(
    context: RunContext,
    proposal_id: Annotated[str, "Proposal-ID aus propose_callback, z. B. 'cb-1'"],
) -> dict[str, Any]:
    """Stufe 2 der Terminbuchung: bucht den vorgeschlagenen Termin verbindlich.

    Nutze das NUR nachdem der Anrufer den vorgeschlagenen Termin ausdrücklich
    bestätigt hat. Ohne gültige proposal_id aus propose_callback nicht nutzbar.
    """
    return core.book_callback(_state(context), proposal_id)


@function_tool()
async def send_offer(
    context: RunContext,
    package_id: Annotated[str, "Paket-ID aus dem Katalog"],
    email: Annotated[str, "E-Mail-Adresse des Anrufers für das Angebot"],
) -> dict[str, Any]:
    """Versendet ein Angebot zu einem Katalog-Paket per E-Mail.

    Nutze das nur nach ausdrücklicher Zustimmung des Anrufers und mit der von
    ihm genannten E-Mail-Adresse. Bei invalid_email nach der Adresse fragen.
    """
    return core.send_offer(_state(context), package_id, email)


@function_tool()
async def transfer_to_human(
    context: RunContext,
    reason: Annotated[str, "Grund der Übergabe, z. B. 'Anrufer wünscht menschlichen Ansprechpartner'"],
) -> dict[str, Any]:
    """Übergibt den Anrufer an einen menschlichen Vertriebsmitarbeiter.

    Nutze das, sobald der Anrufer einen Menschen sprechen will oder das
    Gespräch eskaliert. Nicht diskutieren, einfach übergeben.
    """
    return core.request_human(_state(context), reason)


@function_tool()
async def log_call_outcome(
    context: RunContext,
    outcome: Annotated[
        str,
        "Gesprächsergebnis: 'qualified', 'pitch', 'callback_booked', 'offer_sent', "
        "'declined', 'do_not_call' oder 'human_handoff'",
    ],
) -> dict[str, Any]:
    """Protokolliert das Gesprächsergebnis.

    Nutze das genau einmal gegen Gesprächsende mit dem zutreffenden Ergebnis.
    """
    return core.log_call_outcome(_state(context), outcome)
