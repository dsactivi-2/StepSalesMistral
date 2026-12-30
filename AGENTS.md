# AGENTS.md

Anweisungen für Coding-Agenten in diesem Repo. Übersicht: [README.md](README.md) · Architektur-Entscheidungen: [docs/adr/](docs/adr/) · wiederkehrende Abläufe: [.vibe/skills/](.vibe/skills/)

## Projekt

LiveKit-Voice-Agent (Deutsch, Outbound-Telesales für Stellenanzeigen) auf GPT-Live via LiveKit Inference. Einstieg: `src/agent.py` → `src/telesales/main.py`.

## Dokumentations-Landkarte

Alle Dokumente des Repos mit Ort und Pflege-Anweisung — bei Änderungen immer die betroffene Zeile mitpflegen:

| Dokument | Ort | Wann pflegen |
|---|---|---|
| Projektübersicht | `README.md` | bei Struktur- oder Setup-Änderungen |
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
| Modell, Stimme, Backend-Modell | `.env` (`TELESALES_MODEL`, `TELESALES_VOICE`, `TELESALES_VOICE_BS`, `TELESALES_BACKEND_MODEL`) |
| Sprachvariante starten | `TELESALES_LANGUAGE=bs lk agent dev` – eigener Worker pro Sprache (siehe `main.py`) |
| Kompletter Änderungs-Ablauf | Skill `agent-anpassen` |
| Simulationen | Skill `simulationen-laufen-lassen` |

## Befehle

```bash
uv sync                                   # Umgebung aufbauen
uv run pytest tests/test_core.py          # Logik-Tests: schnell, deterministic, keine Kosten
uv run pytest tests/agent                 # Turn-Tests: braucht .env-Credentials, LLM-Kosten
lk agent dev                              # Terminal 1: Agent mit Hot Reload
lk agent console                          # Terminal 2: mit dem Agenten sprechen
lk agent simulate audio --scenarios scenarios.yaml  # kostet, GPT-Live nur Audio → Skill simulationen-laufen-lassen
```

## Konventionen (nicht aus dem Code ersichtlich)

- **Code owns State, Modell interpretiert** (ADR-0002): Regeln (Sperrliste, Preise, Buchung, Validierung) liegen in `core.py` und werden vom Code erzwungen, nie nur im Prompt erbeten. Tools in `tools.py` bleiben dünne Wrapper und liefern Fakten, keine Sätze; ihre Docstrings sagen, WANN sie zu nutzen sind.
- **GPT-Live hat zwei Instruction-Sets** (ADR-0001): Voice-Modell (Agenten-Instructions) und Backend-Modell (`BACKEND_INSTRUCTIONS`). Prompt-Änderungen betreffen beide Schichten.
- **SDK-Limit: eine `rtc_session` pro Prozess** (livekit-agents 1.9.7, gegen den installierten SDK verifiziert). Sprachvarianten laufen als **eigene Worker** mit `TELESALES_LANGUAGE` und eigenem Dispatch-Namen – niemals zwei Registrierungen im selben Prozess und keine globalen Sprach-Variablen (Vermischung vermeiden). Sprach-Texte: `prompts.py` (de) / `prompts_bs.py` (bs); Enum-Werte in Tool-Texten bleiben englisch (code-owned).
- **Turn-Tests reihenfolge-unabhängig schreiben:** nach einer Antwort können noch Tool-Calls folgen — den Helfer `last_assistant_message()` aus `tests/agent/conftest.py` benutzen, nicht `expect[-1]`.
- **LiveKit-Fakten nachschlagen statt raten:** vor LiveKit-Code `lk docs search "<thema>"` nutzen, CLI-Flags gegen `--help` prüfen. SDK und Docs ändern sich schnell.
- **Graphify MCP (Claude Code):** Für dieses Projekt in `~/.claude.json` als HTTP-Server `graphify` (`https://api.graphify.com/mcp`) hinterlegt. Auf einem neuen Rechner mit `claude mcp add --transport http graphify https://api.graphify.com/mcp` einrichten und danach OAuth mit `claude mcp login graphify` durchführen. Die Tools gelten nur in Claude Code, nicht automatisch in Vibe.
- **Schwer umkehrbare Entscheidungen als ADR** in `docs/adr/` festhalten (fortlaufende Nummer, Dateiname mit Slug, kurz: Kontext, Entscheidung, Begründung).
- Nach Prompt-/Tool-Änderungen: Tests laufen lassen und betroffene Szenarien in `scenarios.yaml` mitprüfen (Ablauf: Skill `agent-anpassen`).

## Issues und ADRs pflegen

- **Aufgaben und Bugs als GitHub Issues führen** (Repo `dsactivi-2/StepSalesMistral`): neue Features, Fehler und größere Änderungen als Issue anlegen — mit Label (`bug`, `enhancement`, `dokumentation`) und einem prüfbaren Acceptance-Kriterium. Die Issue-Nummer in Branch-Namen und Commit-Nachrichten referenzieren; das Issue schließen, sobald der zugehörige PR gemergt ist. Vor neuer Arbeit offene Issues kurz sichten, damit nichts doppelt angelegt wird.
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
