"""Direkte GPT-Live-Konfiguration über OpenAI mit eigenem API-Key.

Die externen Modellvariablen dürfen das aus LiveKit Inference bekannte
Provider-Präfix behalten. An die OpenAI-API geht dagegen nur der nackte
Modell-Slug. Die Funktionen sind bewusst ohne Netzwerkaufrufe testbar;
"build_llm" ist die einzige Stelle, die das Plugin-Objekt erzeugt.
"""
from __future__ import annotations

import os
from collections.abc import Mapping
from urllib.parse import urlparse

from livekit.plugins import openai as openai_plugin

DEFAULT_MODEL = "openai/gpt-live-1.2"
DEFAULT_BACKEND_MODEL = "gpt-6-luna"
DEFAULT_OPENAI_BASE_URL = "https://api.openai.com/v1"
DEFAULT_VOICE = "marin"

Env = Mapping[str, str]


def _resolve_env(env: Env | None) -> Env:
    return os.environ if env is None else env


def _clean(value: str | None) -> str:
    return value.strip() if value else ""


def _first_env(env: Env, *names: str, default: str) -> str:
    for name in names:
        if value := _clean(env.get(name)):
            return value
    return default


def openai_model_id(model: str) -> str:
    """Normalisiert eine GPT-Live-ID für die direkte OpenAI-API."""
    slug = _clean(model).removeprefix("openai/")
    if not slug.startswith("gpt-live-") or "/" in slug:
        raise ValueError(
            "Ungültiges GPT-Live-Modell. Erwartet wird 'openai/gpt-live-1.2' "
            "oder 'gpt-live-1.2'."
        )
    return slug


def backend_model_id(model: str) -> str:
    """Validiert den nackten Slug des Backend-Responses-Modells."""
    slug = _clean(model)
    if not slug or "/" in slug:
        raise ValueError(
            "Ungültiges Backend-Modell. Erwartet wird ein nackter Slug wie "
            "'gpt-6-luna' ohne Provider-Präfix."
        )
    return slug


def voice_model_for_lang(lang: str, env: Env | None = None) -> str:
    """Löst die Voice-ID auf; unbekannte Sprachcodes fallen wie bisher auf DE."""
    environment = _resolve_env(env)
    names = (
        ("TELESALES_MODEL_BS", "TELESALES_MODEL")
        if lang == "bs"
        else ("TELESALES_MODEL",)
    )
    return openai_model_id(_first_env(environment, *names, default=DEFAULT_MODEL))


def backend_model_for_lang(lang: str, env: Env | None = None) -> str:
    """Löst das Backend-Modell mit BS-Fallback auf die gemeinsame Variable auf."""
    environment = _resolve_env(env)
    names = (
        ("TELESALES_BACKEND_MODEL_BS", "TELESALES_BACKEND_MODEL")
        if lang == "bs"
        else ("TELESALES_BACKEND_MODEL",)
    )
    return backend_model_id(
        _first_env(environment, *names, default=DEFAULT_BACKEND_MODEL)
    )


def voice_for_lang(lang: str, env: Env | None = None) -> str:
    """Liefert die Sprachstimme; BS verwendet weiterhin eine eigene Variable."""
    environment = _resolve_env(env)
    name = "TELESALES_VOICE_BS" if lang == "bs" else "TELESALES_VOICE"
    return _first_env(environment, name, default=DEFAULT_VOICE)


def openai_base_url(env: Env | None = None) -> str:
    """Liefert die explizite Route; ein Leerstring bedeutet den globalen Default."""
    url = _first_env(
        _resolve_env(env), "OPENAI_BASE_URL", default=DEFAULT_OPENAI_BASE_URL
    ).rstrip("/")
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("Ungültige OPENAI_BASE_URL; erwartet wird eine HTTP(S)-URL.")
    return url


def openai_api_key(env: Env | None = None) -> str:
    """Liest den Key, ohne ihn zu protokollieren oder auszugeben."""
    if key := _clean(_resolve_env(env).get("OPENAI_API_KEY")):
        return key
    raise ValueError("OPENAI_API_KEY fehlt oder ist leer.")


def build_llm(
    lang: str,
    backend_instructions: str,
    env: Env | None = None,
) -> openai_plugin.realtime.GPTLiveModel:
    """Baut das direkte GPT-Live-Modell für eine Sprache ohne Netzwerkcall."""
    if not _clean(backend_instructions):
        raise ValueError("BACKEND_INSTRUCTIONS darf nicht leer sein.")
    environment = _resolve_env(env)
    return openai_plugin.realtime.GPTLiveModel(
        model=voice_model_for_lang(lang, environment),
        voice=voice_for_lang(lang, environment),
        api_key=openai_api_key(environment),
        base_url=openai_base_url(environment),
        delegation="responses",
        responses_options={
            "model": backend_model_for_lang(lang, environment),
            "instructions": backend_instructions,
            "parallel_tool_calls": False,
            "reasoning": {"effort": "medium"},
        },
    )
