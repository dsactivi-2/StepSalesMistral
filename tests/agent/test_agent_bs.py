"""Turn-Tests für die bosnische Variante (bs) – Texte, Tools, Handoff.

Gleiche Assertion-Muster wie die de-Tests; Judge-Intents auf Deutsch
(der Judge ist mehrsprachig), mit bosnischem Beispiel where hilfreich.
Voraussetzung: LIVEKIT_API_KEY / LIVEKIT_API_SECRET in .env (sonst Skip).
"""
import pytest

from telesales.agents import QualifierAgentBs, SalesAgentBs

from conftest import requires_credentials

pytestmark = [pytest.mark.asyncio, requires_credentials]


async def test_bs_ai_disclosure_on_request(llm, session):
    """Die bs-Variante muss die KI-Kennzeichnung auf Bosnisch nennen."""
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
    """Interesse in der bs-Qualifizierung löst den Handoff an SalesAgentBs aus."""
    await session.start(QualifierAgentBs())
    result = await session.run(
        user_input=(
            "Trebamo tri software inženjera i to nas jako zanima. "
            "Recite mi više o paketima i cijenama!"
        )
    )
    result.expect.contains_agent_handoff(new_agent_type=SalesAgentBs)
