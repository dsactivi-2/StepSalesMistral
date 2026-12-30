# AGENTS.md

Anweisungen für Coding-Agenten in diesem Repo. Übersicht: [README.md](README.md) · Architektur-Entscheidungen: [docs/adr/](docs/adr/) · wiederkehrende Abläufe: [.vibe/skills/](.vibe/skills/)

## Projekt

LiveKit-Voice-Agent (Deutsch/Bosnisch, Outbound-Telesales für Stellenanzeigen) auf GPT-Live 1.2 direkt über OpenAI mit globalem Endpunkt. Einstieg: `src/agent.py` → `src/telesales/main.py`; Modellfactory: `src/telesales/models.py`.

## Dokumentations-Landkarte

Alle Dokumente des Repos mit Ort und Pflege-Anweisung — bei Änderungen immer die betroffene Zeile mitpflegen:

| Dokument | Ort | Wann pflegen |
|---|---|---|
| Projektübersicht | `README.md` | bei Struktur- oder Setup-Änderungen |
| Agentenübersicht & Bewertung | `docs/agenten-uebersicht.md` | bei **jedem Agenten-PR** verpflichtend: Stammdaten, Version/Stand, Erstellungsdatum, belegte Testläufe und finale Benotung pflegen |
| Agenten-Regeln | `AGENTS.md` (diese Datei) | bei neuen Konventionen, Befehlen oder Sicherheitsregeln |
| Claude-Code-Einstieg | `CLAUDE.md` | nur Verweis auf AGENTS.md — keine doppelten Regeln pflegen |
| Architektur-Entscheidungen | `docs/adr/` | bei schwer umkehrbaren Entscheidungen; Status bei Revidierung (s. „Issues und ADRs pflegen") |
| Research-Berichte | `docs/research/` | bei neuen Recherchen; Primärquellen und Verifikationsgrenzen pflegen |
| Aufgaben & Bugs | GitHub Issues (`dsactivi-2/StepSalesMistral`) | s. Abschnitt „Issues und ADRs pflegen" |
| Wiederkehrende Abläufe | `.vibe/skills/*/SKILL.md` | bei neuen wiederkehrenden Verfahren; die `description` sagt, wann der Skill laden soll |
| Gesprächs-Erwartungen | `scenarios.yaml` (de), `scenarios.bs.yaml` (bs) | bei Verhaltensänderungen am Agenten (Ablauf: Skill `agent-anpassen`) |

## Änderung routen (Aufgabe → Datei)

| Aufgabe | Datei |
|---|---|
| Namen, Texte, Gesprächsführung, Phasen-Regeln | `src/telesales/prompts.py` (de) / `prompts_bs.py` (bs) |
| Preise, Pakete, Firmen-Daten, Sperrliste, Buchungs- und Validierungsregeln | `src/telesales/core.py` |
| Neue Tools | Logik in `core.py`, de- + bs-Wrapper in `tools.py` (`build_*_bs()`), Registrierung in `agents.py` |
| Workflow, Handoffs, Tool-Zuordnung je Phase | `src/telesales/agents.py` |
| Agentenübersicht, Testhistorie und persönliche Bewertung | `docs/agenten-uebersicht.md` |
| Modell, Stimme, Backend-Modell, OpenAI-Route | Factory in `src/telesales/models.py`; `.env` (`OPENAI_API_KEY`, `OPENAI_BASE_URL`, `TELESALES_MODEL`, `TELESALES_MODEL_BS`, `TELESALES_BACKEND_MODEL`, `TELESALES_BACKEND_MODEL_BS`, `TELESALES_VOICE`, `TELESALES_VOICE_BS`) |
| Sprachvariante starten | `TELESALES_LANGUAGE=bs lk agent dev` – eigener Worker pro Sprache (siehe `main.py`) |
| Kompletter Änderungs-Ablauf | Skill `agent-anpassen` |
| Simulationen | Skill `simulationen-laufen-lassen` |

## Befehle

```bash
uv sync                                   # Python 3.13 aus .python-version; Umgebung aufbauen
uv run pytest tests/test_core.py tests/test_prompts.py tests/test_models.py tests/agent/test_transfer_guard.py -q  # deterministisch, keine Kosten
uv run pytest tests/agent                 # Turn-Tests: braucht .env-Credentials, LLM-Kosten
lk agent dev                              # Terminal 1: Agent mit Hot Reload
lk agent console                          # Terminal 2: mit dem Agenten sprechen
lk agent simulate audio --scenarios scenarios.yaml  # kostet, GPT-Live nur Audio → Skill simulationen-laufen-lassen
```

## Konventionen (nicht aus dem Code ersichtlich)

- **Python 3.13 ist zentral gepinnt** (`.python-version`): `uv sync`, lokale Tests und CI sollen dieselbe Version verwenden; `onnxruntime 1.32.0` hat kein CPython-3.15-Wheel.
- **Code owns State, Modell interpretiert** (ADR-0002): Regeln (Sperrliste, Preise, Buchung, Validierung) liegen in `core.py` und werden vom Code erzwungen, nie nur im Prompt erbeten. Tools in `tools.py` bleiben dünne Wrapper und liefern Fakten, keine Sätze; ihre Docstrings sagen, WANN sie zu nutzen sind.
- **GPT-Live hat zwei Instruction-Sets** (ADR-0009): Voice-Modell (Agenten-Instructions) und Backend-Modell (`BACKEND_INSTRUCTIONS`). Prompt-Änderungen betreffen beide Schichten.
- **Direkte OpenAI-Konfiguration** (ADR-0009): Externe Voice-IDs dürfen `openai/` tragen, das Plugin erhält nur den nackten Slug. BS-Modellvariablen haben Fallback auf die gemeinsamen Variablen. Die Standardroute ist global und bedeutet keine US-/EU-Zusage. Lokale Silero-VAD wird per Prewarm explizit übergeben; `parallel_tool_calls=False`, Reasoning zunächst `medium`, kein automatischer Provider-/Regionen-Fallback.
- **SDK-Limit: eine `rtc_session` pro Prozess** (livekit-agents 1.9.7, gegen den installierten SDK verifiziert). Sprachvarianten laufen als **eigene Worker** mit `TELESALES_LANGUAGE` und eigenem Dispatch-Namen – niemals zwei Registrierungen im selben Prozess und keine globalen Sprach-Variablen (Vermischung vermeiden). Sprach-Texte: `prompts.py` (de) / `prompts_bs.py` (bs); Enum-Werte in Tool-Texten bleiben englisch (code-owned).
- **Turn-Tests reihenfolge-unabhängig schreiben:** nach einer Antwort können noch Tool-Calls folgen — den Helfer `last_assistant_message()` aus `tests/agent/conftest.py` benutzen, nicht `expect[-1]`.
- **LiveKit-Fakten nachschlagen statt raten:** vor LiveKit-Code `lk docs search "<thema>"` nutzen, CLI-Flags gegen `--help` prüfen. SDK und Docs ändern sich schnell.
- **Graphify MCP (Claude Code):** Für dieses Projekt in `~/.claude.json` als HTTP-Server `graphify` (`https://api.graphify.com/mcp`) hinterlegt. Auf einem neuen Rechner mit `claude mcp add --transport http graphify https://api.graphify.com/mcp` einrichten und danach OAuth mit `claude mcp login graphify` durchführen. Die Tools gelten nur in Claude Code, nicht automatisch in Vibe.
- **Schwer umkehrbare Entscheidungen als ADR** in `docs/adr/` festhalten (fortlaufende Nummer, Dateiname mit Slug, kurz: Kontext, Entscheidung, Begründung).
- Nach Prompt-/Tool-Änderungen: Tests laufen lassen und betroffene Szenarien in `scenarios.yaml` mitprüfen (Ablauf: Skill `agent-anpassen`).

## Agentenübersicht bei jedem Agenten-PR pflegen

Vor dem Erstellen und vor dem Merge eines PR, der Agenten, Prompts, Tools, Modelle, Sprachen oder deren Tests ändert, [docs/agenten-uebersicht.md](docs/agenten-uebersicht.md) aktualisieren:

1. Neue oder geänderte Agenten mit Klasse, Projektversion/Code-Stand, Sprache/Dispatch, Ist-Modellen und kurzer Verantwortung eintragen; Zielplanungen vom Ist-Zustand trennen.
2. Bei neuen Agenten das Erstellungsdatum aus dem Einführungscommit belegen. Vorhandene Erstellungsdaten nicht durch spätere Fixes überschreiben.
3. „Erster belegter Test“ nur einmal mit Datum, Ergebnis und Link/Befehl setzen; „Letzter belegter Test“ mit dem tatsächlich neuesten Lauf aktualisieren. Nur Läufe zählen, in denen der Testschritt nachweisbar ausgeführt wurde; Setup-Abbrüche ohne Testexecution zählen nicht. Nicht ausgeführte Turn-/Audio-Tests ausdrücklich als nicht verifiziert kennzeichnen.
4. Die finale Benotung nur aus der vom Nutzer ausgefüllten 10-Fragen-Matrix (je 1–5 Sterne) übernehmen und niemals selbst Sterne vergeben. Nicht belegte Daten als „nicht belegt“ markieren.
5. Im PR-Beschrieb die Aktualisierung der Übersicht erwähnen sowie Dokumentlinks und die passenden Projekt-Checks prüfen.

## Coding-Agenten: Push- und Deploy-Ziel prüfen

- Vor jedem Push `git remote -v`, `git branch --show-current` und `git rev-parse HEAD` lesen und mit dem ausdrücklich freigegebenen Repo, Branch und PR abgleichen. Nur den exakt autorisierten Remote und Branch pushen; bei Abweichung oder Unsicherheit stoppen und fragen.
- Vor jedem Deploy zusätzlich Zielplattform, LiveKit-Projekt, Agent-Name/Deployment und Web-Test-/Produktiv-Modus benennen und genau dafür eine Freigabe einholen. Nicht aus einem alten README-Status auf das aktuelle Ziel schließen.
- Diese manuellen Regeln gelten nur für Coding-Agenten. Sie ändern keine Voice-Agenten und keine Dispatch-Namen; die bestehenden Freigaben und Pflicht-Checks bleiben zusätzlich erforderlich.

## Issues und ADRs pflegen

- **Aufgaben und Bugs als GitHub Issues führen** (Repo `dsactivi-2/StepSalesMistral`): neue Features, Fehler und größere Änderungen als Issue anlegen — mit Label (`bug`, `enhancement`, `documentation`) und einem prüfbaren Acceptance-Kriterium. Die Issue-Nummer in Branch-Namen und Commit-Nachrichten referenzieren; das Issue schließen, sobald der zugehörige PR gemergt ist. Vor neuer Arbeit offene Issues kurz sichten, damit nichts doppelt angelegt wird.
- **ADRs aktiv pflegen** (`docs/adr/`): neue schwer umkehrbare Entscheidungen als neue Datei mit fortlaufender Nummer anlegen. Wird eine Entscheidung revidiert, den Status der alten ADR im Frontmatter auf `deprecated` oder `superseded by ADR-NNNN` setzen, statt sie still umzuschreiben. ADR-Änderungen im PR-Beschrieb erwähnen.

## Sicherheit

- `.env` lokal halten und niemals committen (steht in `.gitignore`; Credentials bleiben auf der Maschine).
- Kostenpflichtige Aktionen — Simulationen, Deploys, Nummernkauf, SIP-Trunk — erst nach ausdrücklicher Zustimmung des Nutzers ausführen und die Kosten vorher ansagen.
- Outbound-Telefonie in Deutschland: rechtliche Vorgaben (u. a. § 7 UWG) mit dem Auftraggeber klären, siehe README.

## Git

`main` ist durch das Ruleset „main-schutz (Standard)" geschützt: Änderungen gehen über einen **Feature-Branch + Pull Request**, direkte Pushes auf `main` werden abgelehnt. Vor dem Merge muss der Pflicht-Check **„Prüfungen (Mac)"** grün sein — das ist die GitHub Action in `.github/workflows/pruefungen.yml`, die die Logik-Tests (`tests/test_core.py`) ausführt.

Commit-Nachrichten mit Trailer abschließen:

```text
Generated by Mistral Vibe.
Co-Authored-By: Mistral Vibe <vibe@mistral.ai>
```
