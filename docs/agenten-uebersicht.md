# Agentenübersicht und persönliche Bewertung

Verbindliche Übersicht aller Agentenklassen in **StepSalesMistral**. Projektversion: **0.1.0**; historische erste Fassung: **`2f0ed93`** (Merge von PR #15), aktueller Migrationsstand: **`a1096c3` + #18 Blocker-Fixes**. Erstellt am **30.12.2026** im Issue [#17](https://github.com/dsactivi-2/StepSalesMistral/issues/17); Modellmigration in [#18](https://github.com/dsactivi-2/StepSalesMistral/issues/18).

Die Update-Pflicht bei jedem Agenten-PR steht in [AGENTS.md](../AGENTS.md). Diese Datei ist die einzige autoritative Tabelle; `AGENTS.md` und `README.md` verweisen nur hierher.

## 1. Agenten-Inhaltsverzeichnis

| Agent | Version / Code-Stand | Sprache / Dispatch | Modelle und Stimme (Ist-Defaults) | Erstellt | Erster belegter Test | Letzter belegter Test | Finale Benotung | Kurzbeschreibung |
|---|---|---|---|---|---|---|---|---|
| [QualifierAgent](../src/telesales/agents.py#L67) | `0.1.0`<br>`a1096c3` + #18 Blocker-Fixes | Deutsch<br>`stellenanzeigen-telesales` | `openai/gpt-live-1.2` (direkt, global)<br>`gpt-6-luna`<br>Stimme `marin` | 29.12.2026<br>[`b7a7ac7`](https://github.com/dsactivi-2/StepSalesMistral/commit/b7a7ac7f3692e0b446a784df6d64b1ae8313e055) | 29.12.2026, 04:55:45 UTC<br>[CI 52452415947](https://github.com/dsactivi-2/StepSalesMistral/actions/runs/52452415947) · **success** | 30.12.2026, 13:35:01 UTC<br>lokal PR #20 · **84 passed** | **Offen – noch nicht bewertet** | Outbound-Einstieg als Lena: wartet auf die erste Äußerung, Firma und DNC prüfen, Lead qualifizieren, bei Interesse an Sales übergeben. |
| [SalesAgent](../src/telesales/agents.py#L32) | `0.1.0`<br>`a1096c3` + #18 Blocker-Fixes | Deutsch<br>`stellenanzeigen-telesales` | `openai/gpt-live-1.2` (direkt, global)<br>`gpt-6-luna`<br>Stimme `marin` | 29.12.2026<br>[`b7a7ac7`](https://github.com/dsactivi-2/StepSalesMistral/commit/b7a7ac7f3692e0b446a784df6d64b1ae8313e055) | 29.12.2026, 04:55:45 UTC<br>[CI 52452415947](https://github.com/dsactivi-2/StepSalesMistral/actions/runs/52452415947) · **success** | 30.12.2026, 13:35:01 UTC<br>lokal PR #20 · **84 passed** | **Offen – noch nicht bewertet** | Deutsches Verkaufsgespräch: Katalog und Preise, Einwände, Termine buchen/stornieren, Angebote und Outcome. |
| [QualifierAgentBs](../src/telesales/agents.py#L126) | `0.1.0`<br>`a1096c3` + #18 Blocker-Fixes | Bosnisch<br>`stellenanzeigen-telesales-bs` | `openai/gpt-live-1.2` (direkt, global)<br>`gpt-6-luna`<br>Stimme `marin` | 29.12.2026<br>[`06eacd2`](https://github.com/dsactivi-2/StepSalesMistral/commit/06eacd244dd385149b99c33815fae3063518217b) | 29.12.2026, 11:30:35 UTC<br>[CI 52511165217](https://github.com/dsactivi-2/StepSalesMistral/actions/runs/52511165217) · **success** | 30.12.2026, 13:35:01 UTC<br>lokal PR #20 · **84 passed** | **Offen – noch nicht bewertet** | Bosnischer Einstieg: wartet auf die erste Äußerung, Firmen-/DNC-Prüfung, Qualifizierung und Handoff an Sales BS. |
| [SalesAgentBs](../src/telesales/agents.py#L109) | `0.1.0`<br>`a1096c3` + #18 Blocker-Fixes | Bosnisch<br>`stellenanzeigen-telesales-bs` | `openai/gpt-live-1.2` (direkt, global)<br>`gpt-6-luna`<br>Stimme `marin` | 29.12.2026<br>[`06eacd2`](https://github.com/dsactivi-2/StepSalesMistral/commit/06eacd244dd385149b99c33815fae3063518217b) | 29.12.2026, 11:30:35 UTC<br>[CI 52511165217](https://github.com/dsactivi-2/StepSalesMistral/actions/runs/52511165217) · **success** | 30.12.2026, 13:35:01 UTC<br>lokal PR #20 · **84 passed** | **Offen – noch nicht bewertet** | Bosnisches Verkaufsgespräch mit Paketberatung, Einwänden, Terminbuchung/-storno, Angebot und Outcome. |

**Versionslesart:** `0.1.0` ist die [Projektversion](../pyproject.toml#L3); die Agentenklassen haben keine eigenen semantischen Versionsnummern. `a1096c3` ist die GitHub-Basis dieser Blocker-Fixes; #18 bezeichnet den PR-Branch, nicht eine zusätzliche Agentenversion.

**Aktueller Review-Stand:** Die Start-Änderung ist in [`07d3cc4`](https://github.com/dsactivi-2/StepSalesMistral/commit/07d3cc46638d6eb24d411aa27a85f9190c23f708), die CI-Doku in `b7bb4da` gepusht. Qualifier DE/BS warten nach [ADR-0010](adr/0010-outbound-wartet-auf-erste-aeusserung.md) auf die erste Äußerung und sprechen keine automatische KI-Pflichtansage mehr. Der Sales-Handoff setzt nicht mehr voraus, dass zuvor eine KI-Ansage erfolgt ist. Deployment der Review-Fixes ist nicht erfolgt.

**Modelllesart:** Die Tabelle zeigt die [Ist-Defaults aus `models.py`](../src/telesales/models.py#L16-L19): direkter OpenAI-Zugang mit globalem Endpunkt, extern `openai/gpt-live-1.2` und am Plugin `gpt-live-1.2`, Backend `gpt-6-luna`. BS verwendet eigene Modellvariablen mit Fallback auf die gemeinsamen Werte. Umgebungsvariablen können die Defaults überschreiben. Entscheidung: [ADR-0009](adr/0009-gpt-live-1-2-direkt-openai-global.md). Für den bisherigen PR-Head `a1096c3` sind Deployment und Workerstart belegt; echte OpenAI-Gespräche und die Audio-Abnahme sind weiterhin **nicht verifiziert**. Die Blocker-Fixes und der aktuelle Review-Fix auf diesem Branch sind noch nicht deployed.

## 2. Bedeutung und Grenzen der Testdaten

- Alle Uhrzeiten sind **UTC** und bezeichnen den Start des jeweiligen Testschritts. „Erstellt“ bezeichnet den Commit, der die Klasse eingeführt hat; spätere Fixes überschreiben dieses Datum nicht.
- „Erster belegter Test“ ist der früheste abrufbare CI-Lauf nach dem Erstellungscommit, in dem der Schritt **Logik-Tests** tatsächlich ausgeführt wurde. Setup-Abbrüche ohne Testexecution zählen nicht. Das beweist nicht, dass es vorher keine lokalen Tests gab.
- Der früheste DE-Workflow [CI 52452338620](https://github.com/dsactivi-2/StepSalesMistral/actions/runs/52452338620) scheiterte bereits in **Set up job** (04:55:06–04:55:07 UTC), bevor Tests liefen. Der erste tatsächliche DE-Testschritt lief am **29.12.2026 von 04:55:45 bis 04:55:46 UTC** in [CI 52452415947](https://github.com/dsactivi-2/StepSalesMistral/actions/runs/52452415947) · **success**.
- Der erste BS-Testschritt lief am **29.12.2026 von 11:30:35 bis 11:30:37 UTC**. Der letzte gemeinsame CI-Testschritt auf der Docs-Basis `e515fd9` lief am **30.12.2026 von 01:51:27 bis 01:51:32 UTC** in [CI 52657938921](https://github.com/dsactivi-2/StepSalesMistral/actions/runs/52657938921) · **success**.
- Der aktuelle CI-Umfang ist `uv run pytest tests/test_core.py tests/test_prompts.py tests/test_models.py tests/agent/test_transfer_guard.py -q` plus Ruff. Historische Läufe können einen anderen Umfang gehabt haben; der verlinkte Lauf ist maßgeblich.
- Aktueller lokaler #18-Lauf mit Start am **30.12.2026, 05:09:03 UTC**: derselbe deterministische Umfang plus Ruff → **79 passed in 0.39s** und `All checks passed!`. Die vier neuen Prompt-Regressionstests waren vor den jeweiligen Fixes nachweisbar rot (zuerst **2 failed**, in zwei Follow-ups je **1 failed**) und danach grün. `uv python find --show-version` und `uv run python --version` meldeten **3.13.13**. Dummy-Key und gemockte VAD, keine Netzwerk- oder Modell-Calls. Beide Scenario-YAML-Dateien (**10 DE / 7 BS**) und der Workflow wurden zusätzlich geparst; die neuen `interruption_disclosure`- und `interruption_disclosure_stop`-Szenarien einschließlich Wiederaufnahme wurden **nicht ausgeführt**.
- Aktueller lokaler PR-#20-Review-Lauf mit Start am **30.12.2026, 13:12:18 UTC**: deterministischer Umfang plus Ruff → **82 passed in 0.31s** und `All checks passed!`; Python **3.13.13**. Enthalten sind neue Regressionstests für fehlenden Qualifier-Autostart, entfernte Pflichtansagen-Texte und wahrheitsgemäße direkte KI-Auskunft. Beide Scenario-YAML-Dateien (**10 DE / 7 BS**) und der Workflow wurden geparst. Die neuen `wait_for_first_utterance`- und `ai_identity_on_request`-Szenarien sowie LLM-Turn-Tests, Audio-Simulationen und echte OpenAI-Calls wurden **nicht ausgeführt**.
- Aktuellster CI-Nachweis für Commit `07d3cc4`: Logik-Tests mit Start am **30.12.2026, 13:20:30 UTC** in [CI 52758476296](https://github.com/dsactivi-2/StepSalesMistral/actions/runs/52758476296) → **82 passed in 1.97s**, Ruff `All checks passed!`. Der parallele [CI 52758467052](https://github.com/dsactivi-2/StepSalesMistral/actions/runs/52758467052) startete die Logik-Tests um **13:20:26 UTC** und ebenfalls mit **82 passed in 2.08s** erfolgreich. Der externe Mac-Status meldet **11 Prüfungen bestanden** mit der bekannten Lücke `uv.lock: pillow 13.0.0`. Graphify Review 5 meldete anschließend sechs P2-Befunde; vier neue Threads wurden einzeln triagiert.
- Lokaler Graphify-Follow-up mit Start am **30.12.2026, 13:35:01 UTC**: **84 passed in 0.36s** und Ruff `All checks passed!`. Der valide Befund zur Sales-Formulierung „nicht erneut als KI“ ist in DE/BS mit zwei Regressionstests behoben. Drei weitere neue Befunde verlangen die automatische Begrüßung oder KI-Pflichtansage entgegen der Owner-Entscheidung in ADR-0010 und werden nicht als Codefehler übernommen. Turn-Tests, Audio-Simulationen und echte OpenAI-Calls wurden nicht ausgeführt.
- **Nicht durch diesen CI-Nachweis abgedeckt:** die LLM-abhängigen Turn-Tests `tests/agent/test_agent_turns.py` und `tests/agent/test_agent_bs.py`, Audio-Simulationen, echte Telefonie und die bosnische Hörqualität. Ein grüner CI-Lauf ist daher keine finale Qualitätsnote.

## 3. Persönlicher Fragenkatalog – 10 Fragen, je 1–5 Sterne

Dieser Katalog ist für die **persönliche Bewertung durch den Nutzer** vorgesehen. Coding-Agenten tragen nur die vom Nutzer vergebenen Werte ein und vergeben keine eigenen Sterne.

| Sterne | Bedeutung |
|---:|---|
| 1 | Unzureichend – zentrale Anforderungen sind nicht erfüllt. |
| 2 | Mangelhaft – erhebliche fachliche oder technische Lücken. |
| 3 | Brauchbar – funktioniert, hat aber sichtbare Lücken. |
| 4 | Gut – solide Umsetzung mit kleinen Lücken. |
| 5 | Sehr gut – überzeugend umgesetzt und durch Nachweise gestützt. |

### Die zehn Bewertungsfragen

1. Sind Rollen, Instructions und Tools des Agenten klar und modular voneinander getrennt?
2. Führt der Agent kurze, natürliche und zielgerichtete Gespräche?
3. Ist die Sprachqualität einschließlich Ton, Verständlichkeit, Warteverhalten und direkter KI-Auskunft angemessen?
4. Bleibt der Agent bei Firmen-, Paket-, Preis- und Terminfakten nachweisbar korrekt?
5. Arbeiten Tools und Code-Guards zuverlässig, insbesondere bei DNC, Validierung und State?
6. Erhält der Handoff von Qualifier zu Sales den Kontext ohne Wiederholungen oder Faktenverlust?
7. Sind Terminvorschlag, Buchung, Storno und Angebotsversand sicher und nachvollziehbar?
8. Reagiert der Agent bei Toolfehlern, unbekannten Firmen, DNC und Menschenwunsch korrekt?
9. Ist das Verhalten durch Regressionstests, Turn-Tests und Szenarien ausreichend abgesichert?
10. Sind Wartbarkeit, Dokumentation, Beobachtbarkeit und Betriebsnachweise auf einem guten Stand?

### Ausfüllmatrix

Ersetze jedes `—` durch eine ganze Zahl von **1 bis 5**. Bewerte jeden Agenten unabhängig.

| Nr. | QualifierAgent DE | SalesAgent DE | QualifierAgentBs | SalesAgentBs |
|---:|---:|---:|---:|---:|
| 1 | — | — | — | — |
| 2 | — | — | — | — |
| 3 | — | — | — | — |
| 4 | — | — | — | — |
| 5 | — | — | — | — |
| 6 | — | — | — | — |
| 7 | — | — | — | — |
| 8 | — | — | — | — |
| 9 | — | — | — | — |
| 10 | — | — | — | — |
| **Summe (max. 50)** | — | — | — | — |
| **Durchschnitt (Summe ÷ 10)** | — | — | — | — |
| **Prozent (Summe ÷ 50 × 100)** | — | — | — | — |
| **Finale Benotung** | — | — | — | — |

**Berechnung:** Durchschnitt = Summe ÷ 10; Prozent = Summe ÷ 50 × 100. Beispiel: 40 von 50 Sternen ergeben **4,0 von 5 Sternen = 80 %**. Nach dem Ausfüllen wird das Ergebnis auch in der Spalte **Finale Benotung** der Tabelle in Abschnitt 1 eingetragen.

## 4. Verbindliche Pflege

Bei jedem PR, der Agenten, Prompts, Tools, Modelle, Sprachen oder deren Tests ändert, ist diese Datei gemäß [AGENTS.md](../AGENTS.md) zu aktualisieren: Stammdaten und Code-Stand pflegen, bei neuen Agenten das Erstellungsdatum aus dem Einführungscommit belegen, den ersten belegten Test nur einmal setzen und den letzten belegten Test mit Datum, Ergebnis und Nachweis aktualisieren. Nicht ausgeführte Prüfungen und nicht vergebene Bewertungen bleiben ausdrücklich offen.

Vor jedem **Push** prüft der Coding-Agent Repo/Remote, Branch, Commit und das ausdrücklich freigegebene Ziel. Vor jedem **Deploy** kommen Zielplattform, LiveKit-Projekt, Agent/Deployment und Web-Test-/Produktiv-Modus hinzu. Diese Regeln betreffen nur Coding-Agenten; sie ändern weder Voice-Agent-Code noch Dispatch-Namen.
