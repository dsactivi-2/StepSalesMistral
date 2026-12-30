"""Guard- und Start-Verdrahtung ohne LLM und ohne Credentials (Issue #9, PR #20).

transfer_to_sales muss bei fehlender Voraussetzung ein Fakten-Dict statt
einer Agent-Instanz zurückgeben: Das SDK löst nur bei Agent-Return einen
Handoff aus (voice/generation.py), bei jedem anderen Return bekommt das
Modell die Tool-Ausgabe und antwortet. Genau diese Verdrahtung wird hier
direkt an der rohen Tool-Funktion geprüft — deterministisch, kostenlos.
"""
from types import SimpleNamespace

import pytest
from livekit.agents import ChatContext

from telesales import core
from telesales.agents import QualifierAgent, QualifierAgentBs, SalesAgent, SalesAgentBs
from telesales.state import LeadState

pytestmark = pytest.mark.asyncio


def _ctx(state: LeadState):
    """RunContext-Stub: die Tool-Funktion liest nur context.userdata."""
    return SimpleNamespace(userdata=state)


async def test_de_transfer_ohne_voraussetzung_liefert_fakten_kein_agent():
    agent = QualifierAgent(chat_ctx=ChatContext())
    result = await QualifierAgent.transfer_to_sales._func(agent, _ctx(LeadState()))
    assert isinstance(result, dict), "Ohne Firma darf kein Agent (Handoff) zurückkommen"
    assert result["error"] == "company_unknown"


async def test_de_transfer_mit_voraussetzung_liefert_sales_agent():
    state = LeadState()
    core.check_do_not_call(state, "Beispiel AG")
    agent = QualifierAgent(chat_ctx=ChatContext())
    result = await QualifierAgent.transfer_to_sales._func(agent, _ctx(state))
    assert isinstance(result, SalesAgent)


async def test_de_transfer_bei_sperrliste_wird_refused():
    state = LeadState()
    core.check_do_not_call(state, "Sperrlisten AG")
    agent = QualifierAgent(chat_ctx=ChatContext())
    result = await QualifierAgent.transfer_to_sales._func(agent, _ctx(state))
    assert isinstance(result, dict) and result["error"] == "do_not_call"


async def test_bs_transfer_ohne_voraussetzung_liefert_fakten_kein_agent():
    agent = QualifierAgentBs(chat_ctx=ChatContext())
    result = await QualifierAgentBs.transfer_to_sales._func(agent, _ctx(LeadState()))
    assert isinstance(result, dict), "Ohne Firma darf kein Agent (Handoff) zurückkommen"
    assert result["error"] == "company_unknown"


async def test_bs_transfer_mit_voraussetzung_liefert_sales_agent_bs():
    state = LeadState()
    core.check_do_not_call(state, "Beispiel AG")
    agent = QualifierAgentBs(chat_ctx=ChatContext())
    result = await QualifierAgentBs.transfer_to_sales._func(agent, _ctx(state))
    assert isinstance(result, SalesAgentBs)


async def test_de_qualifier_on_enter_erzeugt_keinen_autostart():
    """Ohne Session-Kontext darf on_enter keinen Reply erzeugen.

    Der frühere Code griff über self.session.generate_reply auf eine aktive
    Session zu und würde hier mit RuntimeError scheitern.
    """
    agent = QualifierAgent(chat_ctx=ChatContext())
    await agent.on_enter()


async def test_bs_qualifier_on_enter_erzeugt_keinen_autostart():
    """BS wartet ebenfalls auf die erste Äußerung statt selbst zu beginnen."""
    agent = QualifierAgentBs(chat_ctx=ChatContext())
    await agent.on_enter()
