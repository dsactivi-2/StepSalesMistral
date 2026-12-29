---
name: simulationen-laufen-lassen
description: Load this skill when the user wants to run, write, or evaluate agent simulations for this telesales agent — lk agent simulate, scenarios.yaml, judge verdicts, whole-conversation testing.
---

# Simulationen laufen lassen

Ganzgesprächs-Tests: ein simulierter Anrufer führt ein Szenario aus `scenarios.yaml`, ein Judge bewertet das Transkript. Läufe verursachen LLM-Kosten über das LiveKit-Konto des Nutzers.

## Schritte

1. **Kosten und Projekt klären.** Vor dem Lauf ansagen, dass Kosten entstehen, und die Zustimmung des Nutzers einholen. Prüfen, dass CLI-Projekt und `.env`-Projekt zusammenpassen: `lk agent simulate` meldet „Using project […]" — das muss zum Projekt aus `LIVEKIT_URL` in `.env` passen, sonst mit `--project` angleichen oder den Nutzer fragen.
2. **Lauf starten** aus dem Repo-Root: `lk agent simulate audio --scenarios scenarios.yaml` (bs: `TELESALES_LANGUAGE=bs lk agent simulate audio --scenarios scenarios.bs.yaml`). GPT-Live (DuplexModel) läuft **nur in Audio-Simulationen** – Text-Läufe brechen mit RuntimeError ab. Läufe **sequenziell** starten (parallele Läufe verursachten Worker-Timeouts, Issue #11) und Szenario-Termine auf Zukunftsdatum prüfen (Issue #7). Fehlende Scenario-IDs ergänzt die CLI in place (`--yes` überspringt die Rückfrage); die IDs danach committen (auf Wunsch des Nutzers).
3. **Ergebnisse lesen:** Urteil pro Szenario; bei Fehlschlag das Transkript über `lk agent simulate export` bzw. `get` lesen, statt zu raten. `list` findet die Run-ID.
4. **Jeden Fehlschlag triagieren:** (a) Agent-Bug → zuerst Prompt und Tool-Beschreibungen prüfen, fixen, danach die ganze Szenario-Datei erneut laufen lassen; (b) schlechtes Szenario → `agent_expectations` als überprüfbares Ergebnis umformulieren (bei Guardrails ist das Refusen der Pass-Fall, nie ein Verhalten, das nur durch Fehlverhalten erreichbar wäre); (c) Lücke in der simulierten Welt → deterministische Seed-Daten/Mocks im Agenten nötig.
5. **Wiederkehrende Fehlschläge** als Turn-Test in `tests/agent/` festnageln (Ablauf: Skill `agent-anpassen`), damit sie früher und billiger gefangen werden.

Fertig ist der Schritt, wenn: der Lauf durchgeführt wurde, jedes rote Szenario triagiert ist (Fix oder dokumentierte Entscheidung) und dem Nutzer Ergebnis sowie Kosten berichtet wurden.
