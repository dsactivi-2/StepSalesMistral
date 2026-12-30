---
status: accepted
---
# GPT-Live 1.2 direkt über OpenAI mit globalem Endpunkt für DE und BS

**Datum:** 2026-12-30

**Issue:** [#18 – Phase 1: GPT-Live 1.2 direkt über OpenAI für DE und BS](https://github.com/dsactivi-2/StepSalesMistral/issues/18)

**Ersetzt:** ADR-0001 und ADR-0008

## Kontext

Bisher nutzten beide Sprachvarianten `inference.DuplexModel` mit `openai/gpt-live-1.1` und `gpt-5.6-luna` über LiveKit Inference. Die aktuelle LiveKit-Doku listet GPT-Live 1.2 für Inference nicht. OpenAI führt `gpt-live-1.2` für `/v1/live/sessions` und empfiehlt `gpt-6-luna` als Startwert für Responses-Delegation. Der Owner möchte eigenen OpenAI-Key und eigene Abrechnung nutzen.

Die vollständige OpenAI-Residency-Tabelle vom 2026-12-30 listet GPT-Live 1.2 für US und EU. Gewählt wurde dennoch ausdrücklich der **globale Endpunkt**, nicht eine regionale Zusage. Details und Quellen: [Research-Bericht](../research/gpt-live-1-2-direct-openai-migration.md).

## Entscheidung

1. **Provider:** `openai.realtime.GPTLiveModel` aus `livekit-plugins-openai` mit eigenem `OPENAI_API_KEY`; LiveKit bleibt Transport-/Worker-Plattform.
2. **Modelle:** extern `openai/gpt-live-1.2`, am Plugin normalisiert zu `gpt-live-1.2`; Backend immer als nackter Slug `gpt-6-luna`.
3. **Route:** `https://api.openai.com/v1` als expliziter Default. Ein leerer `OPENAI_BASE_URL`-Wert wird auf diesen Default normalisiert. Aus der globalen Route folgt keine garantierte US- oder EU-Verarbeitung.
4. **Sprachkonfiguration:**
   - DE: `TELESALES_MODEL` und `TELESALES_BACKEND_MODEL`
   - BS: `TELESALES_MODEL_BS` und `TELESALES_BACKEND_MODEL_BS`, mit Fallback auf die gemeinsamen Variablen
   - Stimmen bleiben vorerst über `TELESALES_VOICE` und `TELESALES_VOICE_BS` getrennt und auf `marin`
5. **VAD:** lokale `silero.VAD.load()` mit Prewarm pro Worker-Prozess; die VAD wird ausdrücklich an die `AgentSession` übergeben.
6. **Tool-Calling:** Responses-Delegation mit `parallel_tool_calls=False` und `reasoning.effort="medium"`. `service_tier` bleibt unset; `include_input_audio` wird nicht verwendet.
7. **Handoff:** Der bestehende Qualifier→Sales-Handoff und alle Fach-Guards bleiben zunächst unverändert.
8. **Fallback:** Kein automatischer Wechsel zu LiveKit Inference, einem anderen Modell oder einer anderen Region. Rollback erfolgt über den letzten grünen Commit beziehungsweise das letzte grüne Deployment.

## Warum

- Direkter OpenAI-Zugang ist für die gewünschten Modell-IDs offiziell belegt; ein bloßes Umbenennen des Inference-Defaults wäre es nicht.
- Die Trennung externer Provider-ID und Plugin-Slug erhält kompatible Konfiguration und vermeidet falsche API-IDs.
- Separate BS-Variablen erlauben eine spätere unabhängige Sprachmigration; der Fallback schützt Bestandsinstallationen.
- Sequentielle Tool-Calls reduzieren Race-Risiken bei Proposal → Buchung → Storno und Lead-Updates. Der Code bleibt weiterhin autoritativ für State und Guards.
- Lokale Silero-VAD erfüllt die GPT-Live-Anforderung für Barge-in, ohne ein weiteres LiveKit-Inference-Modell zu benötigen.

## Considered Options

- **LiveKit Inference mit 1.1 behalten:** verworfen, weil das Ziel ausdrücklich 1.2 und direkter OpenAI-Zugang ist.
- **Direkt US oder EU statt global:** nicht gewählt; regionale Projekt-/Key-Berechtigungen und durchgehende Backend-/Tool-Routen wären gesondert zu bestätigen.
- **Automatischer Provider-/Regionen-Fallback:** verworfen, weil er Kosten, Datenroute und Fehlerbilder verschleiern und die Testfläche verdoppeln würde.
- **Vorab Ein-Agenten-Refaktorisierung:** verworfen für Phase 1; der Handoff wird erst anhand von Audio-Befunden verändert.

## Consequences

- `src/telesales/models.py` kapselt Umgebungsauflösung, ID-Normalisierung und Plugin-Erzeugung; `main.py` verdrahtet Session und VAD-Prewarm.
- `pyproject.toml` und `uv.lock` enthalten die OpenAI- und Silero-Extras. Versionssprünge werden beim Lockfile-Update ausdrücklich geprüft.
- DE/BS-Prompts erhalten Backchannel-, Interruption- und Delegation-Abschnitte. Werkzeugnamen und abhängige Verfahren bleiben im Backend; KI-Ansage, DNC-, Transfer-, Buchungs- und Storno-Regeln bleiben erhalten.
- Deterministische Tests verwenden Dummy-Keys und gemockte VAD. Sie beweisen Konfiguration, aber keine echte Modellverfügbarkeit oder Audioqualität.
- Vor produktiver Nutzung sind ein berechtigter OpenAI-Key, die Konto-/Projektprüfung und gesondert freigegebene DE/BS-Audio-Tests erforderlich. Das gilt besonders für Handoff-Reconnects, Kontextgrenzen, Barge-in und bosnische Sprachqualität.
- `store=true` und Session-Aufnahmen werden nicht aktiviert. Direkter OpenAI-Zugang erbt nicht automatisch die ZDR-Zusagen von LiveKit Inference; Backend und Tools haben eigene Datenkontrollen.

## Verifikationsgrenze

Diese ADR dokumentiert die getroffene Architekturentscheidung, **nicht** einen erfolgten Produktiv-Call, eine Audio-Abnahme oder ein Deployment. Die jeweils tatsächlichen deterministischen und späteren Live-Prüfungen werden in README, Agentenübersicht und Research-Bericht getrennt nachgewiesen.

**Nachtrag 2026-12-30:** Die in den Consequences genannte Beibehaltung der KI-Pflichtansage ist durch [ADR-0010](0010-outbound-wartet-auf-erste-aeusserung.md) ersetzt. Provider, Modelle, Route, VAD, Tool-Calling, Handoff und Fach-Guards bleiben von diesem Nachtrag unberührt.
