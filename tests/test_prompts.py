"""Deterministische Tests der Prompt-Texte (de + bs) — kein LiveKit, kein LLM.

Pinnen die Sprachregel aus Issue #13: Der Agent kündigt interne Prüfungen
und Werkzeug-Einsätze gegenüber dem Anrufer NICHT an und erwähnt die
Sperrliste nicht. Die alten, ansagenden Formulierungen dürfen nicht
wieder auftauchen; beide Sprachvarianten müssen die Regel spiegeln.
"""

PROMPT_KONSTANTEN = (
    "PLATTFORM_NAME",
    "AGENT_NAME",
    "AI_DISCLOSURE",
    "_SHARED_RULES",
    "_CONVERSATION_POLICIES",
    "QUALIFIER_DATA_RULES",
    "SALES_DATA_RULES",
    "QUALIFIER_INSTRUCTIONS",
    "SALES_INSTRUCTIONS",
    "BACKEND_INSTRUCTIONS",
)


def _all_texts(module) -> str:
    return "\n".join(value for value in vars(module).values() if isinstance(value, str))


def test_de_keine_pruef_ansagen_mehr():
    from telesales import prompts

    text = _all_texts(prompts)
    for old in ("sage kurz, was du prüfst", "was du gerade prüfst"):
        assert old not in text


def test_bs_keine_pruef_ansagen_mehr():
    from telesales import prompts_bs

    text = _all_texts(prompts_bs)
    for old in ("reci šta provjeravaš", "šta provjeravaš"):
        assert old not in text


def test_stillregel_in_beiden_sprachen():
    from telesales import prompts, prompts_bs

    assert "Führe Prüfungen still im Hintergrund aus" in _all_texts(prompts)
    assert "Provjere obavi tiho u pozadini" in _all_texts(prompts_bs)


def test_do_not_call_ohne_listen_bezug():
    from telesales import prompts, prompts_bs

    assert "OHNE die Sperrliste" in _all_texts(prompts)
    assert "BEZ spominjanja liste blokade" in _all_texts(prompts_bs)


def test_sprachvarianten_spiegeln_konstanten():
    from telesales import prompts, prompts_bs

    for name in PROMPT_KONSTANTEN:
        assert hasattr(prompts, name), f"de fehlt {name}"
        assert hasattr(prompts_bs, name), f"bs fehlt {name}"


def test_qualifier_delegiert_still_ans_backoffice():
    """Graphify-Thread prompts.py:44: kein Widerspruch „eigene Werkzeuge" vs.
    „keine Werkzeuge" — die Prüfung wird werkzeug-agnostisch delegiert."""
    from telesales import prompts, prompts_bs

    de = _all_texts(prompts)
    assert "delegierst du still ans Backoffice" in de
    assert "eigenen Werkzeugen" not in de
    bs = _all_texts(prompts_bs)
    assert "delegiraj tiho backofficeu" in bs
    assert "svojim alatima" not in bs


def test_do_not_call_ist_kein_werkzeugfehler():
    """Graphify-Thread prompts.py:30: do_not_call ist ein fachliches Ergebnis,
    kein Fehler — keine „gerade nicht möglich"-Meldung an gesperrte Anrufer."""
    from telesales import prompts, prompts_bs

    de = _all_texts(prompts)
    assert 'Ausnahme "do_not_call"' in de
    assert "invalid_email, do_not_call" not in de
    bs = _all_texts(prompts_bs)
    assert 'Izuzetak "do_not_call"' in bs
    assert "invalid_email, do_not_call" not in bs


def test_werkzeugfehler_ohne_interne_codes():
    """Graphify-Thread prompts.py:127 (P3): Das Backend gibt Werkzeugfehler
    anruferfreundlich weiter, ohne interne Fehlercodes an das Voice-Modell
    zu reichen (das sie laut Sprechregeln nicht aussprechen darf)."""
    from telesales import prompts, prompts_bs

    de = _all_texts(prompts)
    assert "nenne keine internen Fehlercodes" in de
    assert "melde ihn sachlich weiter" not in de
    bs = _all_texts(prompts_bs)
    assert "ne navodi interne kodove grešaka" in bs
    assert "proslijedi je objektivno" not in bs


def test_gpt_live_policy_abschnitte_in_beiden_sprachen():
    from telesales import prompts, prompts_bs

    for module in (prompts, prompts_bs):
        for instructions in (module.QUALIFIER_INSTRUCTIONS, module.SALES_INSTRUCTIONS):
            for heading in (
                "Backchannel policy:",
                "Interruption policy:",
                "Delegation policy:",
            ):
                assert heading in instructions


def test_unterbrochene_pflichtansage_wird_in_beiden_sprachen_wiederholt():
    """Graphify PR #20: Barge-in darf die wörtliche KI-Ansage nicht verlieren."""
    from telesales import prompts, prompts_bs

    de = " ".join(prompts._CONVERSATION_POLICIES.split())
    assert "Pflichtansage zur KI-Kennzeichnung" in de
    assert "wiederhole sie danach vollständig und wörtlich" in de
    assert "bevor du auf seine neueste Anfrage eingehst" in de

    bs = " ".join(prompts_bs._CONVERSATION_POLICIES.split())
    assert "obavezna najava o AI" in bs
    assert "ponovi je zatim u cijelosti i doslovno" in bs
    assert "prije nego što odgovoriš na njegov najnoviji zahtjev" in bs


def test_interruption_policy_behaelt_sofortstopp_und_ersetzungs_regel():
    from telesales import prompts, prompts_bs

    de = " ".join(prompts._CONVERSATION_POLICIES.split())
    assert "stoppe sofort zu sprechen" in de
    assert "bereits ersetzte inhaltliche Antwort nicht fort" in de

    bs = " ".join(prompts_bs._CONVERSATION_POLICIES.split())
    assert "odmah prestani govoriti" in bs
    assert "Ne nastavljaj stari sadržaj" in bs


def test_stoppwunsch_hat_vorrang_vor_pflichtansagen_wiederholung():
    """Graphify PR #20: Stopp/Warte und stani/sačekaj dürfen nicht überstimmt werden."""
    from telesales import prompts, prompts_bs

    de = " ".join(prompts._CONVERSATION_POLICIES.split())
    assert 'hat der Anrufer nicht "Stopp" oder "Warte" gesagt' in de
    assert "hat der Stopwunsch Vorrang" in de
    assert "wiederhole die Pflichtansage nicht" in de

    bs = " ".join(prompts_bs._CONVERSATION_POLICIES.split())
    assert "sagovornik nije zatražio da staneš ili sačekaš" in bs
    assert "njegov zahtjev ima prednost" in bs
    assert "ne ponavljaj obaveznu najavu" in bs


def test_pflichtansage_wird_nach_stop_vor_anderem_inhalt_nachgeholt():
    """Graphify PR #20: Stop pausiert, aber verwirft die Pflichtansage nicht."""
    from telesales import prompts, prompts_bs

    de = " ".join(prompts._CONVERSATION_POLICIES.split())
    assert "wiederhole die Pflichtansage nicht sofort" in de
    assert "bevor du irgendeinen anderen Inhalt sprichst" in de
    assert "sobald der Anrufer das Gespräch fortsetzt" in de

    bs = " ".join(prompts_bs._CONVERSATION_POLICIES.split())
    assert "ne ponavljaj obaveznu najavu odmah" in bs
    assert "prije bilo kakvog drugog sadržaja" in bs
    assert "kada sagovornik nastavi razgovor" in bs


def test_voice_sales_texte_ohne_konkrete_toolnamen():
    from telesales import prompts, prompts_bs

    assert "cancel_callback" not in prompts.SALES_INSTRUCTIONS
    assert "cancel_callback" not in prompts_bs.SALES_INSTRUCTIONS


def test_backend_delegation_bleibt_sequenziell():
    from telesales import prompts, prompts_bs

    assert "nacheinander aus" in prompts.BACKEND_INSTRUCTIONS
    assert "jedan za drugim" in prompts_bs.BACKEND_INSTRUCTIONS
    assert "aktiven Buchung" in prompts.BACKEND_INSTRUCTIONS
    assert "aktivne rezervacije" in " ".join(prompts_bs.BACKEND_INSTRUCTIONS.split())
