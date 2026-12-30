# Stellenanzeigen-Telesales Agent

Modularer **LiveKit-Voice-Agent** (Deutsch, Outbound): Er ruft Firmen an und
verkauft **Stellenanzeigen-Pakete** an die Personalabteilung. Gebaut auf
**GPT-Live** (`openai/gpt-live-1.1`) via **LiveKit Inference**.

**Modellplanung – noch nicht umgesetzt:** Für A und B ist `openai/gpt-live-1.2` direkt über die OpenAI-API als Zielbild festgehalten. A nutzt dies bereits über den globalen Endpunkt; B bleibt im Ist-Zustand bei 1.1 über LiveKit Inference. Die Planung ist **keine Migration** und ändert Code, `.env` und Provider nicht. Eine spätere B-Umstellung erfordert einen eigenen ADR sowie Provider-, Secrets-, Datenroute-, Datenschutz- und Testprüfungen. Siehe [ADR-0008](docs/adr/0008-gpt-live-1-2-direkt-openai-planung.md).

## Was der Agent kann (Use Cases)

- Begrüßung mit **KI-Pflichtansage** („Ich bin ein KI-Assistent und kein Mensch.")
- **Do-Not-Call-Sperrlisten-Prüfung** vor jedem Verkaufsgespräch (Code-Guardrail)
- **Qualifizierung**: gesuchte Positionen, Stellenanzahl, Ansprechpartner
- **Handoff** an einen Verkaufsagenten bei Interesse
- **Paket-Pitch** nur mit Katalog-Fakten (Stub: 299 / 799 / 1490 EUR) — keine erfundenen Preise
- **Rückruftermin buchen**, zweistufig: Proposal → ausdrückliche Zustimmung → Buchung
- **Angebot per E-Mail** versenden (nach Zustimmung, E-Mail validiert)
- **Übergabe an einen Menschen**, wenn der Anrufer das will
- **Gesprächsergebnis protokollieren** (Enum-validiert)

## Agentenübersicht und Bewertung

Die [Agentenübersicht (#17)](docs/agenten-uebersicht.md) listet alle Agentenklassen mit Projektversion und Code-Stand, Sprache, Modellen, Erstellungsdatum, belegten Testläufen und finaler Benotung. Der enthaltene Katalog mit **zehn Fragen und je 1–5 Sternen** ist für die persönliche Bewertung durch den Nutzer vorgesehen. Bei jedem Agenten-PR ist die Übersicht gemäß [AGENTS.md](AGENTS.md) zu aktualisieren.

## Modularer Aufbau

| Modul | Verantwortung |
|---|---|
| `src/telesales/core.py` | Geschäftslogik **ohne Framework**: Katalog, CRM-Stub, Sperrliste, zweistufige Buchung, Validierungen. Hier liegt alles Prüfbare. |
| `src/telesales/state.py` | `LeadState` — genau ein autoritatives State-Objekt pro Session (Userdata) |
| `src/telesales/tools.py` | Dünne `@function_tool`-Wrapper um `core.py`; Docstrings = Tool-Beschreibungen mit When-to-use |
| `src/telesales/agents.py` | `QualifierAgent` → (Handoff) → `SalesAgent`; jeder Agent nur mit seinen Tools/Instructions |
| `src/telesales/prompts.py` | Alle Texte: Voice-Instructions pro Phase + `BACKEND_INSTRUCTIONS` (GPT-Live-Split) |
| `src/telesales/prompts_bs.py` | Bosnische Texte – Spiegel von prompts.py (gleiche Konstantennamen) |
| `src/telesales/i18n.py` | Sprach-Auswahl `get_prompts(lang)` – expliziter Parameter, kein globaler Sprach-Zustand |
| `src/telesales/main.py` | Entrypoint: `AgentServer`, `DuplexModel`-Verdrahtung, Session-Start |
| `src/agent.py` | Dünner CLI-Einstieg — die LiveKit-CLI sucht standardmäßig u. a. unter `src/agent.py`; importiert aus `telesales.main` |
| `tests/test_core.py` | Reine Logik-Tests — laufen ohne LiveKit und ohne LLM |
| `tests/agent/` | Turn-Tests gegen die echten Agenten (pytest-Harness, braucht Credentials) |
| `scenarios.yaml` | Ganzgesprächs-Simulationen (Judge-bewertet) |
| `scripts/wizard.sh` | Terminal-Wizard: Use-Case-Erklärung + Setup-Durchlauf |

**Design-Regeln** (Code owns state, Modell interpretiert): Preise kommen
ausschließlich aus dem Katalog; Verkaufs-Tools refusieren bei `do_not_call`;
Buchungen nur mit code-vergebener Proposal-ID und nur in der Zukunft;
Lead-Updates ändern nur benannte Felder (Omission preserves).

## Sprachvarianten (de / bs)

Der gleiche Agent existiert in zwei Sprachen. **Best Practice (geprüft gegen
LiveKit-Docs):** explizites Dispatch über `agent_name` – und SDK-Limit: nur
EINE `rtc_session` pro Prozess (livekit-agents 1.9.7, verifiziert). Deshalb
läuft jede Sprache als **eigener Worker** mit eigener Umgebung:

```bash
lk agent dev                            # Terminal 1: Deutsch (Dispatch-Name: stellenanzeigen-telesales)
TELESALES_LANGUAGE=bs lk agent dev      # Terminal 2: Bosnisch (Dispatch-Name: stellenanzeigen-telesales-bs)
```

- **Texte:** `prompts.py` (de) / `prompts_bs.py` (bs), Auswahl über
  `i18n.get_prompts(lang)` – expliziter Parameter, keine globalen
  Sprach-Variablen (Vermischung ausgeschlossen).
- **Logik** (`core.py`) und **State** (`LeadState`) bleiben gemeinsam – sprachneutral.
- **Tools:** deutsche Wrapper + bosnische Wrapper (`build_*_bs()` in `tools.py`),
  identische Tool-Namen, sprachspezifische Beschreibungen.
- **Stimme:** `TELESALES_VOICE` (de) / `TELESALES_VOICE_BS` (bs). **Die Docs
  listen keine Sprachunterstützung pro GPT-Live-Stimme – bosnische Qualität
  per Hörtest in `lk agent console` verifizieren.**
- **Tests:** `tests/agent/test_agent_bs.py` (3 Turn-Tests) · Szenarien:
  `scenarios.bs.yaml` (2 Szenarien, eigener Lauf).

## Schnellstart

```bash
./scripts/wizard.sh        # erklärt Use Cases und führt durch das Setup
```

Manuell:

```bash
cp .env.example .env       # LIVEKIT_URL / LIVEKIT_API_KEY / LIVEKIT_API_SECRET eintragen
uv sync
lk cloud auth              # Browser-Bestätigung nötig
lk agent dev               # Terminal 1: Agent mit Hot Reload
lk agent console           # Terminal 2: mit dem Agenten sprechen
```

## Testen

```bash
uv run pytest tests/test_core.py   # Logik: deterministisch, keine Kosten
uv run pytest tests/agent          # Turn-Tests: LLM via Inference (geringe Kosten)
uv run pytest tests/agent/test_agent_bs.py   # bosnische Turn-Tests (3)
lk agent simulate audio --scenarios scenarios.yaml      # Ganzgespräche, Judge-bewertet (GPT-Live: nur Audio)
TELESALES_LANGUAGE=bs lk agent simulate audio --scenarios scenarios.bs.yaml  # bosnische Ganzgespräche
```

Die Scenario-IDs ergänzt der CLI beim ersten Simulations-Lauf in place
(`--yes` überspringt die Rückfrage) — danach committen.

## Konfiguration (.env)

| Variable | Default | Bedeutung |
|---|---|---|
| `LIVEKIT_URL` / `LIVEKIT_API_KEY` / `LIVEKIT_API_SECRET` | — | LiveKit-Cloud-Credentials (Pflicht, auch für Inference) |
| `TELESALES_MODEL` | `openai/gpt-live-1.1` | GPT-Live-Modell. `openai/gpt-live-1` ist laut Docs **deprecated** (Abschaltung 2027-06-01) |
| `TELESALES_VOICE` | `marin` | Voice des GPT-Live-Modells |
| `TELESALES_BACKEND_MODEL` | `gpt-5.6-luna` | Backend-Responses-Modell (Reasoning + Tool-Calls) |
| `TELESALES_LANGUAGE` | `de` | `de` oder `bs` – Sprachvariante pro Worker (SDK: eine rtc_session pro Prozess) |
| `TELESALES_AGENT_NAME` | automatisch | Dispatch-Name überschreiben (Default: `stellenanzeigen-telesales` bzw. `...-bs`) |
| `TELESALES_VOICE_BS` | `marin` | Stimme der bosnischen Variante (Hörtest nötig, Docs ohne Sprach-Angaben) |

## GPT-Live-Besonderheiten (aus den Docs verifiziert)

- Nutzung über `inference.DuplexModel`, **nicht** als String-Descriptor.
- **Split Instructions**: Das Voice-Modell bekommt die Agent-Instructions
  (Persona, Delegationsregeln), das Backend-Modell bekommt
  `BACKEND_INSTRUCTIONS` via `responses_options`. Das Voice-Modell sieht die
  Tools nicht — die Prompts sind entsprechend formuliert.
- Turn-Tests (`tests/agent/`) laufen mit einem Pipeline-LLM im Text-Modus und
  prüfen Tool-Aufrufe/Handoffs/Inhalte — **nicht** das GPT-Live-Audio-
  Verhalten. Das decken Audio-Simulationen ab
  (`lk agent simulate audio --scenarios scenarios.yaml`).

## Vor Produktion

- `CRM_STUB` und `PACKAGES` in `core.py` durch echte APIs ersetzen
  (Signaturen behalten → Tools und Tests bleiben unverändert).
- Outbound-Telefonie: LiveKit Phone Number oder SIP-Trunk + Dispatch-Regel
  (Docs: Telephony). Nummernkauf kostet — vorher klären.
- Deploy: `lk agent create` / `lk agent deploy` (Details und Kosten vorher prüfen).
- Nach Prompt-/Tool-Änderungen: Simulationen erneut laufen lassen.

## Verifikations-Stand

- Gegen die LiveKit-Docs verifiziert (Session-Datum): Entrypoint
  (`AgentServer` + `@server.rtc_session`), `inference.DuplexModel` mit
  `extra_kwargs.responses_options`, `@function_tool` + `RunContext`,
  Handoff durch Rückgabe einer Agent-Instanz mit
  `chat_ctx.copy(exclude_instructions=True)`, Test-Harness
  (`session.run`, `expect.next_event`, `is_message().judge()`,
  `next_event(type="function_call")`, `contains_agent_handoff`),
  Scenario-YAML-Schema, `lk agent dev/console/simulate`.
- Lokal ausführbar geprüft: Logik-Tests (`tests/test_core.py`), Syntax aller
  Dateien, `bash -n` für den Wizard.
- **Nicht hier ausführbar** (brauchen deine LiveKit-Credentials): Framework-
  Tests und Simulationen. Die Voice `marin` für deutsche Audio-Qualität ist
  nicht verifiziert — im `lk agent console`-Test anhören.
