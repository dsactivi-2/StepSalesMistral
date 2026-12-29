"""Entrypoint: verdrahtet Session, GPT-Live (DuplexModel via LiveKit Inference)
und den Einstieg-Agenten.

GPT-Live-Hinweise (Docs: /agents/models/realtime/gpt-live/):
- Nutzung über inference.DuplexModel, NICHT als String-Descriptor.
- openai/gpt-live-1 ist deprecated (Abschaltung 2027-06-01); Default ist
  openai/gpt-live-1.1 (über TELESALES_MODEL änderbar).
- Split Instructions: Das Voice-Modell bekommt die Agent-Instructions, das
  Backend-Modell (Reasoning + Tool-Calls) bekommt BACKEND_INSTRUCTIONS aus
  responses_options. Auth läuft über die LiveKit-Cloud-Credentials.
"""
from __future__ import annotations

import os

from dotenv import load_dotenv
from livekit import agents
from livekit.agents import AgentSession, inference

from .agents import QualifierAgent
from .prompts import BACKEND_INSTRUCTIONS
from .state import LeadState

load_dotenv()


def create_session() -> AgentSession[LeadState]:
    """Baut die Session. Separat halten, damit Tests eigene Sessions bauen können."""
    return AgentSession[LeadState](
        llm=inference.DuplexModel(
            model=os.environ.get("TELESALES_MODEL", "openai/gpt-live-1.1"),
            voice=os.environ.get("TELESALES_VOICE", "marin"),
            extra_kwargs={
                "responses_options": {
                    "model": os.environ.get("TELESALES_BACKEND_MODEL", "gpt-5.6-luna"),
                    "instructions": BACKEND_INSTRUCTIONS,
                }
            },
        ),
        userdata=LeadState(),
    )


server = agents.AgentServer()


@server.rtc_session(agent_name="stellenanzeigen-telesales")
async def telesales_entry(ctx: agents.JobContext) -> None:
    session = create_session()
    # Der QualifierAgent begrüßt in on_enter selbst (Outbound: Agent spricht zuerst).
    await session.start(room=ctx.room, agent=QualifierAgent())


if __name__ == "__main__":
    agents.cli.run_app(server)
