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
