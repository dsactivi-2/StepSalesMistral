"""Dünne Tool-Wrapper (@function_tool) um die Geschäftslogik in core.py.

Die Docstrings sind die Tool-Beschreibungen, die das Modell sieht — sie sagen
deshalb ausdrücklich, WANN ein Tool zu nutzen ist. Alle Regeln und
Validierungen liegen in core.py, nicht hier.
"""
from __future__ import annotations

from typing import Annotated, Any, Literal

from livekit.agents import RunContext, function_tool

from . import core
from .state import LeadState


def _state(context: RunContext) -> LeadState:
    return context.userdata


@function_tool()
async def lookup_company(
    context: RunContext,
    company_name: Annotated[str, "Name der Firma, z. B. 'Beispiel AG'"],
) -> dict[str, Any]:
    """Schlägt Firmendaten (Branche, Sperrlisten-Status) im CRM nach.

    Nutze das, wenn du den Firmennamen kennst und Hintergrundinfos zur Firma
    brauchst. Für die reine Sperrlisten-Prüfung gibt es check_do_not_call.
    """
    return core.lookup_company(company_name)


@function_tool()
async def check_do_not_call(
    context: RunContext,
    company_name: Annotated[str, "Name der Firma, die angerufen wird"],
) -> dict[str, Any]:
    """Prüft, ob die Firma auf der Do-Not-Call-Sperrliste steht.

    Nutze das in der QUALIFIKATIONSPHASE vor dem Verkaufsgespräch, sofort nach
    dem Nennen des Firmennamens (der Qualifier-Agent besitzt dieses Tool; die
    Verkaufsphase verlässt sich auf den Code-Guard in core.py). Bei
    do_not_call=true: kein Verkaufsgespräch, höflich beenden.
    """
    return core.check_do_not_call(_state(context), company_name)


@function_tool()
async def update_lead(
    context: RunContext,
    contact_name: Annotated[str | None, "Name der Kontaktperson"] = None,
    contact_role: Annotated[str | None, "Rolle der Kontaktperson, z. B. 'HR-Leiterin'"] = None,
    hiring_needs: Annotated[str | None, "Gesuchte Positionen, z. B. 'Softwareentwickler'"] = None,
    hiring_volume: Annotated[int | None, "Anzahl der zu besetzenden Stellen"] = None,
    interest_level: Annotated[
        Literal["unknown", "low", "medium", "high"] | None,
        "Interesse: nur 'unknown', 'low', 'medium' oder 'high'",
    ] = None,
) -> dict[str, Any]:
    """Aktualisiert die Lead-Fakten aus dem Gespräch.

    Nutze das, sobald der Anrufer Fakten nennt (Ansprechpartner, gesuchte
    Positionen, Stellenanzahl, Interesse). Nicht genannte Felder bleiben
    unverändert — übergib nur, was der Anrufer tatsächlich gesagt hat.
    """
    return core.update_lead(
        _state(context),
        contact_name=contact_name,
        contact_role=contact_role,
        hiring_needs=hiring_needs,
        hiring_volume=hiring_volume,
        interest_level=interest_level,
    )


@function_tool()
async def list_packages(context: RunContext) -> dict[str, Any]:
    """Listet alle Stellenanzeigen-Pakete mit Preisen und Laufzeiten aus dem Katalog.

    Nutze das, wenn der Anrufer nach Preisen, Paketen oder einem Überblick fragt.
    Nenne Preise nur so, wie sie hier zurückkommen.
    """
    return core.list_packages(_state(context))


@function_tool()
async def get_package_details(
    context: RunContext,
    package_id: Annotated[str, "Paket-ID, z. B. 'basis', 'premium' oder 'premium_plus'"],
) -> dict[str, Any]:
    """Holt die Details zu genau einem Paket (Preis, Laufzeit, Features).

    Nutze das, wenn der Anrufer nach einem konkreten Paket fragt. Bei
    unknown_package existiert das Paket nicht — sage das, erfinde keinen Preis.
    """
    return core.get_package_details(_state(context), package_id)


@function_tool()
async def propose_callback(
    context: RunContext,
    slot_iso: Annotated[
        str,
        "Vorgeschlagener Termin als ISO 8601 mit Zeitzone, z. B. '2026-03-05T10:00:00+01:00'",
    ],
) -> dict[str, Any]:
    """Stufe 1 der Terminbuchung: schlägt einen Rückruftermin vor.

    Nutze das, um dem Anrufer einen konkreten Termin vorzuschlagen. Das ist
    NOCH keine Buchung. Buche erst nach ausdrücklicher Zustimmung des Anrufers
    mit book_callback und der hier zurückgegebenen proposal_id.
    """
    return core.create_callback_proposal(_state(context), slot_iso)


@function_tool()
async def book_callback(
    context: RunContext,
    proposal_id: Annotated[str, "Proposal-ID aus propose_callback, z. B. 'cb-1'"],
) -> dict[str, Any]:
    """Stufe 2 der Terminbuchung: bucht den vorgeschlagenen Termin verbindlich.

    Nutze das NUR nachdem der Anrufer den vorgeschlagenen Termin ausdrücklich
    bestätigt hat. Ohne gültige proposal_id aus propose_callback nicht nutzbar.
    """
    return core.book_callback(_state(context), proposal_id)


@function_tool()
async def cancel_callback(
    context: RunContext,
    proposal_id: Annotated[str, "Proposal-ID aus der Buchung (book_callback), z. B. 'cb-1'"],
) -> dict[str, Any]:
    """Storniert einen gebuchten Rückruftermin (Issue #10).

    Nutze das NUR, wenn der Anrufer einen bereits gebuchten Termin ausdrücklich
    stornieren möchte: Termin zuvor in einem Satz wiederholen und seine
    Bestätigung einholen. Es wird nur diese eine Buchung storniert.
    """
    return core.cancel_callback(_state(context), proposal_id)


@function_tool()
async def send_offer(
    context: RunContext,
    package_id: Annotated[str, "Paket-ID aus dem Katalog"],
    email: Annotated[str, "E-Mail-Adresse des Anrufers für das Angebot"],
) -> dict[str, Any]:
    """Versendet ein Angebot zu einem Katalog-Paket per E-Mail.

    Nutze das nur nach ausdrücklicher Zustimmung des Anrufers und mit der von
    ihm genannten E-Mail-Adresse. Bei invalid_email nach der Adresse fragen.
    """
    return core.send_offer(_state(context), package_id, email)


@function_tool()
async def transfer_to_human(
    context: RunContext,
    reason: Annotated[str, "Grund der Übergabe, z. B. 'Anrufer wünscht menschlichen Ansprechpartner'"],
) -> dict[str, Any]:
    """Übergibt den Anrufer an einen menschlichen Vertriebsmitarbeiter.

    Nutze das, sobald der Anrufer einen Menschen sprechen will oder das
    Gespräch eskaliert. Nicht diskutieren, einfach übergeben.
    """
    return core.request_human(_state(context), reason)


@function_tool()
async def log_call_outcome(
    context: RunContext,
    outcome: Annotated[
        Literal[
            "qualified", "pitch", "callback_booked", "callback_cancelled",
            "offer_sent", "declined", "do_not_call", "human_handoff",
        ],
        "Gesprächsergebnis: 'qualified', 'pitch', 'callback_booked', 'callback_cancelled', "
        "'offer_sent', 'declined', 'do_not_call' oder 'human_handoff'",
    ],
) -> dict[str, Any]:
    """Protokolliert das Gesprächsergebnis.

    Nutze das genau einmal gegen Gesprächsende mit dem zutreffenden Ergebnis.
    """
    return core.log_call_outcome(_state(context), outcome)


# ── Bosnisches Tool-Set (bs) ──────────────────────────────────────────────
# Gleiche Tool-Namen und gleiche core.py-Logik wie das deutsche Set, aber
# bosnische Beschreibungen (Docstring = Beschreibung fürs Modell) und
# bosnische Argument-Texte. Die deutschen Tools oben bleiben unverändert.
# Enum-Werte in den Texten bleiben englisch (code-owned, core.py).
# Bei neuen Tools: hier ein bs-Gegenstück ergänzen (siehe AGENTS.md).

@function_tool(name="lookup_company")
async def _bs_lookup_company(
    context: RunContext,
    company_name: Annotated[str, "Naziv firme, npr. 'Beispiel AG'"],
) -> dict[str, Any]:
    """Traži podatke o firmi (djelatnost, status liste blokade) u CRM-u.

    Koristi kada znaš naziv firme i trebaju ti pozadinske informacije o firmi.
    Za samu provjeru liste blokade postoji check_do_not_call.
    """
    return core.lookup_company(company_name)


@function_tool(name="check_do_not_call")
async def _bs_check_do_not_call(
    context: RunContext,
    company_name: Annotated[str, "Naziv firme koja se zove"],
) -> dict[str, Any]:
    """Provjerava da li se firma nalazi na Do-Not-Call listi blokade.

    Koristi u FAZI KVALIFIKACIJE prije prodajnog razgovora, odmah nakon navoda
    naziva firme (QualifierAgentBs posjeduje ovaj alat; prodajna faza se
    oslanja na code-guard u core.py). Ako je do_not_call=true: nema prodajnog
    razgovora, ljubazno završi.
    """
    return core.check_do_not_call(_state(context), company_name)


@function_tool(name="update_lead")
async def _bs_update_lead(
    context: RunContext,
    contact_name: Annotated[str | None, "Ime kontakt osobe"] = None,
    contact_role: Annotated[str | None, "Uloga kontakt osobe, npr. 'voditeljica kadrova'"] = None,
    hiring_needs: Annotated[str | None, "Tražene pozicije, npr. 'software inženjeri'"] = None,
    hiring_volume: Annotated[int | None, "Broj radnih mjesta koja se popunjavaju"] = None,
    interest_level: Annotated[
        Literal["unknown", "low", "medium", "high"] | None,
        "Interes: samo 'unknown', 'low', 'medium' ili 'high'",
    ] = None,
) -> dict[str, Any]:
    """Ažurira činjenice o leadu iz razgovora.

    Koristi čim sagovornik navede činjenice (sagovornik, tražene pozicije,
    broj mjesta, interes). Nepomenuta polja ostaju nepromijenjena — proslijedi
    samo ono što je sagovornik stvarno rekao.
    """
    return core.update_lead(
        _state(context),
        contact_name=contact_name,
        contact_role=contact_role,
        hiring_needs=hiring_needs,
        hiring_volume=hiring_volume,
        interest_level=interest_level,
    )


@function_tool(name="list_packages")
async def _bs_list_packages(context: RunContext) -> dict[str, Any]:
    """Lista svih paketa oglasa za radna mjesta s cijenama i trajanjem iz kataloga.

    Koristi kada sagovornik pita o cijenama, paketima ili pregledu.
    Cijene navodi samo onako kako ovdje budu vraćene.
    """
    return core.list_packages(_state(context))


@function_tool(name="get_package_details")
async def _bs_get_package_details(
    context: RunContext,
    package_id: Annotated[str, "ID paketa, npr. 'basis', 'premium' ili 'premium_plus'"],
) -> dict[str, Any]:
    """Dohvata detalje tačno jednog paketa (cijena, trajanje, karakteristike).

    Koristi kada sagovornik pita o konkretnom paketu. Kod unknown_package
    paket ne postoji — to reci, ne izmišljaj cijenu.
    """
    return core.get_package_details(_state(context), package_id)


@function_tool(name="propose_callback")
async def _bs_propose_callback(
    context: RunContext,
    slot_iso: Annotated[
        str,
        "Predloženi termin kao ISO 8601 sa vremenskom zonom, npr. '2026-03-05T10:00:00+01:00'",
    ],
) -> dict[str, Any]:
    """Faza 1 rezervacije termina: predlaže termin povratnog poziva.

    Koristi da sagovorniku predložiš konkretan termin. Ovo JOŠ NIJE rezervacija.
    Rezerviši tek nakon izričitog pristanka sagovornika putem book_callback
    i ovdje vraćenog proposal_id.
    """
    return core.create_callback_proposal(_state(context), slot_iso)


@function_tool(name="book_callback")
async def _bs_book_callback(
    context: RunContext,
    proposal_id: Annotated[str, "Proposal-ID iz propose_callback, npr. 'cb-1'"],
) -> dict[str, Any]:
    """Faza 2 rezervacije termina: definitivno rezervira predloženi termin.

    Koristi SAMO nakon što je sagovornik izričito potvrdio predloženi termin.
    Bez važećeg proposal_id iz propose_callback nije upotrebljiv.
    """
    return core.book_callback(_state(context), proposal_id)


@function_tool(name="cancel_callback")
async def _bs_cancel_callback(
    context: RunContext,
    proposal_id: Annotated[str, "Proposal-ID iz rezervacije (book_callback), npr. 'cb-1'"],
) -> dict[str, Any]:
    """Otkazuje rezervirani termin povratnog poziva (Issue #10).

    Koristi SAMO kada sagovornik izričito želi otkazati već rezervirani termin:
    termin prethodno ponoviti u jednoj rečenici i dobiti njegovu potvrdu.
    Otkazuje se samo ta jedna rezervacija.
    """
    return core.cancel_callback(_state(context), proposal_id)


@function_tool(name="send_offer")
async def _bs_send_offer(
    context: RunContext,
    package_id: Annotated[str, "ID paketa iz kataloga"],
    email: Annotated[str, "E-mail adresa sagovornika za ponudu"],
) -> dict[str, Any]:
    """Šalje ponudu za paket iz kataloga e-poštom.

    Koristi samo nakon izričitog pristanka sagovornika i s njegovom navedenom
    e-mail adresom. Kod invalid_email pitaj za adresu.
    """
    return core.send_offer(_state(context), package_id, email)


@function_tool(name="transfer_to_human")
async def _bs_transfer_to_human(
    context: RunContext,
    reason: Annotated[str, "Razlog predaje, npr. 'Sagovornik želi ljudskog sagovornika'"],
) -> dict[str, Any]:
    """Predaje sagovornika ljudskom prodajnom predstavniku.

    Koristi čim sagovornik želi razgovarati s čovjekom ili razgovor eskalira.
    Ne raspravljaj, samo predaj.
    """
    return core.request_human(_state(context), reason)


@function_tool(name="log_call_outcome")
async def _bs_log_call_outcome(
    context: RunContext,
    outcome: Annotated[
        Literal[
            "qualified", "pitch", "callback_booked", "callback_cancelled",
            "offer_sent", "declined", "do_not_call", "human_handoff",
        ],
        "Ishod razgovora: 'qualified', 'pitch', 'callback_booked', 'callback_cancelled', "
        "'offer_sent', 'declined', 'do_not_call' ili 'human_handoff'",
    ],
) -> dict[str, Any]:
    """Bilježi ishod razgovora.

    Koristi tačno jednom pred kraj razgovora s odgovarajućim ishodom.
    """
    return core.log_call_outcome(_state(context), outcome)


def build_qualifier_tools_bs() -> list:
    """Bosnisches Tool-Set für den QualifierAgentBs (ohne Verkaufs-Tools)."""
    return [
        _bs_lookup_company,
        _bs_check_do_not_call,
        _bs_update_lead,
        _bs_transfer_to_human,
        _bs_log_call_outcome,
    ]


def build_sales_tools_bs() -> list:
    """Bosnisches Tool-Set für den SalesAgentBs (Verkaufs-Phase)."""
    return [
        _bs_list_packages,
        _bs_get_package_details,
        _bs_propose_callback,
        _bs_book_callback,
        _bs_cancel_callback,
        _bs_send_offer,
        _bs_transfer_to_human,
        _bs_update_lead,
        _bs_log_call_outcome,
    ]
