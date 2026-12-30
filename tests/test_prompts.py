"""Deterministische Tests der Prompt-Texte (de + bs) — kein LiveKit, kein LLM.

Pinnen die Sprachregel aus Issue #13: Der Agent kündigt interne Prüfungen
und Werkzeug-Einsätze gegenüber dem Anrufer NICHT an und erwähnt die
Sperrliste nicht. Die alten, ansagenden Formulierungen dürfen nicht
wieder auftauchen; beide Sprachvarianten müssen die Regel spiegeln.
"""

PROMPT_KONSTANTEN = (
    "PLATTFORM_NAME",
    "AGENT_NAME",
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


def test_qualifier_startet_erst_nach_erster_aeusserung():
    """PR #20: Kein Autostart; der Angerufene muss sich zuerst melden."""
    from telesales import prompts, prompts_bs

    de = " ".join(prompts.QUALIFIER_INSTRUCTIONS.split())
    assert "Sprich nicht von dir aus" in de
    assert "Warte, bis sich der Angerufene zuerst meldet" in de
    assert "PFLICHT ZUM GESPRÄCHSBEGINN" not in de

    bs = " ".join(prompts_bs.QUALIFIER_INSTRUCTIONS.split())
    assert "Ne govori samoinicijativno" in bs
    assert "Sačekaj da se sagovornik prvi javi" in bs
    assert "OBAVEZNO NA POČETKU RAZGOVORA" not in bs


def test_keine_automatische_pflichtansage_mehr():
    """PR #20: Die entfernte Pflichtansage darf nicht über Alttexte zurückkommen."""
    from telesales import prompts, prompts_bs

    for module in (prompts, prompts_bs):
        text = _all_texts(module)
        assert "Pflichtansage" not in text
        assert "Pflicht-Ansage" not in text
        assert "obavezna najava" not in text
        assert not hasattr(module, "AI_DISCLOSURE")
        assert not hasattr(module, "QUALIFIER_ON_ENTER")


def test_direkte_ki_frage_bleibt_wahrheitsgemaess():
    """Ohne Pflichtansage darf eine direkte Mensch/KI-Frage nicht ausweichen."""
    from telesales import prompts, prompts_bs

    de = " ".join(prompts._SHARED_RULES.split())
    assert "Wirst du direkt gefragt" in de
    assert "Du bist ein KI-Assistent, kein Mensch" in de

    bs = " ".join(prompts_bs._SHARED_RULES.split())
    assert "Ako te neko direktno pita" in bs
    assert "ti si AI asistent, a ne čovjek" in bs


def test_interruption_policy_behaelt_sofortstopp_und_ersetzungs_regel():
    from telesales import prompts, prompts_bs

    de = " ".join(prompts._CONVERSATION_POLICIES.split())
    assert "stoppe sofort zu sprechen" in de
    assert "bereits ersetzte inhaltliche Antwort nicht fort" in de

    bs = " ".join(prompts_bs._CONVERSATION_POLICIES.split())
    assert "odmah prestani govoriti" in bs
    assert "Ne nastavljaj stari sadržaj" in bs


def test_stoppwunsch_hat_weiterhin_vorrang():
    """Die Entfernung der Pflichtansage ändert den sofortigen Stop nicht."""
    from telesales import prompts, prompts_bs

    de = " ".join(prompts._CONVERSATION_POLICIES.split())
    assert "hat der Stopwunsch Vorrang" in de
    assert "Pflichtansage" not in de

    bs = " ".join(prompts_bs._CONVERSATION_POLICIES.split())
    assert "njegov zahtjev ima prednost" in bs
    assert "obavezna najava" not in bs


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
