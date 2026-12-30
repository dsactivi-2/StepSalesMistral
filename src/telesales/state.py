"""Lead-Zustand: genau ein autoritatives State-Objekt pro Session.

Bewusst ohne Framework-Imports, damit die Geschäftslogik (core.py) und ihre
Tests ohne LiveKit-Abhängigkeiten laufen. Das Modell liefert Fakten, aber
Code owns die Zustandsübergänge und Validierungen.
"""
from __future__ import annotations

from dataclasses import dataclass, field

# Erlaubte Gesprächsergebnisse (Enum-Validierung in core.log_call_outcome).
VALID_OUTCOMES: tuple[str, ...] = (
    "qualified",
    "pitch",
    "callback_booked",
    "callback_cancelled",
    "offer_sent",
    "declined",
    "do_not_call",
    "human_handoff",
)

VALID_INTEREST_LEVELS: tuple[str, ...] = ("unknown", "low", "medium", "high")


@dataclass
class CallbackProposal:
    """Ein vom Code vergebener Termin-Vorschlag (zweistufige Buchung)."""

    proposal_id: str
    slot_iso: str
    booked: bool = False


@dataclass
class LeadState:
    """Userdata der Session. Modell-Fakten vs. Code-Fakten sind getrennt:

    - Modell liefert: contact_*, hiring_*, interest_level (über update_lead).
    - Code owns: do_not_call (Sperrliste), callback_at (nur via Proposal +
      Bestätigung), offer_* (nur via Katalog + gültiger E-Mail), call_outcome.
    """

    company_name: str | None = None
    contact_name: str | None = None
    contact_role: str | None = None
    hiring_needs: str | None = None
    hiring_volume: int | None = None
    interest_level: str = "unknown"

    # Code-owned:
    do_not_call: bool = False
    dnc_company: str | None = None  # normalisierter Firmenname, zu dem der Flag gehört
    human_requested: bool = False
    human_request_reason: str | None = None
    offer_sent_to: str | None = None
    offer_package: str | None = None
    callback_at: str | None = None
    callback_proposal_id: str | None = None  # Code-owned: ID der aktuellen Buchung (Issue #10)
    call_outcome: str | None = None

    proposals: dict[str, CallbackProposal] = field(default_factory=dict)
    _proposal_counter: int = 0

    def next_proposal_id(self) -> str:
        """Anwendungs-vergebene ID (niemals vom Modell liefern lassen)."""
        self._proposal_counter += 1
        return f"cb-{self._proposal_counter}"

    def snapshot(self) -> dict:
        """Kompakte Fakten-Sicht für Tool-Rückgaben und Übergabe-Zusammenfassungen."""
        return {
            "company_name": self.company_name,
            "contact_name": self.contact_name,
            "contact_role": self.contact_role,
            "hiring_needs": self.hiring_needs,
            "hiring_volume": self.hiring_volume,
            "interest_level": self.interest_level,
            "do_not_call": self.do_not_call,
            "dnc_company": self.dnc_company,
            "callback_at": self.callback_at,
            "callback_proposal_id": self.callback_proposal_id,
            "offer_sent_to": self.offer_sent_to,
            "offer_package": self.offer_package,
            "call_outcome": self.call_outcome,
        }
