---
status: accepted
---
# Zwei Agenten mit Handoff statt ein Monolith

Entschieden: `QualifierAgent` (Begrüßung mit KI-Ansage, Sperrlisten-Check, Qualifizierung) übergibt bei Interesse per Handoff-Tool an `SalesAgent` (Pitch, Einwände, Abschluss). Jeder Agent trägt nur seine eigenen Tools und Instructions; der Handoff gibt den Verlauf ohne alte Instructions mit (`chat_ctx.copy(exclude_instructions=True)`), Fakten wandern als `LeadState`-Zusammenfassung mit.

**Warum:** Ein Monolith sammelt alle Tools und Regeln in einem Prompt — das macht ihn langsam und unzuverlässig. Qualifizierung → Verkauf ist eine natürliche Gesprächsgrenze, an der der Kontext kurz zusammengefasst werden kann.

**Consequences:** Der Qualifier hat bewusst **keine Katalog-Werkzeuge**; Preisfragen in der Qualifizierung sind Interesse-Signale und lösen den Handoff aus — nicht eine vorgetäuschte Katalog-Prüfung (dieser Fehler wurde von einem Turn-Test aufgedeckt und in den Phasen-Datenregeln in `prompts.py` korrigiert).

**Nachtrag 2026-12-30:** Die hier genannte Begrüßung mit KI-Ansage ist durch [ADR-0010](0010-outbound-wartet-auf-erste-aeusserung.md) ersetzt. Der Qualifier wartet jetzt auf die erste Äußerung des Angerufenen; die Handoff-Architektur bleibt unverändert.
