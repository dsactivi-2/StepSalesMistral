# GPT-Live 1.2 direkt über OpenAI – Migrationsrecherche für DE und BS

**Stand:** 2026-12-30 (UTC), während Phase 1 aktualisiert

**Repository:** `dsactivi-2/StepSalesMistral`

**Branch:** `feat/18-gpt-live-1-2-direct-openai`

**Issue:** [#18](https://github.com/dsactivi-2/StepSalesMistral/issues/18)

**Untersuchter Ausgangsstand:** `e515fd978821188b24959c1a2e885593cdcd268e`

**Implementierungsstand:** Phase 1 in Code, Tests und Doku umgesetzt; keine Live-Calls oder Deployment

**Umfang:** deutsche und bosnische Worker, Voice-Modell, Backend-Modell, Provider, Tool-Calling, Prompts, VAD, Handoff, Tests, Datenroute und Dokumentation

## 1. Ergebnis in Kürze

1. **Das Zielmodell ist bei OpenAI belegt:** `gpt-live-1.2` ist die offizielle Modell-ID für `/v1/live/sessions`; Function Calling wird unterstützt. Das Backend-Ziel **`gpt-6-luna`** ist ebenfalls offiziell belegt und wird in der OpenAI-Delegationsdoku ausdrücklich als Startwert empfohlen.
2. **LiveKit Inference ist dafür derzeit nicht der belegte Weg:** Die LiveKit-Tabelle listet weiterhin nur `openai/gpt-live-1.1` und das als deprecated markierte `openai/gpt-live-1`, nicht 1.2. Ein bloßes Ersetzen des bisherigen Defaults auf `openai/gpt-live-1.2` ist daher nicht als belegte funktionierende Inference-Konfiguration dokumentiert.
3. **Direkter Zugang erfordert mehr als eine Modelländerung:** Das OpenAI-Plugin `openai.realtime.GPTLiveModel`, eine zusätzliche Abhängigkeit, eigene OpenAI-Credentials, das andere Modell-ID-Format und eine ausdrücklich gesetzte VAD müssen berücksichtigt werden.
4. **Die ältere Residency-Notiz ist überholt:** Die vollständig abgerufene offizielle OpenAI-Tabelle vom 2026-12-30 nennt `gpt-live-1`, `gpt-live-1.1` **und `gpt-live-1.2`** für `/v1/live/sessions` mit Storage und Processing in **United States und Europe (EWR + Schweiz)**. Die frühere Aussage „1.2 nicht EU-datenresidenzfähig“ darf nicht mehr ungeprüft übernommen werden.
5. **Der bestehende Qualifier→Sales-Handoff ist ein Migrationsrisiko:** Bei unterschiedlichen Instructions startet GPT-Live laut LiveKit-Doku eine neue Session und spielt die Conversation als Startup-History erneut ein. Das muss mit Audio-Tests geprüft werden; ein größerer Agenten-Umbau ist nicht automatisch der erste Schritt.
6. **Empfehlung:** eine kleine, phasenweise Migration auf direkten OpenAI-Zugang mit `gpt-live-1.2` und `gpt-6-luna`, lokale Silero-VAD, sequentielle Tool-Calls für zustandsändernde Abläufe und unveränderte Dispatch-Namen. Erst testen, dann über einen Handoff-Umbau entscheiden.

**Owner-Entscheidung nach der Recherche:** direkter OpenAI-Zugang über den **globalen** Endpunkt, separate BS-Modellvariablen mit Fallback und zunächst unveränderter Handoff. Phase 1 wurde danach lokal umgesetzt. **Es gab weiterhin keine kostenpflichtigen API-Calls, Turn-Tests, Simulationen oder Deploys; die produktive `.env` wurde nicht verändert.**

> **Nachtrag 2026-12-30 (PR #20):** Die weiter unten historisch beschriebene KI-Pflichtansage und aktive Qualifier-Begrüßung sind durch [ADR-0010](../adr/0010-outbound-wartet-auf-erste-aeusserung.md) ersetzt. Qualifier DE/BS warten jetzt auf die erste Äußerung des Angerufenen; direkte Mensch/KI-Fragen werden weiterhin wahrheitsgemäß beantwortet. Die übrigen Migrationsbefunde bleiben unverändert.

## 2. Beweislage und Verifikationsgrenzen

| Prüfgebiet | Tatsächlich geprüft | Grenze |
|---|---|---|
| LiveKit-Docs | GPT-Live-, OpenAI-Integrations-, Models-, Inference- und Silero-VAD-Seiten über den LiveKit-Docs-Connector; Renderstand 2026-12-30 | Docs beschreiben nicht jedes Konto-/Gateway-Verhalten |
| LiveKit-SDK | `uv.lock` und installiertes `livekit-agents 1.9.7`; GPT-Live-Core, Inference-Adapter, Session-/Handoff- und VAD-Code direkt gelesen | Plugin-Klassen zunächst gegen die gleich versionierte v2-Referenz geprüft, in #18 zusätzlich lokal installiert und mit Dummy-Key konstruiert; kein Live-Call |
| LiveKit-Releases | Offizieller `livekit/agents`-Release-Feed mit stabilem Stand `livekit-agents@1.9.7` und Code-Suche nach `gpt-live-1.2` | Keine explizite 1.2-Nennung gefunden; das ist kein Beweis, dass ein direkter Modell-Slug technisch abgelehnt wird |
| OpenAI-Docs | Offizielle Modellseiten und Markdown-Guides; entscheidungsrelevante Abschnitte zu Live-Sessions, Delegation, Migration, Prompting und Data Residency, Residency-Tabelle vollständig | Kontofreischaltung, bezahlte Nutzungsstufe, tatsächliche Modellzugriffe und Audioqualität wurden nicht live getestet |
| Repo-Code | Ausgangs- und Umsetzungsstand: `main.py`, neue `models.py`, `agents.py`, `prompts.py`, `prompts_bs.py`, Tests, `.env.example`, ADR-0001/0008/0009 | Lokale produktive `.env`-Werte und Deployment-Secrets wurden nicht gelesen oder verändert; keine Secrets ausgegeben |
| Unabhängige Zweitprüfung | Child `openai-model-docs` mit eigenen Primärquellen | Dessen Hinweis auf eine gekürzte Residency-Detailtabelle wurde durch den vollständigen Abruf der Primärtabelle aufgeklärt; siehe Abschnitt 4 |

Wichtig: Die vorhandenen `tests/agent` verwenden ein Pipeline-LLM im Textmodus. Sie belegen **nicht** das GPT-Live-Split-Instruction-Verhalten, Audio- und Reconnect-Verhalten oder das Verhalten des direkten Plugins.

**Deterministische Prüfungen in #18 am 2026-12-30:** `uv run --frozen ruff check src tests` → `All checks passed!`; `uv run --frozen pytest tests/test_core.py tests/test_prompts.py tests/test_models.py tests/agent/test_transfer_guard.py -q` → **75 passed**. Zusätzlich wurden beide Scenario-YAML-Dateien geparst und die installierten Versionen `livekit-agents`/`livekit-plugins-openai`/`livekit-plugins-silero` jeweils **1.9.7** bestätigt. Das sind Konfigurations-, Logik-, Prompt- und Guard-Tests mit Dummy-Key/gemockter VAD, keine LLM-/Audio-Tests.

## 3. Modell- und Provider-Fakten

| Thema | LiveKit Inference – bisheriger Ist-Weg | Direkter OpenAI-Zugang – Zieloption |
|---|---|---|
| Klasse | `inference.DuplexModel` | `openai.realtime.GPTLiveModel` aus `livekit.plugins.openai` |
| Voice-Modell-ID | Provider-präfix, z. B. `openai/gpt-live-1.1` | nackter OpenAI-Slug, z. B. `gpt-live-1.2` |
| Offiziell gelistete GPT-Live-Modelle | 1.1 und deprecated 1; **1.2 nicht gelistet** | OpenAI führt `gpt-live-1.2` ausdrücklich |
| Authentication | `LIVEKIT_API_KEY` / `LIVEKIT_API_SECRET` | `OPENAI_API_KEY`; bezahlte Nutzungsstufe erforderlich |
| Backend-Optionen | `extra_kwargs={"responses_options": ...}` | `responses_options={...}` direkt am `GPTLiveModel` |
| Backend-Ziel | LiveKit-Beispiele/Defaults nennen noch `gpt-5.6-luna` | OpenAI-Delegationsguide: „Start with `gpt-6-luna`“; `gpt-6-luna` unterstützt Responses und Function Calling |
| Provider Tools | WebSearch/FileSearch/CodeInterpreter laut LiveKit nicht über Inference | Mit OpenAI-Plugin möglich; für die bestehende Migration nicht erforderlich |
| Abrechnung | LiveKit Cloud | OpenAI: Voice nach Session-Dauer, Backend/Tools separat |
| Region | LiveKit Region Restriction; EU-Endpunkt nur wenn in der Modelltabelle markiert | Globaler SDK-Default oder ausdrücklich `us.api.openai.com` / `eu.api.openai.com`, abhängig von Projekt und Key |

### Offizielle Preisdaten zum Recherchezeitpunkt

- GPT-Live 1.2 Audio: **0,05 USD pro aktiver Minute**, mit Video 0,07 USD, Standby 0,02 USD; Backend und Tools werden separat abgerechnet.
- `gpt-6-luna` Standard bei kurzem Kontext: **0,10 USD / 1 Mio. Input-Tokens**, 0,50 USD / 1 Mio. Output-Tokens; regionale Verarbeitung kann 10 % Aufschlag bedeuten, Fast Mode 2×.
- Das sind Dokumentationspreise, **keine durchgeführten Tests und keine Kostenfreigabe**.

## 4. Datenresidenz: korrigierter Primärbefund

Die vollständige offizielle Tabelle unter [Data residency](https://developers.openai.com/api/docs/guides/data-residency) enthält beim Abruf diese Zeile:

| Endpoint | Service | Storage regions | Processing regions | Supported models |
|---|---|---|---|---|
| `/v1/live/sessions` | GPT-Live | United States, Europe (EWR + Schweiz) | United States, Europe (EWR + Schweiz) | `gpt-live-1`, `gpt-live-1.1`, `gpt-live-1.2` |

Die Endpoint-Notizen ergänzen:

- `store` ist bei GPT-Live standardmäßig `false`.
- GPT-Live 1, 1.1 und 1.2 sind für Zero Data Retention eligible; bei ZDR überschreibt die API `store: true` mit `false`.
- **Delegated Backend-Modelle und Tools haben eigene Datenkontrollen.** Die Voice-Region allein beweist daher keine durchgehende EU-Verarbeitung.
- `gpt-6-luna` unterstützt laut Modellseite und Residency-Tabelle EU-Datenresidenz mit Standard, Fast, Flex und Batch; `/v1/responses` ist für US und EU gelistet.

### Konsequenz für die Routenwahl

| Route | Bedeutung | Offener Punkt |
|---|---|---|
| SDK-Default `https://api.openai.com/v1` | Direkter globaler Endpunkt | **Nicht als garantierte US-Verarbeitung darstellen** |
| `https://us.api.openai.com/v1` | Ausdrückliche US-Route für Live und Responses, sofern Projekt/Key berechtigt | Konto-, Projekt- und Key-Berechtigung vor Migration bestätigen |
| `https://eu.api.openai.com/v1` | Inzwischen offiziell für GPT-Live 1.2 und `gpt-6-luna` vorgesehen | EU-Projekt-Key bzw. aktivierte Per-Request-Residency; Backend-/Tool-Route ebenfalls prüfen |

Die regionale Projektkonfiguration ist nach OpenAI-Doku nach der Projekterstellung unveränderbar; die allgemeinen Eligibility-Hinweise nennen eine Sales-Freischaltung. Das ist vor einer produktiven Routenfestlegung mit dem tatsächlichen OpenAI-Konto zu klären.

**Doku-Pflege-Folge:** ADR-0008 und die älteren Mistral-Research-Notizen wurden mit Status- bzw. Datumsnachträgen versehen. Eine etwaige Pflege entsprechender StepSales_v2-Notizen ist ein separater Auftrag und hier nicht erfolgt.

## 5. Umgesetzte Auswirkungen in #18

Vor #18 verdrahtete `main.py` `inference.DuplexModel` mit `openai/gpt-live-1.1` und `gpt-5.6-luna`; das Lockfile enthielt kein OpenAI-Plugin. Phase 1 hat diesen Ist-Stand wie folgt geändert:

| Bereich | Umgesetzter Stand in #18 |
|---|---|
| Dependency | `livekit-agents[openai,silero]~=1.9.7`; Lockfile aktualisiert. Installiert und geprüft: Agents/OpenAI-Plugin/Silero-Plugin jeweils 1.9.7 |
| Import/Konstruktor | Neue `models.py` mit `build_llm()` erzeugt `openai.realtime.GPTLiveModel`; `responses_options` liegt direkt am Plugin-Objekt |
| Voice-ID | Externe Konfiguration bleibt `openai/gpt-live-1.2`; `openai_model_id()` normalisiert zu `gpt-live-1.2` und validiert das Format |
| Backend-ID | `gpt-6-luna` bleibt nackter Slug und wird nicht durch den Voice-ID-Helper geschickt |
| DE/BS-Variablen | BS nutzt `TELESALES_MODEL_BS` und `TELESALES_BACKEND_MODEL_BS` mit Fallback auf die bisherigen gemeinsamen Variablen |
| Credentials | `OPENAI_API_KEY` wird benötigt und bei Fehlen kontrolliert abgelehnt; kein Key wurde ausgegeben oder committed |
| Base URL | Owner-entschieden: global `https://api.openai.com/v1`; Leerstring wird auf diesen Default normalisiert, keine US-/EU-Zusage |
| VAD | `main.py` registriert `_prewarm` über `server.setup_fnc`; `silero.VAD.load()` wird pro Worker vorbereitet und explizit an `create_session()` übergeben |
| Tool-Optionen | `delegation="responses"`, `parallel_tool_calls=False`, `reasoning.effort="medium"`; kein Service Tier und kein `include_input_audio` |
| Dispatch/Sprache | `stellenanzeigen-telesales` und `stellenanzeigen-telesales-bs` sowie eigene Worker mit `TELESALES_LANGUAGE` bleiben unverändert |

### Verbindliche Implementierung statt alter Zielskizze

Die verbindliche Implementierung liegt jetzt in `src/telesales/models.py` und `src/telesales/main.py`; die frühere offene Zielskizze ist damit gegenstandslos. Vereinfacht lautet die Verdrahtung:

```python
llm = build_llm(lang, texts.BACKEND_INSTRUCTIONS)
session = AgentSession(
    llm=llm,
    vad=vad,  # lokale Silero-VAD aus dem Prewarm
    userdata=LeadState(),
)
```

Die vollständige Factory einschließlich API-Key, Base URL, Sprach-Fallbacks und Responses-Optionen ist in `models.py` testbar gekapselt.

## 6. Tool-Calling und Prompt-Anpassungen

### Was nicht neu gebaut werden muss

Bei Responses-Delegation über das LiveKit-Plugin ruft das **Backend-Modell** die registrierten `@function_tool`-Methoden aus; das Framework führt sie im Agent-Prozess aus und sendet die Ergebnisse zurück. Die rohen OpenAI-Schritte `response.output_item.done` → `response.item.create` → `response.create` müssen daher **nicht manuell in `core.py` oder `tools.py` nachgebaut werden**.

Die vorhandene Regel „Code owns State, Modell interpretiert“ bleibt maßgeblich. Insbesondere Buchung, Storno, DNC, Bestätigungen und Outcome müssen zusätzlich im Code abgesichert bleiben.

### Einstellungen und offene Folgepunkte

| Einstellung | Stand in #18 | Begründung |
|---|---|---|
| `parallel_tool_calls` | Anfangs ausdrücklich `False` | Proposal → Buchung → Storno und Lead-Updates sind zustandsabhängig; sequentielle Calls reduzieren Race-/Doppelaktionsrisiken. Später können reine Lese-Tools gesondert parallelisiert werden |
| `reasoning.effort` | Explizit `medium` gesetzt; `low` und `medium` später auf eigenen Szenarien vergleichen | `gpt-6-luna` unterstützt none/low/medium/high/xhigh/max; Qualität und Latenz sind auf eigenen Szenarien zu vergleichen |
| `service_tier` | Zunächst nicht setzen (Default) | `priority`/Fast kann Kosten und Projektvoraussetzungen ändern; nicht ungeprüft aktivieren |
| `include_input_audio` | Nicht aktivieren | `gpt-6-luna` hat keine Audio-Input-Modalität; das LiveKit-1.9.7-`ResponsesDelegationOptions` enthält dieses Feld außerdem nicht |
| Tool-Result-Handling | Bestehende dünne Wrapper und Code-Guards unverändert; bestehende Regressionstests weiter grün | Das Framework übernimmt den Plugin-Result-Flow |
| Usage | **Offener Folgepunkt, nicht in Phase 1 umgesetzt:** Voice-Sekunden und Backend-Tokens beim Shutdown protokollieren | Das Direkt-Plugin meldet beide Metriken getrennt; das unterstützt die Kostenkontrolle |

### Prompt-Form

Die DE/BS-Prompts hatten bereits getrennte Voice- und Backend-Texte. In #18 wurde die von OpenAI empfohlene Struktur ergänzt:

- Voice-Prompts mit den empfohlenen Überschriften **Backchannel policy**, **Interruption policy** und **Delegation policy**; die Erläuterungen darunter auf Deutsch bzw. Bosnisch.
- Fähigkeiten in natürlicher Sprache beschreiben; Funktionsnamen und Schemas gehören ins Backend. `cancel_callback` wurde aus den Voice-Sales-Texten entfernt und bleibt in Backend-/Tool-Beschreibungen.
- Der Backend-Prompt behält Verfahren, Bestätigungen, Faktenlieferungen und Fehlerbehandlung.
- Pflichtansage, DNC-, Buchungs- und Storno-Regeln nicht durch Prompt-Optimierung verwässern.

`session.generate_reply(instructions=...)` ist im installierten SDK für GPT-Live auf `append_commentary` abgebildet und nicht mit einem verbotenen Ersatz der Voice-Instructions gleichzusetzen. Ein späteres Ersetzen der Instructions nach Session-Start ist dagegen im Plugin nicht zulässig; zusätzliche Regeln laufen über `append_instructions` mit dem dokumentierten Limit von 500 Tokens pro Append.

**Separater Compliance-Punkt:** OpenAI empfiehlt für exakt zu sprechende Ansagen die Prüfung der tatsächlichen Audioausgabe und bei erforderlichem Liefernachweis application-controlled Playback. Die heutige Begrüßung über `generate_reply` allein beweist nicht, dass die KI-Pflichtansage wörtlich und vollständig abgespielt wurde. Das sollte als eigener Prüfpunkt behandelt werden.

## 7. Handoff, Kontext und Unterbrechungen

`QualifierAgent.transfer_to_sales` und die BS-Variante erzeugen einen neuen Agenten mit anderen Instructions. Für GPT-Live gilt:

- Voice- und Backend-Instructions sind im LiveKit-Plugin nach Session-Start nicht ersetzbar.
- Ein Handoff mit anderen Instructions oder anderem Chat-Kontext startet eine neue GPT-Live-Session.
- Die Conversation wird als Startup-History erneut gesendet; LiveKit begrenzt diese auf **128 Messages und 8.192 gerenderte Tokens** und verwirft bei Überschreitung die ältesten Einträge.
- Tools dürfen dagegen im laufenden Session-Kontext aktualisiert werden.

**Empfehlung:** In der ersten Migration den fachlichen Handoff vorerst behalten und speziell testen: Übergabe ohne Doppelbegrüßung, erhaltener LeadState, keine verlorenen Bestätigungen, kein doppelter Tool-Call, hörbarer Verbindungswechsel und Verhalten bei langer History. Erst bei nachweisbaren Problemen auf ein Ein-Agenten-Phasenmodell mit code-seitigen Phasen-Guards umstellen. Das wäre ein eigener Architektur-ADR, kein versteckter Bestandteil eines Modellupdates.

Für Barge-in ist eine explizite VAD erforderlich. Die offizielle Silero-Seite bestätigt lokale CPU-Ausführung und `silero.VAD.load()`. Prewarm und kurze/längere Unterbrechungen müssen in DE und BS getestet werden.

## 8. Deutsch und Bosnisch

| Variante | Offizieller Befund | Empfehlung |
|---|---|---|
| Deutsch | Die OpenAI-Voice-Tabelle führt `nuri` und `juni` (feminin) sowie `flitz` (maskulin) mit Sprache **German**. Die Konversationssprache wird zusätzlich über Instructions gesteuert | Stimme zunächst unverändert lassen, damit die Modellmigration isoliert testbar bleibt. `juni`/`nuri` anschließend in einem separaten Hörtest vergleichen |
| Bosnisch | **Kein Bosnisch-Eintrag in der offiziellen Voice-Tabelle gefunden**; keine belastbare offizielle Zusage für bosnische Gesprächsqualität | Nicht als offiziell unterstützt darstellen. Vorerst `marin` nur als zu testenden Ausgangswert behalten; verbindliche BS-Audioabnahme oder Custom-Voice-Prüfung einplanen |

Die SDK-Typisierung `GPTLiveVoices` in 1.9.7 ist enger als die aktuelle OpenAI-Tabelle; der Konstruktor akzeptiert zusätzlich `str`. Das ist kein Ersatz für einen tatsächlichen Kontotest der gewählten Stimme.

## 9. Migrationsplan und Umsetzungsstatus

### Phase 0 – Entscheidungen und Ausgangssicherung: erledigt

- Provider und Route bestätigt: direkter OpenAI-Zugang über den **globalen** Endpunkt statt Inference oder einer regionalen Zusage.
- Separate BS-Modellvariablen mit Fallback auf die gemeinsamen Variablen bestätigt.
- Handoff vorerst unverändert; Stimmen vorerst `marin` in DE und BS.
- Issue **#18** mit prüfbarem Acceptance-Kriterium angelegt; Branch in `feat/18-gpt-live-1-2-direct-openai` umbenannt und auf Docs-Stand `e515fd9` gebracht.
- **ADR-0009** angelegt; ADR-0001 und ADR-0008 mit Status und datiertem Nachtrag darauf verwiesen, ohne die Historie still umzuschreiben.

### Phase 1 – Deterministische Umsetzung ohne kostenpflichtige Calls: lokal umgesetzt

Geänderte Dateien:

- `pyproject.toml`, `uv.lock`, `.github/workflows/pruefungen.yml`
- neu `src/telesales/models.py`; geändert `src/telesales/main.py` und nur kommentarisch `src/agent.py`
- `src/telesales/prompts.py`, `src/telesales/prompts_bs.py`
- neu `tests/test_models.py`; erweitert `tests/test_prompts.py`; bestehende Core-/Guard-Tests unverändert
- `.env.example`, `README.md`, `AGENTS.md`, `docs/agenten-uebersicht.md`, ADR-/Research-Dokumente
- `scenarios.yaml`, `scenarios.bs.yaml` für die spätere Audioabnahme

Durchgeführte deterministische Prüfungen:

- Plugin-Typ, normalisierte Voice-ID `gpt-live-1.2`, Backend-ID `gpt-6-luna` und Backend-Instructions je Sprache.
- Prefix-Normalisierung, BS-Fallback und Ablehnung ungültiger Konfiguration.
- Explizite VAD und Prewarm-Verdrahtung mit Mock; kein Modell-Download.
- `parallel_tool_calls=False`, `reasoning.effort="medium"` und unveränderte Transfer-/DNC-/Callback-Guards.
- **75 passed** plus Ruff `All checks passed!`; beide Scenario-YAML-Dateien erfolgreich geparst. Keine Turn-Tests als vermeintlichen GPT-Live-Nachweis ausgegeben.

### Phase 2 – Kostenpflichtige Audio-Verifikation erst nach gesonderter Freigabe: **nicht ausgeführt**

Vor jedem Lauf Minuten, erwartete Backend-Nutzung und ungefähre Kosten nach aktuellem Preisstand ansagen. Mindestens je Sprache:

1. Wartepause vor der ersten Nutzeräußerung, kurze Begrüßung danach und wahrheitsgemäße direkte KI-Auskunft.
2. Firma/DNC und verweigerter Handoff ohne Voraussetzungen.
3. Qualifier→Sales-Handoff mit LeadState- und Kontext-Erhalt.
4. Paketdaten und Angebots-Tool-Call.
5. Callback: Proposal → Buchung → Storno, inklusive Bestätigungen und ohne Doppel-Call.
6. Kurze und lange Unterbrechung/Barge-in.
7. Werkzeugfehler ohne erfundene Ersatzfakten.
8. Längere Conversation/Handoff-History und Session-Ende.

### Phase 3 – Deployment nur nach ausdrücklicher Freigabe: **nicht ausgeführt**

- Zielplattform, Projekt, Deployment und DE/BS-Worker einzeln bestätigen.
- `OPENAI_API_KEY` und gewählte Base URL als Secrets/Konfiguration setzen; Dispatch-Namen nicht ändern.
- Rollback auf den letzten grünen Stand dokumentieren.
- Nach Deployment neue CI-/Audio-Checks auf dem tatsächlichen Commit verlangen; alte grüne Tests nicht auf den neuen Stand übertragen.

## 10. Getroffene Entscheidungen und verbleibende Live-Prüfungen

1. **Provider/Route:** direkter OpenAI-Zugang mit eigenem Key über `https://api.openai.com/v1`; keine US-/EU-Zusage und kein automatischer Fallback.
2. **DE/BS-Konfiguration:** separate `*_BS`-Variablen mit Fallback auf die gemeinsamen Variablen; Dispatch-Namen unverändert.
3. **Handoff:** zunächst unverändert; Reconnect, LeadState, Kontext und Doppel-Calls bleiben mit Audio zu prüfen.
4. **Stimme:** vorerst `marin` in beiden Sprachen. Deutsche Alternativstimmen und bosnische Qualität werden nicht ohne Hörtest bewertet.
5. **Weiterhin offen:** echte Konto-/Key-Berechtigung, Modellverfügbarkeit im eigenen Konto, Datenroute des vorhandenen Keys, DE/BS-Audioabnahme und Deployment. Diese Punkte sind durch Phase 1 nicht entschieden oder verifiziert.

## 11. Primärquellen

### OpenAI

- [GPT-Live 1.2 Modellseite](https://developers.openai.com/api/docs/models/gpt-live-1.2)
- [GPT-6 Luna Modellseite](https://developers.openai.com/api/docs/models/gpt-6-luna)
- [Getting started with GPT-Live](https://developers.openai.com/api/docs/guides/live)
- [Managing GPT-Live sessions](https://developers.openai.com/api/docs/guides/live-conversations)
- [Delegation and tools in GPT-Live](https://developers.openai.com/api/docs/guides/live-delegation)
- [Migrate to GPT-Live](https://developers.openai.com/api/docs/guides/live-migration)
- [Prompting GPT-Live](https://developers.openai.com/api/docs/guides/live-prompting)
- [Data residency](https://developers.openai.com/api/docs/guides/data-residency)
- [Introducing GPT-Live 1.2](https://openai.com/index/introducing-gpt-live-1-2/)

### LiveKit

- [OpenAI GPT-Live](https://docs.livekit.io/agents/models/realtime/gpt-live/)
- [OpenAI and LiveKit](https://docs.livekit.io/agents/integrations/openai/)
- [LiveKit Inference](https://docs.livekit.io/agents/models/inference/)
- [Silero VAD plugin](https://docs.livekit.io/agents/logic/turns/vad/)
- [LiveKit Agents Releases](https://github.com/livekit/agents/releases)
- Installierter SDK-Source `livekit-agents 1.9.7`: `llm/_realtime/gpt_live.py`, `inference/realtime/gpt_live.py`, `voice/agent_activity.py`, `voice/agent_session.py`; sowie die gleich versionierte Plugin-Referenz `livekit-plugins-openai 1.9.7`

## 12. Nicht ausgeführt

- Kein Merge-Commit, kein Commit, kein Push und kein Deployment; der approved Docs-Stand wurde lediglich per Fast-forward als lokale Basis übernommen
- Keine produktive `.env`-Änderung und keine Credentials gelesen oder ausgegeben; Code-/Doku-Änderungen aus #18 sind nur lokal und uncommittet
- Keine kostenpflichtigen OpenAI-/LiveKit-Calls, LLM-Turn-Tests, Audio-Simulationen oder produktiven Telefonate
- Keine neuen Scenario-IDs durch einen CLI-Lauf vergeben; die sechs neuen Szenarien warten auf den ersten freigegebenen Lauf
- Keine Zusage zur Konto-Verfügbarkeit, zur bosnischen Sprachqualität oder zur tatsächlichen Region des vorhandenen Keys
- Kein Usage-Logging für Voice-Sekunden/Backend-Tokens; das bleibt ein dokumentierter Folgepunkt
