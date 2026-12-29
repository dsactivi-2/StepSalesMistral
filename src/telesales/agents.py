"""Agenten-Komposition: zwei Agenten mit Handoff an der natürlichen
Gesprächsgrenze (Qualifizierung → Verkauf).

Jeder Agent trägt nur seine eigenen Instructions und Tools (Kontext klein
halten). Der Handoff erfolgt als Tool, das eine neue Agent-Instanz
zurückgibt; der Gesprächsverlauf wird ohne alte Instructions mitgegeben.
"""
from __future__ import annotations

from livekit.agents import Agent, ChatContext, RunContext, function_tool

from . import core, prompts_bs
from .prompts import AI_DISCLOSURE, QUALIFIER_INSTRUCTIONS, SALES_INSTRUCTIONS
from .state import LeadState
from .tools import (
    book_callback,
    build_qualifier_tools_bs,
    build_sales_tools_bs,
    cancel_callback,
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
                cancel_callback,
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
    async def transfer_to_sales(self, context: RunContext) -> SalesAgent | dict:
        """Übergibt das Gespräch an die Vertriebs-Kollegin (SalesAgent).

        Nutze das erst, nachdem die Firma identifiziert und die Sperrlisten-Prüfung
        für diese Firma abgeschlossen ist (check_do_not_call) und die Firma
        Interesse zeigt: konkrete Fragen zu Paketen oder Preisen oder eine klare
        Kaufabsicht. Der Code verweigert die Übergabe sonst mit einem Fehler-Fakt
        (Issue #9) — dann fehlen Firma oder Prüfung noch. Nicht bei Ablehnung
        und nicht bei Sperrlisten-Eintrag nutzen.
        """
        refusal = core.guard_sales_transfer(context.userdata)
        if refusal is not None:
            # Kein Agent-Return → das SDK führt keinen Handoff aus; das Modell
            # erhält die Fakten und holt Firma/Prüfung nach.
            return refusal
        # Nur die Gesprächs-Turns mitgeben, nicht die alten Instructions.
        return SalesAgent(chat_ctx=self.chat_ctx.copy(exclude_instructions=True))


# ── Bosnische Varianten (bs) ──────────────────────────────────────────────
# Bewusst NICHT von den de-Klassen erben: eigene Instructions, eigene Tools,
# eigenes on_enter. So können sich die Sprachvarianten nicht vermischen.
# Fachlogik (core.py) und State (LeadState) bleiben gemeinsam genutzt.


class SalesAgentBs(Agent):
    """Bosnische Verkaufsphase: Pitch, Einwände, Abschluss (Termin/Angebot)."""

    def __init__(self, chat_ctx: ChatContext | None = None) -> None:
        super().__init__(
            instructions=prompts_bs.SALES_INSTRUCTIONS,
            tools=build_sales_tools_bs(),
            chat_ctx=chat_ctx,
        )

    async def on_enter(self) -> None:
        lead: LeadState = self.session.userdata
        await self.session.generate_reply(
            instructions=prompts_bs.SALES_ON_ENTER.format(summary=lead.snapshot())
        )


class QualifierAgentBs(Agent):
    """Bosnischer Einstieg: Begrüßung mit KI-Ansage, Sperrlisten-Check, Qualifizierung."""

    def __init__(self, chat_ctx: ChatContext | None = None) -> None:
        super().__init__(
            instructions=prompts_bs.QUALIFIER_INSTRUCTIONS,
            tools=build_qualifier_tools_bs(),
            chat_ctx=chat_ctx,
        )

    async def on_enter(self) -> None:
        await self.session.generate_reply(instructions=prompts_bs.QUALIFIER_ON_ENTER)

    @function_tool(name="transfer_to_sales", description=prompts_bs.TRANSFER_TO_SALES_DESC)
    async def transfer_to_sales(self, context: RunContext) -> SalesAgentBs | dict:
        """Handoff an die bosnische Verkaufsvariante (Text siehe Decorator)."""
        refusal = core.guard_sales_transfer(context.userdata)
        if refusal is not None:
            # Kein Agent-Return → kein Handoff, Fakten gehen ans Modell (Issue #9).
            return refusal
        # Nur die Gesprächs-Turns mitgeben, nicht die alten Instructions.
        return SalesAgentBs(chat_ctx=self.chat_ctx.copy(exclude_instructions=True))
