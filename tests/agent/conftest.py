"""Fixtures für Framework-Tests (brauchen LiveKit-Cloud-Credentials).

Die Tests führen die Agenten mit einem Pipeline-LLM (Text-Modus) aus — sie
prüfen Tool-Aufrufe, Handoffs und Antwort-Inhalte, NICHT das
GPT-Live-Split-Instruction-Verhalten. Das decken Audio-Simulationen ab.
"""
import os

import pytest
import pytest_asyncio
from dotenv import load_dotenv
from livekit.agents import AgentSession, inference

from telesales.state import LeadState

# .env laden, damit die Framework-Tests die Credentials ohne Export bekommen.
load_dotenv()

TEST_LLM_MODEL = "google/gemma-4-31b-it"

requires_credentials = pytest.mark.skipif(
    not os.environ.get("LIVEKIT_API_KEY"),
    reason="LIVEKIT_API_KEY nicht gesetzt — Framework-Tests brauchen LiveKit-Cloud-Credentials",
)


@pytest_asyncio.fixture
async def llm():
    async with inference.LLM(model=TEST_LLM_MODEL) as model:
        yield model


@pytest_asyncio.fixture
async def session(llm):
    async with AgentSession(llm=llm, userdata=LeadState()) as s:
        yield s


def make_session(llm, userdata: LeadState) -> AgentSession:
    """Für Tests, die mit vorbelegtem Userdata starten (z. B. Sperrliste)."""
    return AgentSession(llm=llm, userdata=userdata)


def last_assistant_message(result):
    """Liefert die LETZTE Assistant-Nachricht des Turns als judge-fähiges Assert.

    Reihenfolge-unabhängig: Der Agent darf nach seiner Antwort noch Werkzeuge
    aufrufen (z. B. log_call_outcome) — das letzte Event ist dann kein
    Message-Event. Rückwärts suchen, bis die erste Assistant-Nachricht
    gefunden wird. (SDK-Verhalten verifiziert: expect[i] und is_message()
    werfen bei Mismatch/Out-of-range AssertionError.)
    """
    for i in range(1, 31):
        try:
            return result.expect[-i].is_message(role="assistant")
        except AssertionError:
            continue
    raise AssertionError("Kein Assistant-Message-Event im Turn gefunden")
