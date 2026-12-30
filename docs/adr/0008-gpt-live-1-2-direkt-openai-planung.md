---
status: superseded by ADR-0009
---
# GPT-Live 1.2 direkt über OpenAI als Zielplanung für A und B

**Ist-/Plan-Trennung (Owner-bestätigt am 2026-12-29):**

| Variante | Ist-Zustand | Planungs-Zustand |
|---|---|---|
| **A – StepSales_v2** | `openai/gpt-live-1.2` direkt über OpenAI mit eigenem Key; ADR-0039 und lokaler Code belegen den globalen Endpunkt und Gesprächsaudio in den USA | `openai/gpt-live-1.2` direkt über OpenAI beibehalten |
| **B – StepSalesMistral** | `openai/gpt-live-1.1` über LiveKit Inference (`inference.DuplexModel`) | `openai/gpt-live-1.2` direkt über OpenAI **als Plan festgehalten, nicht migriert** |

**Entscheidungsvorschlag:** Für beide Varianten ist GPT-Live 1.2 direkt über die OpenAI-API das Zielbild, nicht LiveKit Inference. Diese Feststellung ist ausschließlich eine **Planungs- und Dokumentationsentscheidung**. Sie löst keinen Merge, kein Upgrade, keine Migration, keine Übernahme, keine Einrichtung und keine Code-, `.env`- oder Deployment-Änderung aus.

**Warum:** A besitzt mit ADR-0039 bereits eine akzeptierte Entscheidung für 1.2 direkt über OpenAI. B soll dasselbe Modell und denselben direkten Provider-Weg als Zielplanung erhalten, ohne den bisherigen Ist-Zustand nachträglich umzuschreiben. Die Trennung verhindert, dass eine Zielplanung als bereits laufende Migration gelesen wird.

**Consequences:** ADR-0001 bleibt als B-Ist-Entscheidung für 1.1 über LiveKit Inference bestehen und wird nicht still revidiert. A’s ADR-0039 bleibt maßgeblich; dessen lokaler Belegstand ist HEAD `f38bf7e`, dessen Branch zum Lesezeitpunkt 21 Commits hinter dem Remote war. Es gab keinen Live-Call und keine Remote-Aktualisierung. Vor einer späteren B-Migration sind ein eigener akzeptierter ADR sowie SDK-/Plugin-Kompatibilität, OpenAI-Key/Secrets, Fallback, Tests und die dann aktuelle Datenresidenz-/DSGVO-Prüfung erforderlich. ADR-0039 dokumentierte für A am 2026-12-21 den globalen Endpunkt/USA und die damalige fehlende EU-Datenresidenz von 1.2; die aktuelle Eignung wird nicht vermutet, sondern vor einer Migration erneut geprüft. Details: [Research-Bericht](../research/livekit-best-practice-architektur.md).

**Status-Nachtrag 2026-12-30:** Die Planung ist durch [ADR-0009](0009-gpt-live-1-2-direkt-openai-global.md) präzisiert und ersetzt: für B wurde der direkte **globale** OpenAI-Endpunkt, separate BS-Modellvariablen mit Fallback und zunächst unveränderter Handoff bestätigt (Issue #18). Die zwischenzeitlich vollständig abgerufene OpenAI-Residency-Tabelle listet `gpt-live-1.2` inzwischen für US und EU; die frühere EU-Aussage ist damit als historischer Stand zu lesen. Details: [Aktuelle Modellrecherche](../research/gpt-live-1-2-direct-openai-migration.md).
