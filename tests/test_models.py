"""Deterministische Tests für die direkte OpenAI-/Silero-Verdrahtung.

Alle Modell-Konstruktoren werden mit einem Dummy-Key und expliziten
Umgebungs-Mappings aufgerufen. Es gibt keine Netzwerk- oder Modell-Calls.
"""
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from livekit.plugins import openai as openai_plugin
from livekit.plugins import silero

from telesales.models import (
    DEFAULT_BACKEND_MODEL,
    DEFAULT_MODEL,
    DEFAULT_OPENAI_BASE_URL,
    backend_model_for_lang,
    backend_model_id,
    build_llm,
    openai_base_url,
    openai_model_id,
    voice_model_for_lang,
)

DUMMY_KEY = "dummy-not-a-secret"


def make_env(**overrides: str) -> dict[str, str]:
    env = {"OPENAI_API_KEY": DUMMY_KEY}
    env.update(overrides)
    return env


def test_de_defaults_build_direct_gpt_live() -> None:
    model = build_llm("de", "backend-de", make_env())

    assert isinstance(model, openai_plugin.realtime.GPTLiveModel)
    assert DEFAULT_MODEL == "openai/gpt-live-1.2"
    assert DEFAULT_BACKEND_MODEL == "gpt-6-luna"
    assert model._opts.model == "gpt-live-1.2"
    assert model._opts.voice == "marin"
    assert model._opts.base_url == DEFAULT_OPENAI_BASE_URL
    assert model._opts.delegation == "responses"
    assert model._opts.responses == {
        "model": "gpt-6-luna",
        "instructions": "backend-de",
        "parallel_tool_calls": False,
        "reasoning": {"effort": "medium"},
    }


def test_bs_specific_variables_win() -> None:
    env = make_env(
        TELESALES_MODEL="openai/gpt-live-1.1",
        TELESALES_BACKEND_MODEL="gpt-5.6-luna",
        TELESALES_MODEL_BS="openai/gpt-live-1.2",
        TELESALES_BACKEND_MODEL_BS="gpt-6-luna",
    )

    assert voice_model_for_lang("bs", env) == "gpt-live-1.2"
    assert backend_model_for_lang("bs", env) == "gpt-6-luna"


def test_bs_falls_back_to_shared_variables() -> None:
    for bs_overrides in (
        {},
        {"TELESALES_MODEL_BS": " ", "TELESALES_BACKEND_MODEL_BS": ""},
    ):
        env = make_env(
            TELESALES_MODEL="openai/gpt-live-1.2",
            TELESALES_BACKEND_MODEL="gpt-6-luna",
            **bs_overrides,
        )
        assert voice_model_for_lang("bs", env) == "gpt-live-1.2"
        assert backend_model_for_lang("bs", env) == "gpt-6-luna"


def test_de_ignores_bs_variables_and_unknown_lang_uses_de() -> None:
    env = make_env(
        TELESALES_MODEL="openai/gpt-live-1.2",
        TELESALES_BACKEND_MODEL="gpt-6-luna",
        TELESALES_MODEL_BS="openai/gpt-live-1.1",
        TELESALES_BACKEND_MODEL_BS="gpt-5.6-luna",
    )

    for lang in ("de", "fr"):
        assert voice_model_for_lang(lang, env) == "gpt-live-1.2"
        assert backend_model_for_lang(lang, env) == "gpt-6-luna"


@pytest.mark.parametrize(
    ("external", "expected"),
    [
        ("openai/gpt-live-1.2", "gpt-live-1.2"),
        ("gpt-live-1.2", "gpt-live-1.2"),
        ("  openai/gpt-live-1.2  ", "gpt-live-1.2"),
    ],
)
def test_openai_model_id_accepts_supported_forms(external: str, expected: str) -> None:
    assert openai_model_id(external) == expected


@pytest.mark.parametrize(
    "invalid",
    ["", "openai/", "gpt-6-luna", "google/gpt-live-1.2", "openai/gpt-live-1.2/extra"],
)
def test_openai_model_id_rejects_invalid_values(invalid: str) -> None:
    with pytest.raises(ValueError, match="Ungültiges GPT-Live-Modell"):
        openai_model_id(invalid)


@pytest.mark.parametrize("invalid", ["", " ", "openai/gpt-6-luna"])
def test_backend_model_id_rejects_blank_or_prefixed_values(invalid: str) -> None:
    with pytest.raises(ValueError, match="Ungültiges Backend-Modell"):
        backend_model_id(invalid)


def test_base_url_defaults_blank_and_normalizes_custom_url() -> None:
    assert openai_base_url(make_env()) == "https://api.openai.com/v1"
    assert openai_base_url(make_env(OPENAI_BASE_URL="")) == "https://api.openai.com/v1"
    assert (
        openai_base_url(make_env(OPENAI_BASE_URL="https://example.test/v1/"))
        == "https://example.test/v1"
    )


def test_base_url_rejects_invalid_value_without_echoing_it() -> None:
    with pytest.raises(ValueError, match="Ungültige OPENAI_BASE_URL") as exc_info:
        openai_base_url(make_env(OPENAI_BASE_URL="not-a-url"))
    assert "not-a-url" not in str(exc_info.value)


@pytest.mark.parametrize("env", [{}, {"OPENAI_API_KEY": " "}])
def test_missing_api_key_is_rejected(env: dict[str, str]) -> None:
    with pytest.raises(ValueError, match="OPENAI_API_KEY fehlt"):
        build_llm("de", "backend", env)


def test_backend_instructions_are_required() -> None:
    with pytest.raises(ValueError, match="BACKEND_INSTRUCTIONS"):
        build_llm("de", " ", make_env())


def test_voice_variables_remain_language_specific() -> None:
    env = make_env(TELESALES_VOICE="juni", TELESALES_VOICE_BS="nuri")

    assert build_llm("de", "backend-de", env)._opts.voice == "juni"
    assert build_llm("bs", "backend-bs", env)._opts.voice == "nuri"


def test_prewarm_is_registered_and_loads_vad_once(monkeypatch: pytest.MonkeyPatch) -> None:
    from telesales import main

    vad = Mock(spec=silero.VAD)
    load = Mock(return_value=vad)
    monkeypatch.setattr(main.silero.VAD, "load", load)
    proc = SimpleNamespace(userdata={})

    assert main.server.setup_fnc is main._prewarm
    main._prewarm(proc)

    load.assert_called_once_with()
    assert proc.userdata["vad"] is vad


async def test_create_session_uses_explicit_vad(monkeypatch: pytest.MonkeyPatch) -> None:
    from telesales import main

    monkeypatch.setenv("OPENAI_API_KEY", DUMMY_KEY)
    monkeypatch.setenv("TELESALES_MODEL", "openai/gpt-live-1.2")
    monkeypatch.setenv("TELESALES_BACKEND_MODEL", "gpt-6-luna")
    monkeypatch.delenv("OPENAI_BASE_URL", raising=False)
    vad = Mock(spec=silero.VAD)

    session = main.create_session("de", vad=vad)
    try:
        assert session.vad is vad
        assert session._using_default_vad is False
    finally:
        await session.aclose()


def test_dispatch_names_are_unchanged(monkeypatch: pytest.MonkeyPatch) -> None:
    from telesales import main

    monkeypatch.delenv("TELESALES_AGENT_NAME", raising=False)
    assert main._agent_name("de") == "stellenanzeigen-telesales"
    assert main._agent_name("bs") == "stellenanzeigen-telesales-bs"

    monkeypatch.setenv("TELESALES_AGENT_NAME", "custom-dispatch")
    assert main._agent_name("bs") == "custom-dispatch"
