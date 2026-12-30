"""Entrypoint: Session, direktes OpenAI-GPT-Live und Agenten verdrahten.

SDK-Einschränkung (verifiziert gegen livekit-agents 1.9.7): Ein AgentServer
unterstützt nur EINE rtc_session-Registrierung pro Prozess. Sprachvarianten
laufen deshalb als eigene Worker/Deployments mit eigener Umgebung:

- TELESALES_LANGUAGE: "de" (Default) oder "bs" – wählt Textmodul, Agenten-Klasse
  und Stimme. Wird als expliziter Parameter durchgereicht, kein globaler
  Sprach-Zustand → die Varianten können sich nicht vermischen.
- TELESALES_AGENT_NAME: Dispatch-Name (Docs: /agents/server/agent-dispatch/).
  Default: "stellenanzeigen-telesales" für de, "stellenanzeigen-telesales-<lang>"
  für andere Sprachen. Explizites Dispatch über diesen Namen routet jeden
  Raum/Job zu genau einem Agenten.
- TELESALES_VOICE / TELESALES_VOICE_BS: Stimme pro Sprache (Default marin).
  Bosnisch ist in der offiziellen OpenAI-Voice-Tabelle nicht aufgeführt;
  die Sprachqualität muss per Hörtest in `lk agent console` geprüft werden.

GPT-Live-Hinweise (Docs: /agents/models/realtime/gpt-live/):
- Direkter Zugang über openai.realtime.GPTLiveModel mit OPENAI_API_KEY.
- Default: openai/gpt-live-1.2 extern; am Plugin nur gpt-live-1.2.
- BS hat eigene Modellvariablen mit Fallback auf die gemeinsamen Variablen.
- Split Instructions: Voice-Modell bekommt die Agenten-Instructions, das
  Backend-Modell (Reasoning + Tool-Calls) bekommt BACKEND_INSTRUCTIONS aus
  responses_options – pro Sprache aus dem jeweiligen Textmodul.
- OPENAI_BASE_URL ist standardmäßig https://api.openai.com/v1 (global);
  daraus folgt keine garantierte US- oder EU-Verarbeitung.
- Die AgentSession verwirft bei GPT-Live ihre Default-VAD. Deshalb wird eine
  lokale Silero-VAD explizit per Prewarm erzeugt und übergeben.
- LiveKit-Credentials bleiben für Transport/Worker erforderlich, nicht mehr
  für das GPT-Live-Voice- oder Backend-Modell.

Lokal zwei Varianten parallel starten:
  lk agent dev                                    # Deutsch (Default)
  TELESALES_LANGUAGE=bs lk agent dev              # Bosnisch, eigener Dispatch-Name
"""
from __future__ import annotations

import os

from dotenv import load_dotenv
from livekit import agents
from livekit.agents import AgentSession
from livekit.plugins import silero

from .agents import QualifierAgent, QualifierAgentBs
from .i18n import get_prompts
from .models import build_llm
from .state import LeadState

load_dotenv()

# Sprache → Einstiegs-Agent. Neue Sprachen hier und in i18n.py ergänzen.
QUALIFIER_BY_LANG = {"de": QualifierAgent, "bs": QualifierAgentBs}


def create_session(
    lang: str = "de", *, vad: silero.VAD
) -> AgentSession[LeadState]:
    """Baut die Session mit direkter Modellfactory und expliziter lokaler VAD."""
    texts = get_prompts(lang)
    return AgentSession[LeadState](
        llm=build_llm(lang, texts.BACKEND_INSTRUCTIONS),
        vad=vad,
        userdata=LeadState(),
    )


def _agent_name(lang: str) -> str:
    """Dispatch-Name: de behält den bestenhenden Namen, andere bekommen Suffix."""
    default = "stellenanzeigen-telesales" if lang == "de" else f"stellenanzeigen-telesales-{lang}"
    return os.environ.get("TELESALES_AGENT_NAME", default)


def _prewarm(proc: agents.JobProcess) -> None:
    """Lädt die lokale VAD einmal pro Worker-Prozess statt pro Gespräch."""
    proc.userdata["vad"] = silero.VAD.load()


server = agents.AgentServer()
server.setup_fnc = _prewarm

_LANG = os.environ.get("TELESALES_LANGUAGE", "de").strip().lower()
_QUALIFIER = QUALIFIER_BY_LANG.get(_LANG, QualifierAgent)


@server.rtc_session(agent_name=_agent_name(_LANG))
async def telesales_entry(ctx: agents.JobContext) -> None:
    """Ein rtc_session pro Prozess (SDK-Limit); Sprache kommt aus der Umgebung."""
    session = create_session(_LANG, vad=ctx.proc.userdata["vad"])
    # Der Qualifier wartet auf die erste Äußerung des Angerufenen; on_enter
    # erzeugt bewusst keinen automatischen Begrüßungs-Reply.
    await session.start(room=ctx.room, agent=_QUALIFIER())


if __name__ == "__main__":
    agents.cli.run_app(server)
