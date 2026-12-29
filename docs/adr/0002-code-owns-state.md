---
status: accepted
---
# Geschäftslogik ohne Framework: „Code owns State"

Entschieden: Alle prüfbaren Regeln liegen in `src/telesales/core.py` **ohne LiveKit-Abhängigkeiten**; `tools.py` ist eine dünne Wrapper-Schicht, `agents.py` komponiert nur. Guardrails (Do-Not-Call, Katalog-Preise, Validierungen) werden vom **Code erzwungen**, nicht vom Prompt erbeten.

**Warum:** Ein Prompt allein ist für Verkaufsregeln nicht zuverlässig genug — das Modell soll keine Preise erfinden und bei Sperrlisten-Einträgen nicht pitchen, deshalb refusieren die Tools selbst. Die Trennung macht die Logik ohne LLM und ohne Credentials deterministisch testbar (`tests/test_core.py`) und austauschbar (CRM-Stub → echte API mit gleicher Signatur, Tools und Tests bleiben unverändert).

**Consequences:** Neue Fachlogik gehört nach `core.py` plus Test in `tests/test_core.py`; Tool-Wrapper bleiben dünn und ihre Docstrings beschreiben, wann das Tool zu nutzen ist.
