# LiveKit-Best-Practice-Architektur für StepSales

**Stand:** 2026-12-29

**Aktualisiert:** 2026-12-30 – alle Ist-/Plan-Aussagen zur Modellmigration sind historischer Stand; siehe Nachtrag am Ende.

**Repository B:** `StepSalesMistral`, Branch `feat/9-10-transfer-guard-und-storno`, HEAD `b585fc82be7c868fb2464b40af5d6308cc8b7de7`

**Auftrag:** Best-Practice-Zielarchitektur auf Basis aktueller LiveKit-Docs, installiertem SDK, OpenAI-Agents-SDK als Pattern-Vergleich, unabhängiger Kritik und Parent-Gegenprüfung.

**Namensannahme:** „OpenMyDogs“ wurde als **OpenAI Agents SDK** interpretiert. Diese Annahme wurde ausdrücklich gemacht; das JS-SDK und eine exakte OpenAI-SDK-Version wurden nicht im Detail verifiziert.

## 1. Management Summary

**Empfohlene Option:** B nicht groß mit A mergen und nicht in 25 Module zerlegen. Die schlanke LiveKit-/GPT-Live-Basis, den frameworkfreien Fachkern, den autoritativen `LeadState` und den begründeten Qualifier→Sales-Handoff vorerst behalten. Echte externe Effekte erst als **vertikale Seams mit Live- und Fake-Adapter, Receipts, Idempotenz und nachweisbarer Review/Approval-Semantik** einführen.

Die Empfehlung differenziert zwei Ausgangslagen:

- **B als schlanker Prototyp:** Struktur weitgehend behalten. Die größten Lücken sind echte externe Effekte, Effektverträge, Outcome-/Close-Persistenz, externe Idempotenz und Betriebsnachweise.
- **A als produktionsnähere Funktionsbasis laut vorhandenem Agentenbeleg:** zentrale Orchestrierung in tiefere Code-Module zerlegen und vorhandene Produktions-/Test-Adapter behalten, nicht automatisch in weitere LLM-Agenten zerlegen.

Das Zielbild ist ein **Muster pro Repository**, kein dritter Runtime-Stack und kein Git-Merge. Die übrigen A-Architekturaussagen beruhen auf einem älteren Agentenbericht/Snapshot `4013d8d`; der A-Modell-/Providerstand wurde zusätzlich direkt im lokalen Code und in ADR-0039 gelesen.

**Modellplanung – ausdrücklich Ist und Plan getrennt:**

| Variante | Ist-Zustand | Planungs-Zustand |
|---|---|---|
| **A – StepSales_v2** | `openai/gpt-live-1.2` direkt über OpenAI, globaler Endpunkt/USA gemäß ADR-0039 und lokalem Code | `openai/gpt-live-1.2` direkt über OpenAI beibehalten |
| **B – StepSalesMistral** | `openai/gpt-live-1.1` über LiveKit Inference | `openai/gpt-live-1.2` direkt über OpenAI **als Plan festgehalten, nicht migriert** |

Diese Planung ändert keinen Code, keine `.env`, keinen Provider und kein Deployment. Eine spätere B-Migration erfordert einen eigenen ADR sowie Provider-, Secrets-, Datenroute-, Datenschutz- und Testprüfungen.

**Gesamturteil:** Optimieren ja, selektiv und verhaltenserhaltend. Repository-Großmerge nein. 25 Module übernehmen nein. Bestehende kleine Struktur behalten und echte Effekte, Receipts und Close-Nachweise ergänzen ja.

## 2. Beweislage und tatsächlich ausgeführte Checks

| Evidenz | Status und Grenze |
|---|---|
| B-Code, ADRs und Tests | Direkt bei `b585fc8` gelesen. `src` und Tests sind seit `7db6ae4` unverändert; zwischen diesen Commits änderten sich nur `AGENTS.md` und ein Research-Bericht. |
| LiveKit-Docs | Parent hat die entscheidungsrelevanten Seiten am 2026-12-29 über LiveKit Docs MCP gelesen. Quellen und nicht abgedeckte Bereiche stehen in Abschnitt 3 und 14. |
| Installiertes SDK | `livekit-agents 1.9.7` aus `uv.lock`, `lk 3.0.2`. CI nutzt `uv sync --frozen`. `pyproject.toml` erlaubt mit `~=1.8` auch andere 1.x-Stände; SDK-Aussagen gelten daher ausdrücklich für den Lockfile-Stand 1.9.7. |
| Unabhängige Review | Repo und SDK read-only geprüft; ohne Docs-/A-Zugriff und ohne eigene Testausführung. Docs-Zweifel wurden vom Parent gegen die Originalseiten gegengeprüft. |
| OpenAI Agents SDK | Recherche-Agent gegen offizielle Python-Docs. Pattern-Vergleich, kein Runtime-Wechsel; nicht jede Seite vom Parent erneut gelesen. |
| Repo A – übrige Architektur | weiterhin Agentenbeleg/zweite Hand zum alten Snapshot `4013d8d`; keine aktuelle Remote-, Cloud- oder Live-Verifikation. |
| Repo A – Modell/Provider | Direkt lokal bei HEAD `f38bf7e` in `config.py:36-46`, `models.py:20-38` und ADR-0039 gelesen: `openai/gpt-live-1.2` direkt über OpenAI, globaler Endpunkt/USA. Branch war 21 Commits hinter dem Remote; kein Live-Call. |
| Modellplanung A/B | Owner-Bestätigung am 2026-12-29: Für A und B ist `openai/gpt-live-1.2` direkt über OpenAI das Planungs-Ziel. B bleibt im Ist-Zustand bei 1.1 über LiveKit Inference; keine Code-, `.env`- oder Migrationsaktion. |

Parent-Baseline gegen B:

```bash
uv run ruff check src tests && \
  uv run pytest tests/test_core.py tests/test_prompts.py tests/agent/test_transfer_guard.py -q
```

Ergebnis: `All checks passed!` und `44 passed in 0.02s`. Das sind deterministische Logik-/Guard-Tests, **keine** LLM-Turn-Tests, Audio-Simulationen oder produktiven externen Effekte.

## 3. Research-Coverage

Der LiveKit-Docs-Index umfasste beim Abruf **257 Agents-, 30 Testing-, 43 Telephony- und 31 Deploy-Seiten**. Nicht buchstäblich jede Referenzseite wurde gelesen. Abgedeckt wurden alle für diese Architekturentscheidung relevanten Themencluster; die Quellenregister in Abschnitt 14 nennen die tatsächlich verwendeten Seiten. Nicht abgedeckte Bereiche sind in Abschnitt 14.4 ausdrücklich aufgeführt.

| Themencluster | Gelesene Primärquellen | Bestätigter Befund und Architekturfolge |
|---|---|---|
| Agents, Workflows, Handoffs, Context | [L1], [L2], [L3] | Start mit einem Agenten und wenigen Tools; Split nur bei Instruction Bloat, konfliktierenden Tool-Rechten, mehrstufiger Datenerhebung oder Backtracking. Bestehender Phasen-Handoff ist durch konkrete Repo-Signale gedeckt. Kontextübergabe ist explizit zu designen. |
| Tasks und TaskGroups | [L4] | Tasks für fokussierte Sub-Conversations mit typisiertem Result. `TaskGroup` ist experimentell und in 1.9.7 nur über den Beta-Namespace importierbar; nicht Fundament der Zielarchitektur. |
| Sessions und Job-Lifecycle | [L5], [L21], [L22] | `AgentSession` orchestriert Pipeline, Modell, Events und Userdata. Job-Prozesse sind isoliert; Session-Close, Job-Shutdown und Cleanup sind verschiedene Ereignisse. |
| Tool-Design, Toolsets, Async | [L6], [L7], [L8], [L9] | Etwa 5–10 Tools pro Agent anstreben; Actions statt Endpoints; Timeouts, actionable Errors, Gates für kritische Aktionen und Interruption-Schutz für Writes. Repo-Regel bleibt Vorrang: Tools liefern Fakten, keine Sätze. |
| Decisions und Guardrails | [L10] | Decision Models für vorab fixierte Wahrscheinlichkeits-/Options-/Score-Fragen; Code owns Schwellen und Aktionen. Eigene Transkripte zur Kalibrierung, Fail-Verhalten und Realtime-Grenzen prüfen. |
| Turn Detection und Interruptions | [L11], [L12] | Multimodaler Detektor listet Deutsch, nicht Bosnisch. Adaptive Interruption unterscheidet Barge-in und Backchanneling. Keine ungeprüfte DE/BS- oder Pipeline-Umstellung. |
| Pipeline-Typen und Inference | [L13], [L14] | Doku nennt für viele Produktions-Agenten eine kaskadierte Pipeline als Default; Realtime bietet Full-Duplex/Latenz mit Abstrichen bei Tools/Auditierbarkeit. ADR-0001 hat Full-Duplex bereits als Produktentscheidung festgelegt. Inference-Details und Region sind cloudseitig zu prüfen. |
| GPT-Live und Gemini | [L15], [L16] | GPT-Live-Instructions nach Start immutable; Handoff mit anderen Instructions/Context startet neue Session und replayed Startup-History mit Limits. Gemini-Doku warnt modellabhängig vor Verlust früherer Conversation. Für jedes Modell explizit testen. |
| Outbound, AMD und Dispatch | [L17], [L18], [L19], [L20] | SIP-Participant/Trunk, AMD und Dispatch-Regeln sind eigene Telefonie-Themen. Explicit Dispatch wird empfohlen. B enthält diese produktiven Module derzeit nicht; keine Funktionen aus A voraussetzen. |
| Cold-/Warm-Transfer | [L23], [L24] | Cold Transfer über SIP REFER beendet die LiveKit-Session. Warm Transfer mit Kontext benötigt zwei private Sessions/Räume. Telefontransfer ist kein Agent-Handoff. |
| Secrets, Logs und Deployment | [L25], [L26] | Secrets außerhalb der Versionskontrolle; Build-/Runtime-/Session-Logs und Log-Forwarding getrennt betrachten. |
| Unit-Tests und Simulationen | [L27], [L28], [L29], [L30] | Deterministische Turn-Assertions, ganze LLM-simulierte Gespräche mit Judge/Transkript, konkrete Szenario-Erwartungen und CI mit Secrets. Kostenpflichtige Läufe nur nach Freigabe. |
| Evals und Observability | [L31], [L32], [L33], [L34] | Production Evals benötigen Transkripte/Insights. OTLP-Export ist möglich; Span-Formate änderten sich in 1.7/1.8. PII-Redaction erfasst nicht automatisch eigene History, Egress oder externe Exporte. |
| OpenAI Agents SDK als Vergleich | [O1]–[O9] | Übertragbar sind Patterns für Handoff-Input-Filter, Manager-mit-Tools vs. Handoff, Guardrails, History-vs.-App-State, Tracing und Scripted/Fake-Tests. Runner-/Responses-/Hosted-Tool-Mechanik und Provider-Defaults sind nicht neutral auf LiveKit übertragbar. |

## 4. Zielarchitektur: wenige tiefe Module, keine vorweggenommenen Seams

### 4.1 Modulstruktur

```text
src/telesales/
  main.py                 # Composition Root: Worker, Dispatch, Session, Sprache, Lifecycle
  agents.py               # Qualifier/Sales DE+BS, Handoff- und Kontextvertrag
  tools.py                # dünne DE/BS-function_tool-Wrapper, Fakten zurück
  core.py                 # tiefer frameworkfreier Fachkern: Regeln/Transitionen
  state.py                # autoritativer Session-State + Provenienz/Receipts
  prompts.py              # DE-Texte
  prompts_bs.py           # BS-Texte
  i18n.py                 # Text-Mapping; eine von mehreren Sprach-Selektionsstellen
```

`core.py` mit derzeit 363 Zeilen wird nicht allein wegen Zeilenzahl zerlegt. Erst eigenständige Interfaces und wiederkehrende Komplexität rechtfertigen fachlich tiefere Module. Die Begriffe **Module, Interface, Implementation, Adapter, Seam, Depth, Leverage und Locality** folgen der geladenen `codebase-design`-Vorgabe.

### 4.2 Seam-Disziplin

**Keine horizontale `integrations/interfaces.py + live.py + fake.py`-Schicht vorab anlegen.** B hat heute keinen Live-Adapter; nach der Regel „one adapter means a hypothetical seam, two adapters means a real one“ wären diese Seams derzeit hypothetisch.

Erst wenn ein konkreter externer Provider und ein Live-Adapter beauftragt sind, entsteht **pro Seam ein vertikales Modul**:

```text
Fachliches Interface + Live-Implementation + zugehöriger Fake + Contract-Tests
```

Tests verwenden dasselbe Interface wie produktive Aufrufer und prüfen observable outcomes, nicht interne Implementierungsdetails. Statischer `PACKAGES`-Katalog bleibt Code/Konfiguration, solange keine echte zweite Katalogquelle variiert. Die vorhandene Uhr-Injection über `now` braucht keinen neuen Seam.

## 5. Runtime-, Handoff- und Modellentscheidungen

### 5.1 Warum der bestehende Phasen-Handoff vorerst bleibt

- `agents.py:32-144` trennt Qualifier und Sales einschließlich DE/BS.
- Qualifier hat 6 Tools inklusive Handoff, Sales 9; beide liegen im Doku-Ziel von etwa 5–10 Tools [L6].
- Unterschiedliche Instructions und Tool-Rechte, eine natürliche zusammenfassbare Gesprächsgrenze und `guard_sales_transfer()` sind konkrete Split-Signale [L1].
- `agents.py:100,144` nutzt `chat_ctx.copy(exclude_instructions=True)`; `SalesAgent.on_enter` ergänzt die State-Zusammenfassung. Das ist ein guter Vertrag, aber noch kein Messbeweis für vollständigen Faktentransfer.
- Seit [ADR-0010](../adr/0010-outbound-wartet-auf-erste-aeusserung.md) erzeugen Qualifier DE/BS in `on_enter` keinen Reply und warten auf die erste Nutzeräußerung. Der Sales-Reply erfolgt weiterhin erst nach einem nutzerseitig ausgelösten Handoff.

Ein Single-Agent mit dynamischen Tools bleibt eine Alternative, ist aber ohne DE/BS-Messung keine nachweisbare Verbesserung.

### 5.2 GPT-Live: Signatur ist nicht Capability

SDK 1.9.7 und aktuelle Doku [L15] zeigen übereinstimmend:

- Voice-Instructions sind nach Session-Start immutable. Geänderte Instructions werfen `RealtimeError`; der Source verweist auf `append_instructions` für stehende Regeln.
- Der Append-Kanal ist modell-spezifisch und nach Doku auf 500 Tokens begrenzt. Generisches `Agent.update_instructions` darf nicht allein aufgrund seiner Signatur als verfügbar angenommen werden.
- Unter `delegation="responses"` sind Tool-Updates gesondert möglich; ein Handoff, der nur Tools ändert, kann die Connection behalten.
- Ein Handoff mit anderen Instructions oder Chat Context startet eine neue GPT-Live-Session. Die Conversation wird als Startup-History erneut gesendet; Doku und Source nennen **128 Messages / 8192 rendered Tokens**, älteste Einträge werden zuerst verworfen.

**Folge:** Genau dieser Handoff-Pfad wird in B verwendet. DE/BS-Messung von Latenz, abgeschnittenen Fakten und Wiederholungsfragen kommt vor oder parallel zum ersten Adapter-Slice.

### 5.3 Modell- und Providerstand sowie Zielplanung A/B

| Variante / Ebene | Ist-Zustand | Planungs-Zustand |
|---|---|---|
| **A – StepSales_v2** | `openai/gpt-live-1.2` direkt über `openai_plugin.realtime.GPTLiveModel` mit eigenem OpenAI-Key. ADR-0039 und lokaler Code belegen den globalen Endpunkt und Gesprächsaudio in den USA; OpenAI führt die Modell-ID [O10]. | `openai/gpt-live-1.2` direkt über OpenAI beibehalten. |
| **B – StepSalesMistral** | `openai/gpt-live-1.1` über `inference.DuplexModel` (`main.py:50-65`); auch die lokale `TELESALES_MODEL`-Variable steht auf 1.1. | `openai/gpt-live-1.2` direkt über OpenAI **als Plan festgehalten, nicht migriert**. |
| **LiveKit-Doku / SDK** | Die gelesene LiveKit-Doku [L15] listet `openai/gpt-live-1` und `openai/gpt-live-1.1`, nicht 1.2. SDK 1.9.7 typisiert in `OpenAIDuplexModels` nur `openai/gpt-live-1`. | Der Docs-/SDK-Skew betrifft den **B-Ist-Zustand**. Er wird nicht durch eine unbelegte Verfügbarkeitszusage für 1.2 über LiveKit Inference „gelöst“. |

**Beweisschärfe und offene Migrationspunkte:**

- A wurde direkt am lokalen HEAD `f38bf7e` in `config.py:36-46`, `models.py:20-38` und ADR-0039 gelesen. Der Branch war 21 Commits hinter dem Remote; es gab keinen Live-Call und keine Remote-Aktualisierung.
- Für B ist 1.2 direkt über OpenAI ausdrücklich **nur Zielplanung**. Code, `.env`, Provider und Deployments bleiben unverändert. Eine spätere Migration braucht einen eigenen ADR sowie SDK-/Plugin-Kompatibilitäts-, Key-/Secrets-, Fallback- und Testprüfungen.
- ADR-0039 dokumentierte am 2026-12-21 für A den globalen Endpunkt/USA und die damalige fehlende EU-Datenresidenz von 1.2. Die **aktuelle** EU-/Datenresidenz-Eignung ist vor einer späteren B-Migration erneut gegen die dann gültige OpenAI-Tabelle zu prüfen und wird hier nicht vermutet.
- Die Planung ersetzt ADR-0001 nicht: Dessen B-Ist-Entscheidung für LiveKit Inference bleibt bestehen, bis ein späterer eigenständiger Entscheidungsprozess etwas anderes akzeptiert.

### 5.4 Kein automatischer Kontexterhalt bei Realtime

Die Gemini-Doku [L16] warnt für den beschriebenen Modellstand vor einer neuen Session ohne frühere Conversation. Gleichzeitig deklarieren beide installierten Duplex-Modelle `mutable_chat_context=False` und `mutable_instructions=False`. Daher gilt symmetrisch: **kein Modell erhalten Kontext automatisch; Replay/Summary und Limits sind gegen die konkrete Modell-/Plugin-Version zu testen.**

### 5.5 Tasks, Decision Models und Beta

- Tasks nur für diskrete Sub-Conversations mit typisiertem Result [L4].
- `TaskGroup`, Decision-Guardrails und WarmTransferTask sind Beta und nicht Fundament dieses Entwurfs.
- Kein Intent-Rating per Regex/Keyword-Liste. Decision Models nur für vorab fixierte Ja/Nein-/Options-/Score-Fragen, wenn Code auf Gesprochenes reagieren muss [L10].
- Schwellen aus eigenen DE/BS-Transkripten ableiten; Fail-Verhalten, Latenz und Realtime-Einschränkungen prüfen.

## 6. State, Mutationen und externe Effekte

### 6.1 Direkt bestätigte Bestandslücken

| Befund | Code-/Testbeleg | Architekturfolge |
|---|---|---|
| Stubs melden teils Erfolg ohne externen Effekt | `core.py:230-251` `send_offer` setzt `status="sent"`; Callback ändert lokalen State; `request_human` (`core.py:347-351`) setzt nur Flags; `log_call_outcome` (`core.py:354-363`) nur lokal. | Stubs und Tests ausdrücklich als lokal/simuliert kennzeichnen; keine Produktivaussage ableiten. |
| Tool-Vertrag verspricht mehr als Implementation | `tools.py:118-127` „verbindlich“, `:145-155` „Versendet“, `:159-168` „Übergibt“. | Name, Doku, Status und Receipt angleichen. Umbenennung ist Verhaltensänderung und braucht Turn-/Szenariotests. |
| Proposal + Book ist kein vollständiger Approval-Nachweis | `core.py:289-312` prüft Proposal-ID/Status/Zeit, nicht Review-Delivery oder spätere Approval zur Version. | Review, Approval und Commit als getrennte Runtime-Fakten modellieren. |
| Session-lokale IDs sind keine externe Idempotenz | `state.py:65-68`; zwei frische `LeadState`-Objekte ergaben beide `cb-1`. | Call-ID plus Operation oder global eindeutige anwendungsvergebene Operation-ID für externe Receipts/Retries. |
| Outcome-Duplikate überschreiben | `core.py:354-363`; ausgeführter Probe: `qualified` gefolgt von `declined` endet in `declined`. | Code-eigene Transitions-/Duplicate-Semantik plus idempotenter Adapter; „genau einmal“ nicht nur im Prompt. |
| DNC-unknown ist fachlich offen | `core.py:144-178`; Probe ergab `known=false`, `do_not_call=false`, `guard_sales_transfer=None`. | Produkt/Recht soll `unknown`/`allowed`/`blocked` und Transferfolge festlegen; keine stille Verhaltensänderung. |
| Kein code-eigener Close-/Outcome-Fallback | `main.py`/`agents.py` enthalten keinen finalen Outcome-Pfad; `log_call_outcome` wird modellseitig aufgerufen. | Commit vor Shutdown soweit möglich plus idempotenter, verifizierter Session-/Job-End-Fallback. |
| DE/BS-Duplikation | `tools.py` 389 Zeilen; Selektion in `main.py`, `i18n.py`, `agents.py`, `tools.py`. | Als bewusste Schuld dokumentieren; Registry-Refactoring nur separat mit Isolationstests. |

Ausgeführter read-only Probe:

```text
DNC unknown: {'company_name': 'Unbekannte Firma', 'do_not_call': False, 'known': False}
Transfer guard after unknown: None
Outcome after second call: {'ok': True, 'call_outcome': 'declined'} declined
Proposal IDs in two independent sessions: cb-1 cb-1
```

### 6.2 Review, Approval und Commit

Die folgende Semantik folgt der Projekt-/Skill-Vorgabe `building-livekit-agents/references/state-and-effects.md`; sie ist **kein nachgewiesenes natives LiveKit-Approval-Feature**. In den geprüften Docs wurde kein solches natives Feature gefunden.

1. **Review delivered:** Der aktuelle Werte-Snapshot wurde tatsächlich gesprochen; Interruption/Error wird über das SDK-Output-Handle geprüft.
2. **Later user approval:** Eine spätere echte Nutzer-Nachricht genehmigt genau diese Version; ein Modell-Boolean allein ist kein unabhängiger Beweis.
3. **Nothing changed:** Korrekturen oder Bedingungen lösen neue Review/Approval aus; unveränderte Wiederholung ist ein No-op.
4. **Commit first:** Erst validieren, dann externen Effekt mit stabiler Operation-ID und definiertem Retry ausführen; Erfolg erst nach committed write/Receipt publishen.

Weitere Regeln: omission preserves; missing/empty/unknown/cleared getrennt; stabile Anwendungs-IDs für Collections; validate before applying; scoped negative löscht keine Collection; Batch valide zuerst komplett prüfen.

### 6.3 Interruptions und Close

- `RunContext.disallow_interruptions()` ist in 1.9.7 vorhanden, wirft laut Source aber bei bereits interruptem SpeechHandle `RuntimeError`. Fehlerfall testen; Idempotenz und Serialisierung bleiben primär.
- `Agent.on_exit` ist nicht automatisch Call-Ende: `voice/agent_activity.py:1472-1486` führt es beim `drain(new_activity=...)` auch bei Handoffs aus.
- `on_session_end` besitzt in 1.9.7 eigene Timeout-/Fehlersemantik. Vor Verwendung im realen Text-/Audio-Input-Modus testen.
- Required Output, Outcome-Commit, Shutdown-Request, Close-Event und Job-Cleanup bleiben getrennte Nachweise.

## 7. Integrationskandidaten und Priorität

| Kandidat | Heutiger B-Status | Entscheidung |
|---|---|---|
| CRM/DNC | `CRM_STUB`, kein Provider benannt | Risikoarmer erster Live+Fake-Slice, sobald ein Provider beauftragt ist; unknown/allowed/blocked vorher klären. |
| Offer | Stub meldet `sent` ohne Versand | Hohe Korrekturpriorität; Vertrag und Receipt vor produktiver Nutzung. |
| Outcome | Nur lokal, Duplikate überschreiben | Hohe Korrekturpriorität; Transition-/Idempotenzvertrag und Close-Fallback. |
| Callback | Nur lokaler State, session-lokale IDs | Erst nach Approval-/Versions- und externem Idempotenzkonzept. |
| Human Transfer | Nur `human_requested` | Produktentscheidung; Cold/Warm-Semantik [L23], [L24] und SIP-Voraussetzungen klären. |
| SIP/AMD/Inbound | Nicht vorhanden | Eigenes späteres Modul nur mit realer Variation und Produktfreigabe [L17]–[L20]. |
| Observability | Nicht vorhanden | Erst nach Datenschutz-/PII-Entscheidung [L32]–[L34]. |

## 8. Modell, Telefonie, Deployment und Datenschutz

- **Modell-Ist und -Plan trennen:** A ist bereits auf `openai/gpt-live-1.2` direkt über OpenAI; B ist im Ist-Zustand bei `openai/gpt-live-1.1` über LiveKit Inference. Für **beide** ist 1.2 direkt über OpenAI das Planungs-Ziel; bei B ist das ausdrücklich noch nicht umgesetzt und revidiert ADR-0001 nicht.
- **Pipeline nicht still wechseln:** ADR-0001 hat die kaskadierte Pipeline bereits bewusst zugunsten gewünschtem Full-Duplex verworfen. Die allgemeine Pipeline-Empfehlung [L13] ist kein Grund für einen stillen Wechsel. Eine spätere B-Provider-Migration ist ein eigener Entscheidungsprozess.
- **DE/BS:** Stimmen und Qualität per Hörtest prüfen. Der multimodale Turn-Detektor listet Deutsch, nicht Bosnisch [L11]. Bei GPT-Live-Duplex ist ein separater Pipeline-Turn-Detector nicht dieselbe Stellschraube.
- **Worker:** Explizites Dispatch [L20] und eigene Worker/Deployments pro Sprache bleiben. Ein Worker hat eine prozessfeste Sprache; es gibt keine veränderliche globale Sprachwahl zwischen Jobs. Das SDK-Limit von einer `rtc_session` pro AgentServer wurde im Source bestätigt.
- **Telefonie:** Outbound/SIP/AMD [L17], [L18], Inbound-Dispatch [L19] und Cold/Warm-Transfer [L23], [L24] sind separate Produkt- und Testthemen, keine vorhandenen B-Fähigkeiten.
- **Secrets/Logs:** [L25], [L26]. Credentials bleiben außerhalb des Repos.
- **Privacy/Recht:** EU-Region/Data Residency, SIP-TLS/SRTP, Recording-Consent, Retention, DNC-/Kampagnenregeln und §-7-UWG-Themen mit Auftraggeber/Rechtsteam klären. Room-Namen nicht mit Telefonnummern/PII füllen. Cloud-Redaction ist kein Ersatz für Prüfung eigener History, Egress und OTLP-Exporte [L34]. LiveKit-Doku ersetzt keine Rechtsberatung.

## 9. Verifikation und Migrationsreihenfolge

### 9.1 Testpyramide

1. **Frameworkfreie Fach-/Vertragstests:** observable outcomes am Interface, bei jedem PR, ohne LLM-Kosten.
2. **Turn-Tests:** echte Agentenklassen, Assertions auf Messages/Tool Calls/Handoffs; Credentials und Kosten gesondert freigeben [L27].
3. **Simulationen:** konkrete DE/BS-Caller-Goals, `agent_expectations` und `expected_state`; Text für Logik/Tools, Audio für Full-Duplex/Barge-in [L28]–[L30].
4. **Production Evals:** erst nach freigegebener Transkript-/Insights-Konfiguration [L31].

### 9.2 Kleine PRs statt Großmerge

| Phase | Ziel | Gate |
|---|---|---|
| 0 | Baseline und Messkriterien; Stubs/Effektqualität in Doku und Testnamen eindeutig kennzeichnen; noch kein Adapter. | Ruff + 44 Bestandstests grün |
| 1 | Handoff-Messung vor Adapterarbeit: DE/BS-Faktenverlust, Latenz, Wiederholungsfragen, History-Kürzung. Neue Läufe nur nach Kostenfreigabe. | Messbericht reviewed |
| 2 | Ersten konkreten vertikalen Slice beauftragen: erst mit benanntem Live-Gegenüber Interface + Live + Fake + Contract-Tests. CRM/DNC read-only oder Offer/Outcome nach Risiko. | Contract-Tests grün |
| 3 | Mutationen und Close härten: stabile Operation-IDs, Approval-Versionen, Receipts, Duplicate-/Failure-Tests, Outcome-Transitionen und idempotenter End-Fallback. | Contract-/Lifecycle-Tests grün |
| 4 | Betrieb und Datenschutz: OTLP/Evals/Retention erst nach Freigabe. Für eine spätere B-Migration auf 1.2 direkt über OpenAI zusätzlich SDK-/Plugin-Kompatibilität, Key/Secrets, globale/USA-Datenroute, aktuelle EU-/Datenresidenz, Fallback und SIP prüfen – derzeit nur Planung. | Produkt-/Datenschutzfreigabe |
| 5 | Strukturoptionen erst danach: Tasks, Single-Agent, Decision-Guardrails oder Pipeline-Wechsel nur bei Messsignal. | Unabhängige Review + Produktfreigabe |

## 10. Alternativen und Gesamtbewertung

| Option | Bewertung | Neuer Bewertungsanlass |
|---|---|---|
| **Schlanke Basis + tiefer Fachkern + vertikale Effekt-Seams + bestehender Phasen-Handoff** | Beste Passung zu Code, ADR-0001–0006 und geprüfter Doku. **Empfohlen.** | DE/BS-Messung zeigt, dass die Phasengrenze mehr schadet als nutzt. |
| Ein Agent mit dynamischen Instructions/Tools | Weniger Handoff-Wechsel, aber größere Prompt-/Tool-Oberfläche und GPT-Live-Grenzen. | Gemessenes Handoff-Problem bei erhaltenen Guards/Capabilities. |
| Weitere Agenten/Tasks/TaskGroup | Mehr Spezialisierung gegen Latenz/Kontext/Beta-Risiko. | Dokumentiertes Split-Signal und erfolgreicher Prototyp. |
| OpenAI Agents SDK als Runtime | Patterns ja; Provider-/Responses-Bindung und Verlust des LiveKit-Stacks. | Eigenständiger Produktgrund, nicht Modularisierung allein [O1]–[O9]. |
| Graph-Workflow / Großmerge A+B / 25 Module | Hohe Komplexität und unbewiesener Nutzen bei unterschiedlichen Reifegraden. | Nachweisbar komplexes Routing/Backtracking und separater Business Case. |

**Fazit:** B ist als schlanker, testbarer Prototyp architektonisch gut, mit den derzeitigen Stubs aber **nicht als produktiver Buchungs-/Versand-/Transfer-Prozess nachweisbar**. A nicht unverändert kopieren; seine realen Adapter und Idempotenz-Patterns selektiv und mit aktueller Codeprüfung bewerten.

## 11. Unabhängige Review und Parent-Gegenprüfung

### 11.1 Review 1

Urteil: **nur nach Änderungen annehmen** – 0 Blocker, 3 High, 4 Medium, 4 Low. Wesentliche Befunde:

- **H1:** Generisches `update_instructions` ist auf GPT-Live nach Session-Start nicht nutzbar.
- **H2:** Modell-String/Deprecation nicht aus dem installierten SDK allein ableiten.
- **H3:** Vorab gelegte horizontale `interfaces/live/fake`-Schicht verletzt die eigene Seam-Regel und vertikale Slices.
- **M1/M2:** Docs- und A-Claims mit Verifikationsstatus kennzeichnen.
- **M3:** Fehlenden Close-/Outcome-Pfad ergänzen.
- **M4:** Handoff-Messung vor den Seam-Investitionen anordnen.
- **L1–L4:** DE/BS-Duplikation, Lockfile-Bezug, falscher `generation.py`-Docstring-Verweis und Interruption-Fehlerfall aufnehmen.

### 11.2 Parent-Gegenprüfung

- H1 durch SDK-Source und aktuelle Doku bestätigt.
- H2 differenziert: Docs bestätigen 1.1/Deprecation und DuplexModel-Pfad; SDK-1.9.7-Typisierung hinkt hinterher. Die damals offene Gateway-Frage wurde in Nachtrag 11.4 als A/B-Ist-/Plan-Trennung präzisiert.
- H3 bestätigt; horizontale Schicht entfernt.
- M3 präzisiert: `Agent.on_exit` läuft auch beim Handoff-Drain und wird nicht als Call-Ende verwendet.
- Parent-Zusatzbefunde per Code bestätigt: session-lokale `cb-1`, Outcome-Überschreibung, DNC-unknown und Tool-/Effektvertrag.
- Der im Bestandscode genannte `generation.py`-Verweis ist als separater Doku-Folgepunkt notiert; die Handoff-Durchsetzung liegt in 1.9.7 in `voice/tool_executor.py`. In diesem Designauftrag wurde kein Produktivcode geändert.

### 11.3 Review 2 nach Überarbeitung

Urteil: **ANNEHMEN – keine verbleibenden Blocker/High-Befunde und keine neuen Widersprüche.** Der Reviewer hatte weiterhin keinen Docs-/A-Zugriff und reproduzierte die Tests nicht; diese Nachweise stammen vom Parent. Offene Verifikationspunkte sind keine versteckten Feature-Wünsche, sondern in Abschnitt 13 genannt.

### 11.4 Nachtrag zur Modellplanung am 2026-12-29

Der Owner hat anschließend ausdrücklich bestätigt: **Für A und B soll GPT-Live 1.2 direkt über OpenAI geplant werden; es soll weder ein Merge noch eine Migration, ein Upgrade oder eine Übernahme geben.** A ist bereits 1.2 direkt über OpenAI/global/USA. B bleibt im Ist-Zustand bei 1.1 über LiveKit Inference; sein Zielbild **1.2 direkt über OpenAI** ist nur als **Plan, nicht als Implementierung** dokumentiert. Diese nachträgliche Dokumentationspräzisierung wurde nicht von der unabhängigen Architektur-Review erneut bewertet und ändert keinen Code.

## 12. Zweisprachiger Localhost-Zusatz

Die geprüfte Option wurde **zusätzlich** zur bestehenden Planung in `/tmp/stepsales-agent-vergleich` aufgenommen; die App ist nicht Teil dieses Repositories.

- Neue Datei `best-practice.js` mit vollständigen DE/BS-Inhalten.
- 10 Prinzipien, 5 Optionen, 6 Migrationsphasen und 5 offene Punkte = **26 neue Notizfelder**.
- Bestehende 25 Module, 5 Merge-Optionen, 6 Phasen und Notizen bleiben erhalten; insgesamt **51 Notizfelder**.
- Notizen funktionieren über DE/BS-Wechsel, Reload, JSON-Export/-Import und Clear; neue `bp:`-IDs werden beim Import akzeptiert.
- B-Snapshot in der App auf `b585fc8` aktualisiert; die übrige A-Architektur bleibt alter Agentenbeleg, während A-Modell/Provider direkt bei `f38bf7e` gelesen wurden.
- Modellplanung in DE und BS: **A = Ist und Plan 1.2 direkt über OpenAI; B = Ist 1.1 über LiveKit Inference, Plan 1.2 direkt über OpenAI, nicht migriert.**

Verifikation am 2026-12-29:

```bash
cd /tmp/stepsales-agent-vergleich
npm run check
npm test
CDP_PORT=9333 node browser-test.mjs
```

Ergebnis: **20/20 Node-Tests bestanden**, einschließlich Regressionstest für die A/B-Modellplanung in DE und BS; echter Headless-Chrome-Lauf mit 25 Modulzeilen, 26 Best-Practice-Zeilen, 51 Notizfeldern, DE/BS-Wechsel, Reload, Export, Import und Clear erfolgreich; **0 Runtime-Fehler**. Test-Chrome wurde gestoppt; der App-Server bleibt auf `127.0.0.1:8765`.

## 13. Offene Punkte und nicht ausgeführte Aktionen

Vor einer Produktivfreigabe bleiben offen:

1. **B-Zielplanung `openai/gpt-live-1.2` direkt über OpenAI:** Vor einer späteren Migration eigenen ADR, SDK-/Plugin-Kompatibilität, Key/Secrets, globale/USA-Datenroute, aktuelle EU-/Datenresidenz, Fallback und Tests klären. Derzeit nur Planung; B bleibt bei 1.1 über LiveKit Inference.
2. Aktueller Remote-/Code-/Test-Stand von A; der direkte Modellbeleg stammt vom lokalen HEAD `f38bf7e`, dessen Branch 21 Commits hinter dem Remote war.
3. Konkrete externe Provider für CRM, Offer, Outcome und Callback.
4. DE/BS-Handoff-Messung sowie Session-/Job-End-Verhalten im realen Input-Modus.
5. Produkt-/rechtsseitige DNC-unknown-Regel.
6. EU-/PII-/SIP-/Retention-Konfiguration und rechtliche Freigaben.
7. Ein separates Umsetzungs-Issue vor Produktivcode; in diesem Auftrag wurde kein neues Issue angelegt.

**Nicht ausgeführt:** kein Merge, kein Push, kein Deployment, keine Produktivcode- oder `.env`-Änderung, keine Modell-/Provider-Migration, keine neuen Turn-/Audio-Simulationen, keine echten externen Effekte und keine kostenpflichtigen Aktionen. Auch kein Commit: Die neuen Dokumente liegen nur im Working Tree.

## 14. Quellenregister

### 14.1 LiveKit-Docs

- **[L1]** Workflows: https://docs.livekit.io/agents/logic/workflows/
- **[L2]** Agents and Handoffs: https://docs.livekit.io/agents/logic/agents-handoffs/
- **[L3]** Chat Context: https://docs.livekit.io/agents/logic/chat-context/
- **[L4]** Tasks and Task Groups: https://docs.livekit.io/agents/logic/tasks/
- **[L5]** Agent Sessions: https://docs.livekit.io/agents/logic/sessions/
- **[L6]** Tool Loop Design: https://docs.livekit.io/agents/logic/tools/design/
- **[L7]** Tool Definition: https://docs.livekit.io/agents/logic/tools/definition/
- **[L8]** Async Tools: https://docs.livekit.io/agents/logic/tools/async/
- **[L9]** Toolsets: https://docs.livekit.io/agents/logic/tools/toolsets/
- **[L10]** Decisions: https://docs.livekit.io/agents/logic/decisions/
- **[L11]** Turn Detector: https://docs.livekit.io/agents/logic/turns/turn-detector/
- **[L12]** Adaptive Interruption Handling: https://docs.livekit.io/agents/logic/turns/adaptive-interruption-handling/
- **[L13]** Pipeline Types: https://docs.livekit.io/agents/models/pipelines/
- **[L14]** LiveKit Inference: https://docs.livekit.io/agents/models/inference/
- **[L15]** GPT-Live: https://docs.livekit.io/agents/models/realtime/gpt-live/
- **[L16]** Gemini Live API: https://docs.livekit.io/agents/models/realtime/gemini/
- **[L17]** Outbound Calls: https://docs.livekit.io/telephony/making-calls/outbound-calls/
- **[L18]** Answering Machine Detection: https://docs.livekit.io/telephony/features/answering-machine-detection/
- **[L19]** SIP Dispatch Rule: https://docs.livekit.io/telephony/accepting-calls/dispatch-rule/
- **[L20]** Agent Dispatch: https://docs.livekit.io/agents/server/agent-dispatch/
- **[L21]** Job Lifecycle: https://docs.livekit.io/agents/server/job/
- **[L22]** Server Lifecycle: https://docs.livekit.io/agents/server/lifecycle/
- **[L23]** Cold Call Forwarding: https://docs.livekit.io/telephony/features/transfers/cold/
- **[L24]** Agent-assisted Warm Transfer: https://docs.livekit.io/telephony/features/transfers/warm/
- **[L25]** Secrets Management: https://docs.livekit.io/deploy/agents/secrets/
- **[L26]** Log Collection: https://docs.livekit.io/deploy/agents/logs/
- **[L27]** Unit Tests: https://docs.livekit.io/testing/unit-tests/
- **[L28]** Agent Simulations: https://docs.livekit.io/testing/simulations/
- **[L29]** Write a Scenario: https://docs.livekit.io/testing/simulations/write-a-scenario/
- **[L30]** Simulations in CI: https://docs.livekit.io/testing/simulations/ci/
- **[L31]** Agent Evals: https://docs.livekit.io/testing/evals/
- **[L32]** Observability Overview: https://docs.livekit.io/testing/observability/
- **[L33]** OpenTelemetry Traces: https://docs.livekit.io/testing/observability/tracing/
- **[L34]** PII Redaction: https://docs.livekit.io/testing/observability/pii-redaction/

### 14.2 OpenAI Agents SDK (Python)

- **[O1]** Multi-Agent Orchestration: https://openai.github.io/openai-agents-python/multi_agent/
- **[O2]** Handoffs: https://openai.github.io/openai-agents-python/handoffs/
- **[O3]** Tools: https://openai.github.io/openai-agents-python/tools/
- **[O4]** Guardrails: https://openai.github.io/openai-agents-python/guardrails/
- **[O5]** Sessions: https://openai.github.io/openai-agents-python/sessions/
- **[O6]** Context: https://openai.github.io/openai-agents-python/context/
- **[O7]** Tracing: https://openai.github.io/openai-agents-python/tracing/
- **[O8]** Testing: https://openai.github.io/openai-agents-python/testing/
- **[O9]** Models and Provider Integrations: https://openai.github.io/openai-agents-python/models/
- **[O10]** OpenAI GPT-Live 1.2 Model Page: https://developers.openai.com/api/docs/models/gpt-live-1.2 – Modell-ID/direkter OpenAI-Nachweis; Datenresidenz gesondert prüfen.

### 14.3 Projektinterne Vorgaben und Codebelege

- `AGENTS.md`: Code owns State, dünne Tools, eigene Worker pro Sprache, Test- und Git-Regeln.
- `docs/adr/0001`–`0006`: bisherige akzeptierte Entscheidungen zu Modell, State, Terminbuchung, Handoff, Tests und Sprach-Workern; `0007`–`0008`: proposed Architektur- und Modellplanung.
- **A-Modellbeleg:** `StepSales_v2` lokal bei HEAD `f38bf7e`: `agent/src/stepsales_agent/config.py:36-46`, `agent/src/stepsales_agent/models.py:20-38` und `docs/adr/0039-gpt-live-1-2-und-gpt-6-luna.md`. Branch 21 Commits hinter dem Remote; Owner-Angabe plus Code-/ADR-Beleg, kein Live-Call.
- `building-livekit-agents/references/state-and-effects.md` und `decision-models.md`: projekt-/skillseitige Mutations-, Approval-, Close- und Decision-Regeln; nicht als LiveKit-Docs-Zitat ausgegeben.
- `codebase-design` inklusive `DEEPENING.md`: Module/Interface/Implementation/Adapter/Seam und Zwei-Adapter-Regel.
- Direkte Codebelege in diesem Bericht: `src/telesales/main.py`, `agents.py`, `tools.py`, `core.py`, `state.py`, `tests/test_core.py`, `pyproject.toml`, `uv.lock`, `.github/workflows/pruefungen.yml` sowie installierter SDK-Source 1.9.7.

### 14.4 Bewusst nicht abgedeckt

- Nicht jede auto-generierte API-/Referenzseite und nicht die vollständige Node.js-Parität.
- Keine Live-Prüfung von OpenAI, LiveKit Cloud, SIP-Trunk, n8n, CRM, Stripe, Langfuse oder externen Webhooks.
- Keine aktuelle Remote-Prüfung von Repo A; der direkte Modellbeleg stammt vom lokalen HEAD `f38bf7e` mit 21 fehlenden Remote-Commits. Spätere Remote-Behauptungen werden nicht als Ist-Stand übernommen.
- Keine vollständige Rechts-, DSGVO- oder §-7-UWG-Prüfung; dazu sind Auftraggeber/Rechtsteam erforderlich.
- Keine belastbaren eigenen DE/BS-Latenz-, AMD- oder Sprachqualitätsmessungen in diesem Designauftrag.
- Keine Kosten- oder Verfügbarkeitszusage für künftige Turn-, Simulations-, Audio- oder Produktivläufe.

## Nachtrag 2026-12-30 – Ist-/Plan-Aussagen zur Modellmigration

Alle Aussagen in diesem Bericht zu **B = Ist 1.1 über LiveKit Inference, Plan 1.2 nicht migriert** beschreiben ausschließlich den Stand vom 2026-12-29. Sie sind durch [ADR-0009](../adr/0009-gpt-live-1-2-direkt-openai-global.md) und Issue #18 ersetzt: direkter OpenAI-Zugang über den **globalen** Endpunkt, `gpt-live-1.2` mit `gpt-6-luna`, separate BS-Variablen und zunächst unveränderter Handoff. Phase 1 ist lokal umgesetzt, aber ohne echte OpenAI-Calls, Audio-Abnahme oder Deployment. Die frühere EU-Aussage zu 1.2 ist durch die vollständig abgerufene aktuelle Residency-Tabelle (US und EU) zu präzisieren. Die übrigen Architekturempfehlungen bleiben Historie und werden nicht still umgeschrieben. Details: [Aktuelle Modellrecherche](gpt-live-1-2-direct-openai-migration.md).
