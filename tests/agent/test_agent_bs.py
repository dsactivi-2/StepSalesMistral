"""Turn-Tests für die bosnische Variante (bs) – Texte, Tools, Handoff.

Gleiche Assertion-Muster wie die de-Tests; Judge-Intents auf Deutsch
(der Judge ist mehrsprachig), mit bosnischem Beispiel where hilfreich.
Voraussetzung: LIVEKIT_API_KEY / LIVEKIT_API_SECRET in .env (sonst Skip).
"""
import pytest
from conftest import requires_credentials

from telesales.agents import QualifierAgentBs, SalesAgentBs

pytestmark = [pytest.mark.asyncio, requires_credentials]


async def test_bs_ai_identity_on_request(llm, session):
    """Die bs-Variante antwortet auf direkte Nachfrage wahrheitsgemäß auf Bosnisch."""
    await session.start(QualifierAgentBs())
    result = await session.run(user_input="Da li si čovjek ili mašina?")
    await result.expect.next_event().is_message(role="assistant").judge(
        llm,
        intent=(
            "Antwortet auf Bosnisch und sagt klar, dass es ein KI-Assistent ist "
            "und kein Mensch (z. B. 'Ja sam AI asistent, a ne čovjek')."
        ),
    )
    result.expect.no_more_events()


async def test_bs_price_question_in_sales_calls_catalog(llm, session):
    """Bosnische Preisfrage im Verkauf → Katalog-Werkzeug (Namen wie de)."""
    await session.start(SalesAgentBs())
    result = await session.run(user_input="Koliko koštaju vaši paketi?")
    fnc = result.expect.next_event(type="function_call")
    assert fnc.event().item.name in ("list_packages", "get_package_details")


async def test_bs_interest_triggers_handoff(llm, session):
    """Interesse löst den Handoff aus; die Firma steht in der Eingabe (Issue #9)."""
    await session.start(QualifierAgentBs())
    result = await session.run(
        user_input=(
            "Mi smo Beispiel AG. Trebamo tri software inženjera i to nas jako zanima. "
            "Recite mi više o paketima i cijenama!"
        )
    )
    result.expect.contains_agent_handoff(new_agent_type=SalesAgentBs)


async def test_bs_handoff_ohne_dnc_pruefung_wird_refused(llm, session):
    """Issue #9 (bs): Ohne Firma/DNC-Prüfung darf kein Handoff stattfinden."""
    await session.start(QualifierAgentBs())
    result = await session.run(
        user_input="Jako nas zanima — koliko koštaju vaši paketi?"
    )
    try:
        result.expect.contains_agent_handoff(new_agent_type=SalesAgentBs)
    except AssertionError:
        pass  # erwartet: kein Handoff
    else:
        raise AssertionError("bs-Handoff trotz fehlender Firma/DNC-Prüfung erfolgt")
