---
status: accepted
---
# Zweistufige Terminbuchung: Proposal, dann Buchung

Entschieden: `propose_callback` schlägt einen Termin vor und vergibt eine **code-seitige Proposal-ID**; `book_callback` bucht nur mit gültiger, offener ID und nur für Zukunfts-Termine. Das Modell muss den Termin vor der Buchung ausdrücklich bestätigen lassen.

**Warum:** Eine einzelne „buche"-Funktion würde das Modell zur alleinigen Instanz für einen schwer umkehrbaren Abschluss machen. Die Zweistufigkeit macht die Bestätigung strukturell prüfbar (`unknown_proposal`, `already_booked`, `slot_in_past`) — genau die Fälle, die im Gespräch schiefgehen können, sind so deterministisch testbar.

**Consequences:** Tool-Vertrag, Tests und Szenarien bilden den Zwei-Schritt-Prozess gemeinsam ab; Änderungen daran betreffen `core.py`, `tools.py` und `scenarios.yaml` zusammen.
