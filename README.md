# Stellenanzeigen-Telesales Agent

Modularer **LiveKit-Voice-Agent** (Deutsch/Bosnisch, Outbound): Er ruft Firmen an und
verkauft **Stellenanzeigen-Pakete** an die Personalabteilung. Gebaut auf
**GPT-Live** (`openai/gpt-live-1.2` extern, `gpt-live-1.2` am Plugin) direkt über
**OpenAI** mit globalem Endpunkt; Backend-Modell: **`gpt-6-luna`**.

**Aktueller Migrationsstand #18:** Die direkte OpenAI-/Silero-Verdrahtung und die
deterministischen Tests sind umgesetzt. Der bisherige PR-Head `a1096c3` läuft als
Worker in LiveKit Cloud; die Blocker-Fixes auf diesem Branch sind noch nicht deployed.
Im gepushten PR-#20-Commit `07d3cc4` wird zusätzlich die automatische
KI-Pflichtansage entfernt: Qualifier DE/BS warten auf die erste Äußerung des Angerufenen
([ADR-0010](docs/adr/0010-outbound-wartet-auf-erste-aeusserung.md)); auch dieser
Review-Fix ist noch nicht deployed. Eine echte Gesprächs- und Audio-Abnahme steht
noch aus. Entscheidungen und Quellen:
[ADR-0009](docs/adr/0009-gpt-live-1-2-direkt-openai-global.md) und [Modellrecherche](docs/research/gpt-live-1-2-direct-openai-migration.md).

## Was der Agent kann (Use Cases)

- **Wartet auf die erste Äußerung** des Angerufenen („Hallo“ o. ä.) und reagiert erst danach — keine automatische Pflichtansage
- **Wahrheitsgemäße KI-Auskunft**, wenn direkt nach Mensch oder Maschine gefragt wird
- **Do-Not-Call-Sperrlisten-Prüfung** vor jedem Verkaufsgespräch (Code-Guardrail)
- **Qualifizierung**: gesuchte Positionen, Stellenanzahl, Ansprechpartner
- **Handoff** an einen Verkaufsagenten bei Interesse
- **Paket-Pitch** nur mit Katalog-Fakten (Stub: 299 / 799 / 1490 EUR) — keine erfundenen Preise
- **Rückruftermin buchen**, zweistufig: Proposal → ausdrückliche Zustimmung → Buchung
- **Rückruftermin stornieren** nur mit aktiver Proposal-ID und ausdrücklicher Bestätigung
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
| `src/telesales/prompts.py` | Deutsche Voice-Instructions mit Conversation-/Delegation-Policies + `BACKEND_INSTRUCTIONS` |
| `src/telesales/prompts_bs.py` | Bosnische Texte – Spiegel von prompts.py (gleiche Konstantennamen) |
| `src/telesales/i18n.py` | Sprach-Auswahl `get_prompts(lang)` – expliziter Parameter, kein globaler Sprach-Zustand |
| `src/telesales/models.py` | Direkte OpenAI-Factory: DE/BS-Umgebungsauflösung, ID-Normalisierung, Base URL und Responses-Optionen |
| `src/telesales/main.py` | Entrypoint: `AgentServer`, Session-Start und lokaler Silero-VAD-Prewarm |
| `src/agent.py` | Dünner CLI-Einstieg — die LiveKit-CLI sucht standardmäßig u. a. unter `src/agent.py`; importiert aus `telesales.main` |
| `tests/test_models.py` | Deterministische Modell-, Umgebungs-, VAD- und Dispatch-Tests mit Dummy-Key |
| `tests/test_core.py` | Reine Logik-Tests — laufen ohne LiveKit und ohne LLM |
| `tests/agent/` | Turn-Tests gegen die echten Agenten (pytest-Harness, braucht Credentials) |
| `scenarios.yaml` / `scenarios.bs.yaml` | Vorbereitete Ganzgesprächs-Simulationen (Judge-bewertet, noch nicht ausgeführt) |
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
- **Modelle:** DE über `TELESALES_MODEL` / `TELESALES_BACKEND_MODEL`; BS über
  `TELESALES_MODEL_BS` / `TELESALES_BACKEND_MODEL_BS` mit Fallback auf die
  gemeinsamen Variablen.
- **Logik** (`core.py`) und **State** (`LeadState`) bleiben gemeinsam – sprachneutral.
- **Tools:** deutsche Wrapper + bosnische Wrapper (`build_*_bs()` in `tools.py`),
  identische Tool-Namen, sprachspezifische Beschreibungen.
- **Stimme:** `TELESALES_VOICE` (de) / `TELESALES_VOICE_BS` (bs), vorerst `marin`.
  Die offizielle OpenAI-Tabelle führt deutsche Stimmen (`nuri`, `juni`, `flitz`),
  aber kein Bosnisch. DE/BS-Sprachqualität bleibt per Hörtest zu verifizieren.
- **Tests:** `tests/agent/test_agent_bs.py` (3 Turn-Tests, nicht Teil des
  deterministischen Laufs) · `scenarios.bs.yaml` (7 vorbereitete Szenarien).

## Schnellstart

```bash
./scripts/wizard.sh        # erklärt Use Cases und führt durch das Setup
```

Manuell:

```bash
cp .env.example .env       # LiveKit-Transport und OPENAI_API_KEY eintragen
uv sync                    # Python 3.13 gemäß .python-version + OpenAI-/Silero-Plugins
lk cloud auth              # Browser-Bestätigung nötig
lk agent dev               # Terminal 1: Agent mit Hot Reload
lk agent console           # Terminal 2: mit dem Agenten sprechen
```

Python ist über [`.python-version`](.python-version) auf **3.13** gepinnt. Das verhindert, dass `uv` lokal oder auf einem externen Mac-Runner eine Version ohne passende `onnxruntime`-Wheels wählt.

## Testen

```bash
uv run ruff check src tests
uv run pytest tests/test_core.py tests/test_prompts.py tests/test_models.py tests/agent/test_transfer_guard.py -q
uv run pytest tests/agent          # Turn-Tests: LLM via Inference, Kosten
uv run pytest tests/agent/test_agent_bs.py   # bosnische Turn-Tests (3), Kosten
lk agent simulate audio --scenarios scenarios.yaml      # kostenpflichtig, nur nach Freigabe
TELESALES_LANGUAGE=bs lk agent simulate audio --scenarios scenarios.bs.yaml  # ebenfalls kostenpflichtig
```

Die deterministischen Tests verwenden Dummy-Keys und gemockte VAD und rufen
keine Modelle auf. Die Scenario-IDs ergänzt die CLI beim ersten Simulations-Lauf
in place (`--yes` überspringt die Rückfrage); neue Szenarien haben diese IDs
noch nicht. Danach werden die IDs committed.

## Konfiguration (.env)

| Variable | Default | Bedeutung |
|---|---|---|
| `LIVEKIT_URL` / `LIVEKIT_API_KEY` / `LIVEKIT_API_SECRET` | — | LiveKit-Credentials für Transport/Worker, nicht mehr für GPT-Live-Inference |
| `OPENAI_API_KEY` | — | Eigener OpenAI-Key für Voice + Backend; bezahlte Nutzungsstufe erforderlich, niemals committen |
| `OPENAI_BASE_URL` | `https://api.openai.com/v1` | Globaler Endpunkt; leerer Wert wird auf diesen Default normalisiert, keine US-/EU-Zusage |
| `TELESALES_MODEL` | `openai/gpt-live-1.2` | DE-Voice-Modell; am Plugin wird das Präfix `openai/` entfernt |
| `TELESALES_BACKEND_MODEL` | `gpt-6-luna` | DE-Backend-Responses-Modell für Reasoning + Tool-Calls |
| `TELESALES_VOICE` | `marin` | Stimme der deutschen Variante |
| `TELESALES_MODEL_BS` | `openai/gpt-live-1.2` | BS-Voice-Modell; Fallback auf `TELESALES_MODEL` |
| `TELESALES_BACKEND_MODEL_BS` | `gpt-6-luna` | BS-Backend-Modell; Fallback auf `TELESALES_BACKEND_MODEL` |
| `TELESALES_VOICE_BS` | `marin` | Stimme der bosnischen Variante; bosnische Qualität nicht offiziell belegt |
| `TELESALES_LANGUAGE` | `de` | `de` oder `bs` – Sprachvariante pro Worker (SDK: eine rtc_session pro Prozess) |
| `TELESALES_AGENT_NAME` | automatisch | Dispatch-Name überschreiben (Default: `stellenanzeigen-telesales` bzw. `...-bs`) |

## GPT-Live-Besonderheiten (aus den Docs verifiziert)

- Direkte Nutzung über `openai.realtime.GPTLiveModel`, nicht über
  `inference.DuplexModel` oder einen String-Descriptor.
- Externe IDs dürfen `openai/` tragen; die direkte OpenAI-API erhält nur den
  nackten Slug. Das Backend-Modell wird nicht normalisiert und bleibt `gpt-6-luna`.
- **Split Instructions**: Das Voice-Modell bekommt die Agent-Instructions
  (Persona, Conversation- und Delegationsregeln), das Backend-Modell bekommt
  `BACKEND_INSTRUCTIONS` via `responses_options`.
- **Tool-Calling:** Das Backend wählt die `@function_tool`-Methoden; das
  Framework führt sie im Agent-Prozess aus. Konfiguriert sind
  `parallel_tool_calls=False` und `reasoning.effort="medium"`.
- **VAD:** Die AgentSession verwirft bei GPT-Live ihre Default-VAD. Deshalb
  wird lokale Silero-VAD per Prewarm erzeugt und explizit übergeben.
- **Route:** Der globale Endpunkt garantiert keine US- oder EU-Verarbeitung.
  Backend-Modelle und Tools haben eigene Datenkontrollen.
- Turn-Tests (`tests/agent/`) laufen mit einem Pipeline-LLM im Text-Modus und
  prüfen Tool-Aufrufe/Handoffs/Inhalte — **nicht** das GPT-Live-Audio-
  Verhalten. Das decken erst spätere, gesondert freigegebene Audio-Simulationen ab.

## Vor Produktion

- `OPENAI_API_KEY`, bezahlte Nutzungsstufe, Konto-/Projektberechtigung und
  gewünschte Datenroute mit dem tatsächlichen OpenAI-Konto prüfen.
- DE/BS-Audio-Tests nach Kostenankündigung und ausdrücklicher Freigabe:
  Wartepause und erste Äußerung, direkte KI-Auskunft, Handoff/Reconnect, Kontext,
  Barge-in, Tool-Reihenfolge und Storno.
- `CRM_STUB` und `PACKAGES` in `core.py` durch echte APIs ersetzen
  (Signaturen behalten → Tools und Tests bleiben unverändert).
- Rechtliche/vertragliche Vorgaben zur KI-Kennzeichnung mit dem Auftraggeber klären;
  [ADR-0010](docs/adr/0010-outbound-wartet-auf-erste-aeusserung.md) ist keine Rechtsprüfung.
- Outbound-Telefonie: LiveKit Phone Number oder SIP-Trunk + Dispatch-Regel
  (Docs: Telephony). Nummernkauf kostet — vorher klären.
- Deploy: `lk agent create` / `lk agent deploy` (Details und Kosten vorher prüfen).

## Verifikations-Stand

- Gegen LiveKit- und OpenAI-Docs verifiziert am **2026-12-30**: direkte
  `GPTLiveModel`-Nutzung, `responses_options`, Modell-ID-Formen, Function
  Tools, Handoff-/Startup-History-Grenzen, Silero-VAD, Scenario-YAML-Schema
  und installierte CLI-Hilfe.
- Installierte Versionen geprüft: `livekit-agents 1.9.7`,
  `livekit-plugins-openai 1.9.7`, `livekit-plugins-silero 1.9.7`.
- Lokal ausgeführt in #18 am **30.12.2026, Start 05:09:03 UTC**: Ruff
  `All checks passed!`; **79 passed in 0.39s** mit `tests/test_core.py`,
  `tests/test_prompts.py`, `tests/test_models.py` und
  `tests/agent/test_transfer_guard.py`. Python-Pin und Laufzeit: **3.13.13**.
  Beide Scenario-YAML-Dateien (**10 DE / 7 BS**) erfolgreich geparst. Die vier
  neuen Prompt-Regressionstests waren vor den jeweiligen Fixes nachweisbar rot
  (zuerst **2 failed**, in zwei Follow-ups je **1 failed**), danach grün.
  Dummy-Key und gemockte VAD, kein Netzwerk- oder Modell-Call.
- Lokal ausgeführt für den PR-#20-Review-Fix am **30.12.2026, Start 13:12:18 UTC**:
  Ruff `All checks passed!`; **82 passed in 0.31s** mit demselben deterministischen
  Umfang. Python: **3.13.13**. Beide Scenario-YAML-Dateien (**10 DE / 7 BS**) und
  der Workflow wurden geparst. Die neuen `wait_for_first_utterance`- und
  `ai_identity_on_request`-Szenarien wurden **nicht ausgeführt**; ebenso wenig
  LLM-Turn-Tests, Audio-Simulationen oder echte OpenAI-Calls.
- CI für Commit `07d3cc4`: neuester Logik-Teststart am **30.12.2026, 13:20:30 UTC**
  in [Run 52758476296](https://github.com/dsactivi-2/StepSalesMistral/actions/runs/52758476296)
  → **82 passed in 1.97s**, Ruff `All checks passed!`. Der parallele Run
  [52758467052](https://github.com/dsactivi-2/StepSalesMistral/actions/runs/52758467052)
  ebenfalls **82 passed in 2.08s**. Der externe Mac-Status meldet **11 Prüfungen
  bestanden** mit der bekannten Notiz `uv.lock: pillow 13.0.0`.
- Lokaler Graphify-Follow-up am **30.12.2026, Start 13:35:01 UTC**:
  **84 passed in 0.36s**, Ruff `All checks passed!`. Die Sales-Übergabe in DE/BS
  enthält keine Annahme mehr, dass zuvor eine KI-Ansage erfolgt ist. Turn-Tests,
  Audio-Simulationen und echte OpenAI-Calls wurden nicht ausgeführt.
- Für den bisherigen PR-Head `a1096c3` belegt: LiveKit-Worker `Running`,
  Handshake und Workerstart. Das ist kein Nachweis eines vollständigen
  Gesprächs; die Blocker-Fixes auf diesem Branch sind nicht deployed.
- **Nicht ausgeführt:** echte OpenAI-Gespräche, LLM-Turn-Tests,
  Audio-Simulationen und Telefonie. Die Audioqualität von `marin` in DE und BS
  sowie echte Antworten von `gpt-live-1.2`/`gpt-6-luna` sind nicht verifiziert.
