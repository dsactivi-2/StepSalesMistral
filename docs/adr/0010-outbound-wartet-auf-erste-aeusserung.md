---
status: accepted
---
# Outbound wartet auf die erste Äußerung ohne automatische KI-Pflichtansage

**Datum:** 2026-12-30

**Kontext:** PR #20 / Issue #18

**Ersetzt ausschließlich:** die bisherige Pflichtansagen- und Autostart-Regel aus ADR-0004 und ADR-0009. Alle übrigen Entscheidungen dieser ADRs bleiben gültig.

## Kontext

Der Qualifier begann bisher über `on_enter` mit `session.generate_reply()` und sollte eine wörtliche KI-Pflichtansage sprechen. Review-Threads zu Stopwunsch, Unterbrechung und Auflegen zeigten widersprüchliche Anforderungen an diese Prompt-Regel. Der Owner hat entschieden, die automatische Pflichtansage zu entfernen und den Outbound-Einstieg umzudrehen: Die angerufene Person soll zuerst sprechen.

## Entscheidung

1. `QualifierAgent` und `QualifierAgentBs` erzeugen in `on_enter` keinen Reply mehr. Sie warten auf eine erste Äußerung wie „Hallo“, „Guten Tag“ oder „Dobar dan“.
2. Erst nach dieser Äußerung begrüßt der Qualifier kurz und nennt Name und Anlass des Anrufs. Es gibt keine automatische KI-Pflichtansage und keine `AI_DISCLOSURE`-/`QUALIFIER_ON_ENTER`-Konstante mehr.
3. Wird direkt nach Mensch oder KI gefragt, antworten beide Sprachvarianten weiterhin wahrheitsgemäß und kurz, dass sie ein KI-Assistent und kein Mensch sind.
4. Der Qualifier→Sales-Handoff bleibt fachlich unverändert. Er wird durch eine Äußerung des Angerufenen ausgelöst; die Verkaufsübergabe ist daher kein unangefragter Gesprächsbeginn. Die Formulierung „nicht erneut als KI“ wird aus beiden Übergabe-Texten entfernt, weil keine frühere KI-Ansage mehr vorausgesetzt wird.

## Warum

Die Owner-Entscheidung beseitigt den Widerspruch zwischen Stopwunsch und einer auf einen späteren Turn verschobenen Pflichtansage. Das Warteverhalten wird durch den fehlenden `generate_reply()`-Aufruf im Code und zusätzlich durch die Voice-Instructions festgelegt, nicht nur durch einen Prompt erbeten.

## Consequences

- Die bisherigen Disclosure-/Barge-in-Szenarien werden durch `wait_for_first_utterance` und `ai_identity_on_request` ersetzt.
- Deterministische Tests verhindern einen Qualifier-Autostart und das Wiederauftauchen der alten Pflichtansagen-Texte.
- Eine gesprochene KI-Kennzeichnung zu Gesprächsbeginn ist nach dieser Entscheidung **nicht mehr vorgesehen**. Die rechtliche und vertragliche Zulässigkeit für die jeweiligen Zielländer ist gesondert mit dem Auftraggeber zu klären; dieser ADR ist keine Rechtsprüfung.
- Echte Audio-Gespräche, die Pause vor der ersten Nutzeräußerung und die bosnische Sprachqualität sind weiterhin gesondert zu verifizieren.

## Verifikationsgrenze

LiveKit-Docs und das installierte SDK 1.9.7 bestätigen, dass ein Agent ohne `generate_reply()` in `on_enter` auf den Nutzer wartet. Deterministische Tests und YAML-Parsing ersetzen keine Audio-Abnahme.
