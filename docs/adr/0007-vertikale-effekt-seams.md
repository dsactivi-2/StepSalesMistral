---
status: proposed
---
# Vertikale Effekt-Seams und messbare Handoff-Grenzen

**Nachtrag 2026-12-30:** Die in den Consequences genannte Modellplanung ist durch [ADR-0009](0009-gpt-live-1-2-direkt-openai-global.md) ersetzt; ADR-0001 ist dadurch nicht mehr der aktuelle Provider-ADR. Der übrige Vorschlag zu Effekt-Seams und Handoff-Messung bleibt unverändert.

Kontext: B ist ein schlanker, deterministisch testbarer Prototyp mit begründeten Qualifier-/Sales-Agenten, aber lokalen Stubs statt nachgewiesener externer Buchungs-, Versand- und Transfer-Effekte. **Vorschlag:** die bestehende Modul- und Agentenstruktur vorerst behalten, keinen Repository-Großmerge und keine horizontale `interfaces/live/fake`-Schicht einführen. Externe Effekte werden erst mit konkretem Provider **pro Seam vertikal** als Interface + Live-Implementation + Fake + Contract-Tests gebaut; DE/BS-Handoff-Kontext und Latenz werden vor weiteren Struktureingriffen gemessen. Review, Approval, Receipt, Idempotenz, Outcome und Close erhalten code-eigene Nachweise.

**Warum:** Die vorhandene Phasengrenze ist durch unterschiedliche Instructions/Tool-Rechte und einen Code-Guard gedeckt. Zugleich würden vorweggenommene Adapter und weitere Agenten Komplexität ohne zweite reale Implementation erzeugen. Die kritische Produktivlücke ist nicht zu wenig Modularität, sondern die fehlende Unterscheidung zwischen lokalen Stub-Erfolgen und committed externen Effekten.

**Considered Options:** Single-Agent mit dynamischen Tools, weitere Agenten/Tasks/TaskGroup, horizontale Adapterschicht, OpenAI Agents SDK als Runtime sowie Großmerge/25 Module — derzeit nicht empfohlen; nur bei gemessenem Split-Signal, konkretem Live-Gegenüber oder eigenständigem Produktgrund neu bewerten.

**Consequences:** ADR-0001–0006 bleiben bestehen. ADR-0003 wird dadurch nicht still revidiert: Proposal + Book reicht für einen produktiven externen Effekt nicht als vollständiger Review-/Approval-/Receipt-Nachweis; eine spätere Umsetzung muss das separat prüfen und gegebenenfalls einen eigenen ADR-Vorschlag machen. ADR-0004 bleibt bis zur DE/BS-Messung maßgeblich. Dieser ADR ändert keinen Code und löst keine Effekte aus. Die getrennte Modellplanung **A = Ist/Plan 1.2 direkt über OpenAI; B = Ist 1.1 über LiveKit Inference, Plan 1.2 direkt über OpenAI, nicht migriert** ist in [ADR-0008](0008-gpt-live-1-2-direkt-openai-planung.md) festgehalten und verändert diesen ADR nicht. Details, Quellen und offene Punkte: [Research-Bericht](../research/livekit-best-practice-architektur.md).
