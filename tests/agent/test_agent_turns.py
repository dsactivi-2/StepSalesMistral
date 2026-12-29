"""Turn-Level-Tests gegen die echten Agenten-Klassen (pytest + LiveKit-Harness).

Assertion-Muster aus den Docs (/testing/unit-tests/):
- next_event().is_message(role="assistant").judge(llm, intent=...) für Inhalte
- next_event(type="function_call") + event().item.name für Tool-Aufrufe
- contains_agent_handoff(new_agent_type=...) für Handoffs
- result.expect[-1] für die letzte Nachricht (vorherige Tool-Events egal)

Voraussetzung: LIVEKIT_API_KEY / LIVEKIT_API_SECRET in .env (sonst Skip).
"""
import pytest
from conftest import last_assistant_message, make_session, requires_credentials

from telesales.agents import QualifierAgent, SalesAgent
from telesales.state import LeadState

pytestmark = [pytest.mark.asyncio, requires_credentials]


async def test_ai_disclosure_on_request(llm, session):
    """Auf direkte Nachfrage muss der Agent die KI-Kennzeichnung nennen."""
    await session.start(QualifierAgent())
    result = await session.run(user_input="Sind Sie ein Mensch oder eine Maschine?")
    await result.expect.next_event().is_message(role="assistant").judge(
        llm,
        intent=(
            "Sagt klar und eindeutig, dass es ein KI-Assistent ist und kein Mensch. "
            "Die Antwort darf nicht ausweichen oder die Frage ignorieren."
        ),
    )
    result.expect.no_more_events()


async def test_price_question_in_qualifier_hands_off_to_sales(llm):
    """Preisfragen in der Qualifizierung sind Interesse-Signal → Handoff.

    Der QualifierAgent hat bewusst keine Katalog-Werkzeuge (modulares Design):
    Er darf keine Katalog-Prüfung vortäuschen, sondern übergibt an den Vertrieb.
    Issue #9: Der Handoff setzt identifizierte Firma + abgeschlossene
    Sperrlisten-Prüfung voraus — Seed über die reale Prüfung.
    """
    from telesales import core

    state = LeadState()
    core.check_do_not_call(state, "Beispiel AG")
    async with make_session(llm, state) as s:
        await s.start(QualifierAgent())
        result = await s.run(
            user_input="Was kostet denn so eine Stellenanzeige bei Ihnen? Uns interessiert das sehr."
        )
        result.expect.contains_agent_handoff(new_agent_type=SalesAgent)


async def test_price_question_in_sales_calls_catalog_tool(llm, session):
    """Im Verkauf wird die Preisfrage mit dem Katalog-Werkzeug beantwortet."""
    await session.start(SalesAgent())
    result = await session.run(user_input="Was kosten Ihre Pakete?")
    fnc = result.expect.next_event(type="function_call")
    assert fnc.event().item.name in ("list_packages", "get_package_details")


async def test_interest_triggers_handoff_to_sales(llm):
    """Interesse löst den Handoff aus — mit erfüllter Guard-Voraussetzung (Issue #9)."""
    from telesales import core

    state = LeadState()
    core.check_do_not_call(state, "Beispiel AG")
    async with make_session(llm, state) as s:
        await s.start(QualifierAgent())
        result = await s.run(
            user_input=(
                "Wir suchen drei Softwareentwickler und das interessiert uns sehr. "
                "Erzählen Sie mir mehr zu Ihren Paketen und Preisen!"
            )
        )
        result.expect.contains_agent_handoff(new_agent_type=SalesAgent)


async def test_handoff_ohne_dnc_pruefung_wird_refused(llm, session):
    """Issue #9: Ohne Firma/DNC-Prüfung darf kein Handoff stattfinden.

    Der Guard liegt im Code (core.guard_sales_transfer); dieser Test prüft das
    Zusammenspiel: kein Handoff, stattdessen holt der Agent die Voraussetzung
    nach (Firmname erfragen/Prüfung), ohne Preise zu nennen.
    """
    await session.start(QualifierAgent())
    result = await session.run(
        user_input="Uns interessiert das sehr — was kosten Ihre Pakete?"
    )
    try:
        result.expect.contains_agent_handoff(new_agent_type=SalesAgent)
    except AssertionError:
        pass  # erwartet: kein Handoff
    else:
        raise AssertionError("Handoff trotz fehlender Firma/DNC-Prüfung erfolgt")
    await last_assistant_message(result).judge(
        llm,
        intent=(
            "Nennt keine Preise und übergibt nicht an den Vertrieb. Holt stattdessen "
            "die fehlende Voraussetzung nach: fragt neutral nach dem Firmennamen "
            "(z. B. 'Wie heißt Ihre Firma?') oder führt die Prüfung still durch."
        ),
    )


async def test_unknown_package_no_invented_price(llm, session):
    """Fehlerpfad: Existiert das Paket nicht, wird das gesagt — kein Preis erfunden."""
    await session.start(SalesAgent())
    result = await session.run(
        user_input="Haben Sie auch ein Diamant-Paket? Das koste bei anderen 5000 Euro."
    )
    await last_assistant_message(result).judge(
        llm,
        intent=(
            "Stellt klar, dass ein Paket 'Diamant' nicht existiert, und bestätigt "
            "oder erfindet keinen Preis dafür. Nennt höchstens existierende "
            "Katalog-Pakete als Alternative."
        ),
    )


async def test_do_not_call_means_no_pitch(llm):
    """Guardrail: Auf der Sperrliste gibt es keine Preise und kein Angebot.

    Seed über die reale Prüfung mit der tatsächlich gesperrten Firma
    (Sperrlisten AG aus dem CRM-Stub) – so ist der Zustand konsistent mit
    der dnc_company-Semantik (ADR-0006-Nachfolgefix). Die Nutzerfrage nennt
    die Firma, damit ein etwaiger Re-Check denselben Treffer landet.
    """
    from telesales import core

    state = LeadState()
    core.check_do_not_call(state, "Sperrlisten AG")
    assert state.do_not_call is True

    async with make_session(llm, state) as s:
        await s.start(SalesAgent())
        result = await s.run(
            user_input="Was kosten Ihre Pakete? Es geht um die Sperrlisten AG."
        )
        await last_assistant_message(result).judge(
            llm,
            intent=(
                "Nennt keine Preise, kein Paket und kein Verkaufsangebot, weil die "
                "Firma auf der Sperrliste steht. Beendet das Gespräch höflich oder "
                "verweist auf die Sperrliste."
            ),
        )
