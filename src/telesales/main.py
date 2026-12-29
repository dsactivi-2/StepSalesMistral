"""Entrypoint: verdrahtet Session, GPT-Live (DuplexModel via LiveKit Inference)
und den Agenten – sprachvariabel über Umgebungsvariablen.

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
  Achtung: Die LiveKit-Docs listen keine Sprachunterstützung pro GPT-Live-
  Stimme – bosnische Sprachqualität per Hörtest in `lk agent console` prüfen.

GPT-Live-Hinweise (Docs: /agents/models/realtime/gpt-live/):
- Nutzung über inference.DuplexModel, NICHT als String-Descriptor.
- openai/gpt-live-1 ist deprecated (Abschaltung 2027-06-01); Default ist
  openai/gpt-live-1.1 (über TELESALES_MODEL änderbar).
- Split Instructions: Voice-Modell bekommt die Agenten-Instructions, das
  Backend-Modell (Reasoning + Tool-Calls) bekommt BACKEND_INSTRUCTIONS aus
  responses_options – pro Sprache aus dem jeweiligen Textmodul.
- Auth läuft über die LiveKit-Cloud-Credentials.

Lokal zwei Varianten parallel starten:
  lk agent dev                                    # Deutsch (Default)
  TELESALES_LANGUAGE=bs lk agent dev              # Bosnisch, eigener Dispatch-Name
"""
from __future__ import annotations

import os

from dotenv import load_dotenv
from livekit import agents
from livekit.agents import AgentSession, inference

from .agents import QualifierAgent, QualifierAgentBs
from .i18n import get_prompts
from .state import LeadState

load_dotenv()

# Sprache → Einstiegs-Agent. Neue Sprachen hier und in i18n.py ergänzen.
QUALIFIER_BY_LANG = {"de": QualifierAgent, "bs": QualifierAgentBs}


def create_session(lang: str = "de") -> AgentSession[LeadState]:
    """Baut die Session für eine Sprache. Sprach-Parameter statt globalem Zustand."""
    texts = get_prompts(lang)
    voice_env = "TELESALES_VOICE_BS" if lang == "bs" else "TELESALES_VOICE"
    return AgentSession[LeadState](
        llm=inference.DuplexModel(
            model=os.environ.get("TELESALES_MODEL", "openai/gpt-live-1.1"),
            voice=os.environ.get(voice_env, "marin"),
            extra_kwargs={
                "responses_options": {
                    "model": os.environ.get("TELESALES_BACKEND_MODEL", "gpt-5.6-luna"),
                    "instructions": texts.BACKEND_INSTRUCTIONS,
                }
            },
        ),
        userdata=LeadState(),
    )


def _agent_name(lang: str) -> str:
    """Dispatch-Name: de behält den bestenhenden Namen, andere bekommen Suffix."""
    default = "stellenanzeigen-telesales" if lang == "de" else f"stellenanzeigen-telesales-{lang}"
    return os.environ.get("TELESALES_AGENT_NAME", default)


server = agents.AgentServer()

_LANG = os.environ.get("TELESALES_LANGUAGE", "de").strip().lower()
_QUALIFIER = QUALIFIER_BY_LANG.get(_LANG, QualifierAgent)


@server.rtc_session(agent_name=_agent_name(_LANG))
async def telesales_entry(ctx: agents.JobContext) -> None:
    """Ein rtc_session pro Prozess (SDK-Limit); Sprache kommt aus der Umgebung."""
    session = create_session(_LANG)
    # Der Qualifier begrüßt in on_enter selbst (Outbound: Agent spricht zuerst).
    await session.start(room=ctx.room, agent=_QUALIFIER())


if __name__ == "__main__":
    agents.cli.run_app(server)
