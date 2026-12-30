"""Guard- und Start-Verdrahtung ohne LLM und ohne Credentials (Issue #9, PR #20).

transfer_to_sales muss bei fehlender Voraussetzung ein Fakten-Dict statt
einer Agent-Instanz zurückgeben: Das SDK löst nur bei Agent-Return einen
Handoff aus (voice/generation.py), bei jedem anderen Return bekommt das
Modell die Tool-Ausgabe und antwortet. Genau diese Verdrahtung wird hier
direkt an der rohen Tool-Funktion geprüft — deterministisch, kostenlos.
"""
from types import SimpleNamespace
from unittest.mock import AsyncMock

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


def _sales_reply_recorder():
    generate_reply = AsyncMock()
    agent = SimpleNamespace(
        session=SimpleNamespace(userdata=LeadState(), generate_reply=generate_reply)
    )
    return agent, generate_reply


async def test_de_sales_handoff_ohne_annahme_einer_frueheren_ki_ansage():
    """Graphify PR #20: Die Übergabe setzt keine frühere KI-Ansage voraus."""
    agent, generate_reply = _sales_reply_recorder()
    await SalesAgent.on_enter(agent)
    instructions = generate_reply.await_args.kwargs["instructions"]
    assert "nenne dich nicht erneut als KI" not in instructions
    assert "Übernimm das Gespräch mit einem kurzen Übergabe-Satz." in instructions


async def test_bs_sales_handoff_ohne_annahme_einer_frueheren_ki_ansage():
    """BS-Übergabe enthält ebenfalls keine KI-Wiederholungsannahme mehr."""
    agent, generate_reply = _sales_reply_recorder()
    await SalesAgentBs.on_enter(agent)
    instructions = generate_reply.await_args.kwargs["instructions"]
    assert "ne predstavljaj se ponovo" not in instructions
    assert "Preuzmi razgovor jednom kratkom rečenicom za predaju." in instructions
