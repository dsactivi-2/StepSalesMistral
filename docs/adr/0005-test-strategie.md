---
status: accepted
---
# Test-Strategie: drei Ebenen mit unterschiedlichen Kosten und Aussagekraft

Entschieden: (1) `tests/test_core.py` — reine Logik-Tests ohne Framework und ohne LLM; (2) `tests/agent/` — Turn-Tests gegen die echten Agenten-Klassen mit einem **Pipeline-LLM** im Text-Modus; (3) `scenarios.yaml` — Ganzgesprächs-Simulationen mit simuliertem Anrufer und Judge.

**Warum:** Die Ebenen haben verschiedene Kosten und Aussagekraft. Ebene 1 läuft überall, ohne Credentials und ohne Kosten, bei jedem Commit. Ebene 2 prüft Tool-Aufrufe, Handoffs und Antwort-Inhalte, braucht aber Credentials und verursacht LLM-Kosten. Ebene 3 deckt emergentes Gesprächsverhalten über mehrere Turns ab, ist am teuersten und läuft vor Releases (Ablauf: Skill `simulationen-laufen-lassen`).

**Consequences:** Die Turn-Tests prüfen bewusst **nicht** das GPT-Live-Audio-Verhalten (Split-Instructions, Full-Duplex, Barge-in) — das ist Aufgabe von Audio-Simulationen. Assertions in Ebene 2 müssen reihenfolge-unabhängig sein (Helfer `last_assistant_message()`), weil nach einer Antwort noch Tool-Calls folgen können; ein starrer Zugriff wie `expect[-1]` erzeugt falsche Fehlschläge.
