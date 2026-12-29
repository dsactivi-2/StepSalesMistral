"""Sprach-Auswahl: ordnet Sprachcode dem passenden Textmodul zu.

Bewusst ohne globalen „aktuellen Sprach"-Zustand: Die Sprache wird als
expliziter Parameter durchgereicht (Agenten-Klassen, Session-Bau). So können
die de- und bs-Variante im selben Worker nicht miteinander vermischt werden.
"""
from __future__ import annotations

from types import ModuleType

from . import prompts as _de
from . import prompts_bs as _bs

PROMPT_MODULES: dict[str, ModuleType] = {"de": _de, "bs": _bs}

SUPPORTED_LANGUAGES: tuple[str, ...] = tuple(PROMPT_MODULES)


def get_prompts(lang: str) -> ModuleType:
    """Liefert das Textmodul zur Sprache; unbekannte Codes fallen auf de zurück."""
    return PROMPT_MODULES.get(lang, _de)
