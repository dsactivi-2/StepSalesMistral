"""Reine Tests der Geschäftslogik — kein LiveKit, kein LLM, deterministisch.

Diese Tests laufen überall (auch in CI ohne Credentials) und prüfen die
Regeln, die der Code owns: Sperrliste, Katalog-Fakten, zweistufige Buchung,
Validierungen, Omission-preserves.
"""
import ast
from datetime import datetime, timezone
from pathlib import Path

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


# ── Übergabe-Guard (Issue #9) ─────────────────────────────────────────────


def test_transfer_ohne_firma_wird_refused():
    refusal = core.guard_sales_transfer(LeadState())
    assert refusal is not None and refusal["error"] == "company_unknown"


def test_transfer_ohne_dnc_pruefung_wird_refused():
    # Firma bekannt, aber ungeprüft geseedet (z. B. späteres CRM-Lookup).
    state = LeadState(company_name="Beispiel AG")
    refusal = core.guard_sales_transfer(state)
    assert refusal is not None and refusal["error"] == "dnc_check_missing"


def test_transfer_nach_abgeschlossener_pruefung_erlaubt():
    state = LeadState()
    core.check_do_not_call(state, "Beispiel AG")
    assert core.guard_sales_transfer(state) is None


def test_transfer_bei_sperrliste_wird_refused():
    state = LeadState()
    core.check_do_not_call(state, "Sperrlisten AG")
    refusal = core.guard_sales_transfer(state)
    assert refusal is not None and refusal["error"] == "do_not_call"


def test_transfer_bei_firmenwechsel_ohne_neue_pruefung_wird_refused():
    state = LeadState()
    core.check_do_not_call(state, "Beispiel AG")
    state.company_name = "Acme GmbH"  # Wechsel ohne neue Prüfung
    refusal = core.guard_sales_transfer(state)
    assert refusal is not None and refusal["error"] == "dnc_check_missing"


# ── Callback-Storno (Issue #10) ───────────────────────────────────────────


def _booked_state() -> LeadState:
    state = LeadState()
    core.check_do_not_call(state, "Beispiel AG")
    proposal = core.create_callback_proposal(state, "2027-03-05T10:00:00+01:00", now=NOW)
    booked = core.book_callback(state, proposal["proposal_id"], now=NOW)
    assert booked["status"] == "booked"
    return state


def test_storno_setzt_nur_buchungsfelder_zurueck():
    state = _booked_state()
    state.contact_name = "Martina Keller"  # soll unverändert bleiben
    proposal_id = state.callback_proposal_id
    assert proposal_id is not None
    result = core.cancel_callback(state, proposal_id)
    assert result["status"] == "cancelled"
    assert result["slot_iso"] == "2027-03-05T10:00:00+01:00"
    assert state.callback_at is None
    assert state.callback_proposal_id is None
    assert state.proposals[proposal_id].booked is False
    assert state.contact_name == "Martina Keller"  # omission preserves
    assert state.company_name == "Beispiel AG"


def test_storno_mit_unbekannter_id_laesst_buchung_unveraendert():
    state = _booked_state()
    result = core.cancel_callback(state, "cb-999")
    assert result["error"] == "unknown_proposal"
    assert state.callback_at is not None


def test_storno_ohne_buchung_wird_refused():
    state = LeadState()
    core.check_do_not_call(state, "Beispiel AG")
    proposal = core.create_callback_proposal(state, "2027-03-05T10:00:00+01:00", now=NOW)
    # Nur proposed, nicht gebucht:
    result = core.cancel_callback(state, proposal["proposal_id"])
    assert result["error"] == "not_booked"


def test_doppeltes_storno_wird_refused():
    state = _booked_state()
    proposal_id = state.callback_proposal_id
    core.cancel_callback(state, proposal_id)
    result = core.cancel_callback(state, proposal_id)
    assert result["error"] == "not_booked"
    assert state.callback_at is None


def test_storno_funktioniert_auch_bei_sperrliste():
    # Auch eine fehlerhafte Buchung muss immer rückgängig gehen (kein Sales-Guard).
    state = _booked_state()
    state.do_not_call = True
    result = core.cancel_callback(state, state.callback_proposal_id)
    assert result["status"] == "cancelled"
    assert state.callback_at is None


def test_outcome_callback_cancelled_ist_erlaubt():
    state = LeadState()
    result = core.log_call_outcome(state, "callback_cancelled")
    assert result["ok"] is True
    assert state.call_outcome == "callback_cancelled"


def test_neue_buchung_gibt_vorherige_proposal_frei():
    state = _booked_state()
    first_id = state.callback_proposal_id
    assert first_id is not None
    second = core.create_callback_proposal(
        state, "2027-03-06T10:00:00+01:00", now=NOW
    )
    second_id = second["proposal_id"]

    booked = core.book_callback(state, second_id, now=NOW)

    assert booked["status"] == "booked"
    assert state.proposals[first_id].booked is False
    assert state.proposals[second_id].booked is True
    assert state.callback_proposal_id == second_id
    assert state.callback_at == second["slot_iso"]


def test_storno_anderen_vorschlags_mit_gleichem_slot_wird_refused():
    state = LeadState()
    core.check_do_not_call(state, "Beispiel AG")
    slot = "2027-03-05T10:00:00+01:00"
    first = core.create_callback_proposal(state, slot, now=NOW)
    second = core.create_callback_proposal(state, slot, now=NOW)
    first_id = first["proposal_id"]
    second_id = second["proposal_id"]
    core.book_callback(state, first_id, now=NOW)
    core.book_callback(state, second_id, now=NOW)
    # Altzustand vor dem Fix: zwei Proposals mit identischem Slot sind gebucht.
    state.proposals[first_id].booked = True

    result = core.cancel_callback(state, first_id)

    assert result["error"] == "not_booked"
    assert state.proposals[first_id].booked is True
    assert state.proposals[second_id].booked is True
    assert state.callback_proposal_id == second_id
    assert state.callback_at == slot


def _tool_argument_description(function_name: str, argument_name: str) -> str:
    """Liest Annotated-Metadaten ohne LiveKit-Import (CI bleibt frameworkfrei)."""
    source = Path(__file__).resolve().parents[1] / "src" / "telesales" / "tools.py"
    tree = ast.parse(source.read_text(encoding="utf-8"))
    function = next(
        node
        for node in tree.body
        if isinstance(node, ast.AsyncFunctionDef) and node.name == function_name
    )
    argument = next(arg for arg in function.args.args if arg.arg == argument_name)
    annotation = argument.annotation
    assert isinstance(annotation, ast.Subscript)
    assert isinstance(annotation.slice, ast.Tuple)
    description = ast.literal_eval(annotation.slice.elts[1])
    assert isinstance(description, str)
    return description


def test_de_outcome_beschreibung_enthaelt_callback_cancelled():
    description = _tool_argument_description("log_call_outcome", "outcome")
    assert "'callback_cancelled'" in description


def test_bs_outcome_beschreibung_enthaelt_callback_cancelled():
    description = _tool_argument_description("_bs_log_call_outcome", "outcome")
    assert "'callback_cancelled'" in description
