---
name: agent-anpassen
description: Load this skill when the user wants to change the voice agent in this telesales repo — names, texts, prices, packages, use cases, workflows, tools, model, or voice. Covers the full change procedure from routing the edit to verifying with tests.
---

# Agent anpassen

Ziel: die gewünschte Änderung an der richtigen Stelle umsetzen und nachweisen, dass der Agent weiterhin korrekt arbeitet.

## Schritte

1. **Änderung routen.** Die Zuordnung Aufgabe → Datei steht in `AGENTS.md` („Änderung routen"). Bei Workflow-Änderungen zusätzlich `src/telesales/agents.py` und die betroffenen ADRs in `docs/adr/` lesen.
2. **Ändern.** Konventionen aus `AGENTS.md` beachten: Code owns State, Tools liefern Fakten, bei Prompt-Änderungen beide GPT-Live-Instruction-Schichten prüfen (ADR-0001).
3. **Logik-Tests:** `uv run pytest tests/test_core.py` — müssen grün sein. Bei Änderungen an `core.py` fehlende Fälle als neue Tests in `tests/test_core.py` ergänzen.
4. **Turn-Tests:** `uv run pytest tests/agent` — braucht `.env`-Credentials und verursacht LLM-Kosten; dem Nutzer kurz ansagen. Fehlschläge triagieren: Agent-Bug (zuerst Prompt und Tool-Beschreibungen prüfen), Test-Bug (Assertion zu starr, z. B. `expect[-1]` → `last_assistant_message()` nutzen), oder beabsichtigtes neues Verhalten (dann Test und ggf. Szenario anpassen).
5. **Szenarien mitprüfen:** betroffene Szenarien in `scenarios.yaml` an die neue Erwartung anpassen; `agent_expectations` als Ergebnis formulieren (bei Guardrails ist das Refusen der Pass-Fall).
6. **Abschließen:** dem Nutzer melden, was geändert wurde, welche Tests mit welchem Ergebnis liefen und was nicht verifiziert wurde. Committen nur auf Wunsch des Nutzers (Trailer gemäß `AGENTS.md`).

Fertig ist der Schritt, wenn: Änderung umgesetzt, Logik-Tests grün, Turn-Tests gelaufen (oder begründeter Grund für das Überspringen genannt) und Szenarien geprüft sind.
