"""Agenten-Komposition: zwei Agenten mit Handoff an der natürlichen
Gesprächsgrenze (Qualifizierung → Verkauf).

Jeder Agent trägt nur seine eigenen Instructions und Tools (Kontext klein
halten). Der Handoff erfolgt als Tool, das eine neue Agent-Instanz
zurückgibt; der Gesprächsverlauf wird ohne alte Instructions mitgegeben.
"""
from __future__ import annotations

from livekit.agents import Agent, ChatContext, RunContext, function_tool

from .prompts import AI_DISCLOSURE, QUALIFIER_INSTRUCTIONS, SALES_INSTRUCTIONS
from .state import LeadState
from .tools import (
    book_callback,
    check_do_not_call,
    get_package_details,
    list_packages,
    log_call_outcome,
    lookup_company,
    propose_callback,
    send_offer,
    transfer_to_human,
    update_lead,
)


class SalesAgent(Agent):
    """Verkaufsphase: Pitch, Einwandbehandlung, Abschluss (Termin/Angebot)."""

    def __init__(self, chat_ctx: ChatContext | None = None) -> None:
        super().__init__(
            instructions=SALES_INSTRUCTIONS,
            tools=[
                list_packages,
                get_package_details,
                propose_callback,
                book_callback,
                send_offer,
                transfer_to_human,
                update_lead,
                log_call_outcome,
            ],
            chat_ctx=chat_ctx,
        )

    async def on_enter(self) -> None:
        # Kurze Übergabe mit Fakten-Summary aus dem Userdata (statt vollem Verlauf).
        lead: LeadState = self.session.userdata
        summary = lead.snapshot()
        await self.session.generate_reply(
            instructions=(
                "Übernimm das Gespräch mit einem kurzen Übergabe-Satz (ein Satz, "
                "nenne dich nicht erneut als KI). Nutze diese bereits bekannten "
                f"Fakten, ohne sie dem Anrufer wie ein Formular vorzulesen: {summary}. "
                "Steige direkt in das Verkaufsgespräch ein: Frage kurz nach dem "
                "Background und pitche dann das passende Paket mit Katalog-Fakten."
            )
        )


class QualifierAgent(Agent):
    """Einstieg: Begrüßung mit KI-Pflichtansage, Sperrlisten-Check, Qualifizierung."""

    def __init__(self, chat_ctx: ChatContext | None = None) -> None:
        super().__init__(
            instructions=QUALIFIER_INSTRUCTIONS,
            tools=[
                lookup_company,
                check_do_not_call,
                update_lead,
                transfer_to_human,
                log_call_outcome,
            ],
            chat_ctx=chat_ctx,
        )

    async def on_enter(self) -> None:
        await self.session.generate_reply(
            instructions=(
                "Beginne das Outbound-Gespräch: Begrüße kurz, sage dann wörtlich "
                f"den Satz '{AI_DISCLOSURE}' und nenne in einem kurzen Satz deinen "
                "Namen und den Anlass des Anrufs (Stellenanzeigen für die Firma). "
                "Frage am Ende kurz, ob du mit der Personalabteilung sprechen kannst."
            )
        )

    @function_tool()
    async def transfer_to_sales(self, context: RunContext) -> SalesAgent:
        """Übergibt das Gespräch an die Vertriebs-Kollegin (SalesAgent).

        Nutze das, sobald die Firma Interesse zeigt: konkrete Fragen zu Paketen
        oder Preisen oder eine klare Kaufabsicht. Nicht bei Ablehnung und nicht
        bei Sperrlisten-Eintrag nutzen.
        """
        # Nur die Gesprächs-Turns mitgeben, nicht die alten Instructions.
        return SalesAgent(chat_ctx=self.chat_ctx.copy(exclude_instructions=True))
