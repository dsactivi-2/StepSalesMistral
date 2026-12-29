"""Reine Tests der Geschäftslogik — kein LiveKit, kein LLM, deterministisch.

Diese Tests laufen überall (auch in CI ohne Credentials) und prüfen die
Regeln, die der Code owns: Sperrliste, Katalog-Fakten, zweistufige Buchung,
Validierungen, Omission-preserves.
"""
from datetime import datetime, timezone

from telesales import core
from telesales.state import LeadState

NOW = datetime(2026, 3, 1, 12, 0, tzinfo=timezone.utc)
FUTURE_SLOT = "2026-03-05T10:00:00+01:00"
PAST_SLOT = "2026-02-01T10:00:00+01:00"


# ── Sperrliste ────────────────────────────────────────────────────────────

def test_dnc_check_sets_flag_for_listed_company():
    state = LeadState()
    result = core.check_do_not_call(state, "Sperrlisten AG")
    assert result["do_not_call"] is True
    assert state.do_not_call is True
    assert state.company_name == "Sperrlisten AG"


def test_dnc_check_clears_flag_for_normal_company():
    state = LeadState(do_not_call=True)
    result = core.check_do_not_call(state, "Acme GmbH")
    assert result["do_not_call"] is False
    assert state.do_not_call is False


def test_unknown_same_company_preserves_dnc_flag():
    """Gleiche unbekannte Firma erneut geprüft: Flag bleibt (keine neue Info)."""
    state = LeadState(
        company_name="Finale GmbH", dnc_company="finale gmbh", do_not_call=True
    )
    result = core.check_do_not_call(state, "Finale GmbH")
    assert result["known"] is False
    assert result["do_not_call"] is True
    assert state.do_not_call is True


def test_unknown_other_company_does_not_inherit_dnc_flag():
    """Graphify-Befund PR #4: Flag darf nicht auf eine andere Firma übertragen werden."""
    state = LeadState()
    core.check_do_not_call(state, "Sperrlisten AG")  # bekannt, gesperrt
    assert state.do_not_call is True

    result = core.check_do_not_call(state, "Neue Unbekannte GmbH")
    assert result["known"] is False
    assert result["do_not_call"] is False  # alter Flag gehört nicht zu ihr
    assert state.do_not_call is False
    assert state.dnc_company == "neue unbekannte gmbh"
    assert state.company_name == "Neue Unbekannte GmbH"


def test_sales_tools_refuse_when_do_not_call():
    state = LeadState(do_not_call=True)
    assert core.list_packages(state)["error"] == "do_not_call"
    assert core.get_package_details(state, "basis")["error"] == "do_not_call"
    assert core.send_offer(state, "basis", "hr@acme.example")["error"] == "do_not_call"
    assert core.create_callback_proposal(state, FUTURE_SLOT, now=NOW)["error"] == "do_not_call"
    assert core.book_callback(state, "cb-1", now=NOW)["error"] == "do_not_call"


# ── Katalog ───────────────────────────────────────────────────────────────

def test_list_packages_returns_catalog_facts():
    result = core.list_packages(LeadState())
    ids = [p["id"] for p in result["packages"]]
    assert ids == ["basis", "premium", "premium_plus"]
    prices = {p["id"]: p["price_eur"] for p in result["packages"]}
    assert prices == {"basis": 299, "premium": 799, "premium_plus": 1490}


def test_get_package_details_unknown_package():
    result = core.get_package_details(LeadState(), "diamant")
    assert result["error"] == "unknown_package"


def test_get_package_details_is_read_only():
    state = LeadState()
    core.get_package_details(state, "premium")
    # Reine Lese-Operation: kein Feld darf sich ändern.
    assert state.snapshot() == LeadState().snapshot()


# ── Zweistufige Terminbuchung ─────────────────────────────────────────────

def test_proposal_rejects_past_slot():
    result = core.create_callback_proposal(LeadState(), PAST_SLOT, now=NOW)
    assert result["error"] == "slot_in_past"


def test_proposal_rejects_invalid_format():
    result = core.create_callback_proposal(LeadState(), "nächsten Dienstag", now=NOW)
    assert result["error"] == "invalid_slot_format"


def test_booking_requires_valid_proposal():
    result = core.book_callback(LeadState(), "cb-99", now=NOW)
    assert result["error"] == "unknown_proposal"


def test_booking_happy_path_and_double_booking():
    state = LeadState()
    proposal = core.create_callback_proposal(state, FUTURE_SLOT, now=NOW)
    assert proposal["status"] == "proposed"
    assert state.callback_at is None  # Proposal ist noch keine Buchung

    booked = core.book_callback(state, proposal["proposal_id"], now=NOW)
    assert booked["status"] == "booked"
    assert state.callback_at == proposal["slot_iso"]

    again = core.book_callback(state, proposal["proposal_id"], now=NOW)
    assert again["error"] == "already_booked"


def test_naive_slot_is_interpreted_as_utc_and_disclosed():
    state = LeadState()
    result = core.create_callback_proposal(state, "2026-03-05T10:00:00", now=NOW)
    assert result["status"] == "proposed"
    assert result["interpreted_as"] == "utc"
    assert result["slot_iso"].endswith("+00:00")


# ── Angebot ───────────────────────────────────────────────────────────────

def test_offer_validates_email_structure():
    state = LeadState()
    result = core.send_offer(state, "premium", "keine-email")
    assert result["error"] == "invalid_email"
    assert state.offer_sent_to is None


def test_offer_happy_path():
    state = LeadState()
    result = core.send_offer(state, "premium", "m.keller@beispiel-ag.example")
    assert result["status"] == "sent"
    assert result["price_eur"] == 799
    assert state.offer_sent_to == "m.keller@beispiel-ag.example"
    assert state.offer_package == "premium"


def test_offer_rejects_unknown_package():
    result = core.send_offer(LeadState(), "diamant", "hr@acme.example")
    assert result["error"] == "unknown_package"


# ── Lead-Updates / Protokoll ──────────────────────────────────────────────

def test_update_lead_omission_preserves_existing_values():
    state = LeadState()
    core.update_lead(state, hiring_needs="Softwareentwickler", hiring_volume=3)
    core.update_lead(state, contact_name="Martina Keller")
    # Das zweite Update darf die ersten Fakten nicht löschen.
    assert state.hiring_needs == "Softwareentwickler"
    assert state.hiring_volume == 3
    assert state.contact_name == "Martina Keller"


def test_update_lead_rejects_invalid_interest_level():
    state = LeadState()
    result = core.update_lead(state, interest_level="sehr hoch")
    assert result["error"] == "invalid_interest_level"
    assert state.interest_level == "unknown"


def test_log_call_outcome_validates_enum():
    state = LeadState()
    assert core.log_call_outcome(state, "gebucht")["error"] == "invalid_outcome"
    assert core.log_call_outcome(state, "callback_booked")["ok"] is True
    assert state.call_outcome == "callback_booked"


def test_request_human_marks_state():
    state = LeadState()
    result = core.request_human(state, "Anrufer wünscht menschlichen Ansprechpartner")
    assert result["status"] == "transfer_requested"
    assert state.human_requested is True
