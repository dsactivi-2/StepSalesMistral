# Modulare Agenten: Plugins, Skills und domänenübergreifende Architektur

**Stand:** 2026-12-29

**Aktualisiert:** 2026-12-30 – die Modellplanung für B ist durch ADR-0009 ersetzt; siehe Nachtrag am Ende.

**Auftrag:** (1) Plugins, Skills, Integrationen und Frameworks für modularen Agentenbau recherchieren; (2) Nutzen und Grenzen modularer Architekturen in anderen Agentenbereichen bewerten.

## 1. Vorgehen und Beweislage

Zwei parallele Recherche-Agenten wurden beauftragt:

- **`plugin-scout`**: Plugins, Skills, Integrationen und Frameworks mit Primärquellen.
- **`domain-review`**: Modularität in Workflow-/Work-, UI-/Voice-, Coding-/Recherche-, Multi-Agenten- sowie Enterprise-/Backoffice-Agenten.

Der Parent-Prozess hat zentrale Aussagen zusätzlich gegen offizielle Seiten geprüft. Im Bericht wird unterschieden zwischen:

- **Primärquelle:** offizielle Doku, offizielle Repositories, Standards oder Originalschriften.
- **Agentenbeleg:** vom jeweiligen Recherche-Agenten gelesener Code oder von ihm geprüfte Quelle; nicht jede Einzelheit wurde vom Parent erneut gelesen.
- **Architekturbewertung:** eigene Ableitung, keine zitierte Tatsache.

Es wurden keine Pakete installiert, keine Framework-Tests ausgeführt, keine Credentials verwendet und keine kostenpflichtigen Dienste aufgerufen. Außer diesem Bericht und dem Eintrag in der Dokumentations-Landkarte wurden keine Projektdateien verändert.

## 2. Management Summary

1. **Ein fertiges „Modular-Agent“-Plugin oder ein fertiger Skill für den gesamten Agentenbau wurde nicht belastbar verifiziert.** Gefunden wurden Frameworks, Provider-Plugins, Integrationen und Systeme zum Erstellen eigener Skills.
2. **Echte ausführbare Plugin-Ökosysteme** wurden bei **LiveKit**, **Google ADK** und **n8n** bestätigt. **Vibe** bietet echte Skills und Plugin-Pakete für die **Entwicklungsarbeit**, nicht für die Laufzeit des Telefonagenten.
3. **LangGraph, OpenAI Agents SDK, CrewAI und Microsoft Agent Framework** sind primär Frameworks mit wiederverwendbaren Patterns oder Packages. Sie sollten nicht als fertige Plugin-Lösung für dieses Projekt dargestellt werden.
4. **Modularität ist vor allem im Code wertvoll:** kleine Interfaces, klare Implementation, echte Adapter an Seams, hohe Locality und gute Testbarkeit. Zusätzliche LLM-Agenten oder Handoffs sind nur bei einem messbaren Bedarf sinnvoll.
5. **A (`StepSales_v2`)**: zentrale Orchestrierung und autoritativen State bewusst behalten, aber in Code-Module mit engen Interfaces zerlegen. Die Integrationsränder besitzen laut Review-Agenten bereits echte Produktions-/Test-Adapter.
6. **B (`StepSalesMistral`)**: nicht weiter zerlegen. Vorhandene Seams mit echten Produktions-Adaptern unterlegen und den Handoff in Simulationen auf Kontextverlust prüfen.
7. **Kein großer Repository-Merge.** Weitere Arbeiten nur als kleine, verhaltenserhaltende PRs nach Scope-Klärung, Charakterisierungstests und Review.

**Nachtrag 2026-12-29 – Modellplanung A/B:** A ist gemäß ADR-0039 und lokalem Code bereits auf `openai/gpt-live-1.2` direkt über OpenAI mit globalem Endpunkt/USA. Für **A und B** ist `openai/gpt-live-1.2` direkt über OpenAI als Zielplanung festgehalten. **B bleibt im Ist-Zustand bei `openai/gpt-live-1.1` über LiveKit Inference; die Planung ist keine Migration** und ändert ADR-0001, Code oder `.env` nicht. Details: [Best-Practice-Recherche](livekit-best-practice-architektur.md) und [ADR-0008](../adr/0008-gpt-live-1-2-direkt-openai-planung.md).

## 3. Plugins, Skills und Frameworks

### 3.1 Begriffe sauber trennen

| Begriff | Was darunter zu verstehen ist | Bedeutung für dieses Projekt |
|---|---|---|
| **Skill** | Wiederverwendbares Instruktionspaket, typischerweise ein Verzeichnis mit `SKILL.md`; optional Scripts, References und Assets. | Hilft beim Entwickeln, Prüfen und Wiederholen von Arbeitsabläufen. Ein Skill ist nicht automatisch ein Runtime-Modul des Voice-Agenten. |
| **Plugin / Integration** | Ausführbarer Code, der über eine definierte Schnittstelle in ein Framework oder eine Plattform eingebunden wird. | Kann Provider, Tools, Callbacks oder Workflow-Knoten bereitstellen. Herkunft, Version, Rechte und Supply Chain müssen geprüft werden. |
| **Framework-Pattern** | Von einem Framework bereitgestellte Struktur wie Agent, Handoff, Graph, Task, Tool oder Workflow. | Nützlich als Bauprinzip, aber kein installierbares Fertigergebnis und kein Beweis für ein Plugin-Ökosystem. |

Die Vibe-Doku beschreibt Skills als **reusable instruction sets** und Plugins als Pakete aus Skills, MCP-Servern, Knowledge, Subagents und Hooks.[Q7][Q8] Der Agent-Skills-Standard definiert ein Verzeichnis mit mindestens einer `SKILL.md` sowie optionalen Scripts, References und Assets.[Q10][Q11]

### 3.2 Kandidatenübersicht

| Kandidat | Verifizierte Artefakte und modulare Ansatzpunkte | Eignung für A/B | Wichtige Grenzen und Quellen |
|---|---|---|---|
| **LiveKit Agents** | Agents, Handoffs, Tasks/Workflows, Function Tools, typisierter Session-State, austauschbare Modell-Provider; echte Open-Source-Provider-Plugins; Simulationen für ganze Gespräche. | **B: sehr hoch**, weil die vorhandene LiveKit-Struktur direkt passt. **A:** ebenfalls passend, sofern das bestehende Laufzeitmodell erhalten bleibt. | Provider-Plugins sind nicht automatisch Architektur-Plugins. Handoffs benötigen Kontext- und Latenzprüfung. [Q1][Q2][Q3][Q4][Q5][Q6] |
| **Mistral Vibe Skills/Plugins** | `SKILL.md`, Agent-Plugins-Manifest, MCP-Server, Hooks, Subagents, Knowledge und Connectors; eigene Prompts, Modelle, Tools und Approvals für Agenten. | **Für A und B als Entwicklungs-Modularität sehr hoch**: wiederholbare Änderungs-, Review- und Simulationsabläufe. **Nicht als Runtime des Voice-Agenten.** | Skills sind Instruktionen, keine ausführbaren Fachmodule. Plugin-Reife und installierbare Drittpakete wurden nicht vollständig verifiziert. [Q7][Q8][Q9] |
| **Google ADK** | Agenten als Ausführungseinheiten, Workflows zur Orchestrierung von Agenten und Code-Tasks, graph-basierte Workflows; echte `BasePlugin`-Plugins mit Lifecycle-Callbacks und Registrierung am `Runner`/`App`. | **A:** Option für einen textbasierten Zweit-Stack. **B:** kein Ersatz für den vorhandenen LiveKit-Voice-Stack ohne zwingenden Grund. | Sprachversionen und Doku-Stand unterscheiden sich; Voice/Telefonie ist nicht der Fokus. Vor Adoption Versionsstand und Migrationspfad prüfen. [Q12][Q13][Q14] |
| **LangGraph** | Graph aus Shared State, Nodes und Edges; Subgraphs als Nodes mit Input-/Output-Schemas; Persistence und Prebuilt-Multi-Agent-Packages laut Agentenrecherche. | **A:** Option bei ausdrücklichem Graph-Bedarf. **B:** als Ersatz-Orchestrator derzeit zu aufwendig; ein LiveKit-LLM-Adapter wäre nur ein zu prüfender Kopplungs-Seam. | anderes State-/Persistence-Modell, zusätzliche Komplexität und Paketpflege. Kein verifiziertes zentrales Plugin-Registry. [Q15][Q16] |
| **OpenAI Agents SDK** | Handoffs, Agents-as-Tools, Input-/Output-/Tool-Guardrails, Sessions und Tracing. | **A:** schlanke Alternative bei festeingestelltem OpenAI-Stack. **B:** kein passender Ersatz für GPT-Live via LiveKit Inference. | OpenAI-Zentrierung; Sessions sind Conversation History, nicht automatisch fachlicher State. Handoffs geben Kontrolle nicht automatisch zurück. [Q17][Q18] |
| **Microsoft Agent Framework** | Explizite, inspizierbare Workflow-Pfade für Code, Agenten, State, Events und Human Input; Graph-APIs und Checkpoints. | **A:** Option im .NET/Azure-Umfeld. **B:** derzeit nicht runtime-passend. | Reifegrad, Guardrails und State-Details sind vor einer Adoption zu prüfen. Das ältere AutoGen-Repository ist archiviert und read-only.[Q19][Q20] |
| **CrewAI** | Agenten mit Role/Goal/Tools/Memory/Delegation; Crews und strukturierte, event-driven Flows mit State Management. | **A:** mögliche Multi-Agent-Option. **B:** kein Voice-Ersatz und derzeit kein klarer Mehrwert. | Prompt-/Rollenzentrierung kann Code-Guards verdrängen. Test-CLI, Flow-State und Lizenzdetails sind vor Verwendung zu prüfen. [Q21][Q22] |
| **n8n** | AI-Agent-Node mit Chat-Modell und Tools, AI Agent Tool für Agent-auf-Agent-Aufrufe, Sub-Workflows und installierbare Community Nodes. | **A und B:** sinnvoll als Integrations-/Orchestrierungsschicht um CRM, Mail, Termine und Backoffice. **Nicht als Echtzeit-Voice-Kern.** | Community Nodes besitzen Supply-Chain-Risiken; Lizenz und Node-Rechte prüfen. Visuelle Workflows ersetzen keine codeeigenen Guards. [Q23][Q24][Q25][Q26] |

### 3.3 Priorisierte Shortlist für den vorliegenden Kontext

1. **LiveKit Agents weiterhin als Runtime-Grundlage.** Es ist die einzige Shortlist-Option mit direkter Passung zu Voice, Handoffs, Tools, State, Provider-Plugins und Ganzgesprächs-Simulationen.[Q1][Q2][Q3][Q4][Q5]
2. **Vibe Skills/Plugins für die Entwicklungsorganisation.** Damit lassen sich wiederkehrende Architektur-, Review-, Migrations- und Simulationsabläufe als eigene Skills oder Plugins paketieren.[Q7][Q8][Q9]
3. **Google ADK nur bei einem ausdrücklich gewünschten Zweit-Stack.** Das echte Plugin-System ist interessant, rechtfertigt aber keinen unmotivierten Runtime-Wechsel.[Q12][Q13][Q14]
4. **LangGraph nur bei einem nachgewiesenen Graph-/Persistence-Bedarf.** Subgraph-Interfaces sind nützlich, aber State-Modell und Betriebsaufwand passen nicht automatisch zum vorhandenen Session-State.[Q15][Q16]
5. **n8n als Integrationsschicht, nicht als Agenten-Kern.** Sub-Workflows und Tools können A/B entlasten; Community Nodes benötigen eine gesonderte Supply-Chain-Prüfung.[Q23][Q24][Q25]

**Nicht ohne neuen Produktgrund wechseln:** OpenAI Agents SDK, CrewAI oder Microsoft Agent Framework. Ein Framework-Wechsel ist keine Modularisierungsmaßnahme und löst weder State-Konsistenz noch Handoff-Kontextverlust automatisch.

### 3.4 Was nicht als gesichert gilt

- Ein zentraler, kuratierter Marketplace mit fertigen **„modularen Agentenbau“-Skills** wurde nicht verifiziert. Suchtreffer zu Registries und Skill-Zahlen wurden nicht als Beweis übernommen.
- LiveKit-Provider-Plugins sind vor allem Modell-/Provider-Integrationen, nicht fertige Telesales- oder Architekturpakete.[Q3][Q4]
- Versionsstände, Lizenzdetails und der genaue Umfang einzelner Integrationskataloge müssen vor einer Installation erneut gegen die dann aktuelle Primärquelle geprüft werden.
- Die im Agentenbericht genannten Details zu TaskGroups, Guardrail-Limits, CrewAI-Test-Providern und einzelnen ADK-Sprachversionen sind **offene Prüfpunkte**, keine ungeprüften Fakten für eine Entscheidung.

## 4. Modularität in anderen Agentenbereichen

### 4.1 Bereichsmatrix

| Bereich | Wo Modularität Nutzen stiftet | Hauptrisiken und Kosten | Wann ein einzelner Agent besser ist | Empfohlene Seam und Messgrößen |
|---|---|---|---|---|
| **Workflow-/Work-Agenten** | Deterministische Schritt-Module mit typisiertem Vertrags-JSON, Retries, Timeouts, Idempotenz und austauschbaren Zielssystem-Adaptern. | Over-Orchestrierung, verteiltes Debugging, Doppelausführungen ohne Idempotenz; jeder zusätzliche LLM-Schritt erhöht Latenz und Fehlermodi. | Kurzer linearer Prozess, wenige Zielsysteme, ein LLM-Call plus wenige Tools, keine zweite Adaptervariante. | Orchestrator ownt Ablauf und State; Schritt-Interface mit Input, Output, Fehlermodi und Idempotenz-Schlüssel. Messen: LLM-Calls pro Ablauf, p95-Dauer, Duplikate, Vertrags-Testabdeckung. |
| **UI-/Voice-Agenten** | Kleine Instructions und Tool-Sets pro natürlicher Gesprächsphase; unterschiedliche Rechte; Phasen-Tests und Persona-Trennung. | Handoff-Latenz, Kontextverlust, Wiederholungsfragen, State-Divergenz und schwereres Debugging. | Wenige Tools/Rechte, kurze Gespräche oder wenn der Folge-Agent fast den gesamten Kontext benötigt. | Ein autoritatives State-Modul; Phasen-Interface aus Instructions + Tool-Set + Lifecycle. Messen: p50/p95-Antwortlatenz, Prompt-Tokens, Tool-Anzahl, Wiederholungsfragen nach Handoff, Simulations-Passrate. |
| **Coding-/Recherche-Agenten** | Parallelisierung unabhängiger Aufgaben, Kontext-Isolation, Spezialisierung und wiederverwendbare Tool-Module. | Token-Kosten, Zerlegungsfehler, verteilte Läufe, Shell-/Code-Ausführung und Quellenrisiken. | Eng umrissene sequenzielle Aufgabe, abhängige Teilschritte oder fehlende Eval-Möglichkeit. | Orchestrator + Worker mit `Task → typisiertes Ergebnis mit Quellen`; Tool-Adapter mit Allowlist und Test-Fakes. Messen: Kosten pro Aufgabe, Eval-Erfolgsrate, p95-Laufzeit, Quellenquote, Sandbox-Verletzungen. |
| **Multi-Agenten-Systeme** | Fachliche Spezialisierung, Rechte-Trennung und parallele Bearbeitung. | Kontextverlust, ungeklärte State-Ownership, Misalignment, Terminierungsfehler, Kosten und wachsende Angriffsfläche. | Eine Domäne/ein Gespräch, geteilte Tools und Rechte, keine zusammenfassbare Übergabegrenze oder noch fehlende Observability. | Router/Supervisor mit Routing-Vertrag; Worker mit engem Task/Ergebnis-Interface; genau ein State-Owner. Messen: Fehler nach Handoff, Trace-Vollständigkeit, State-Konflikte, Kosten und End-to-End-Evals. |
| **Enterprise-/Backoffice-Agenten** | Viele Zielsysteme hinter stabilen Adapter-Interfaces; Policy, Audit, Identity und Test-Fakes zentral. | Prompt Injection über Fachdaten, Schreibrechte, veraltete Lesesichten, Doppelschreiben und PII in Traces. | Wenige Integrationen, linearer Prozess, geringe Autonomie oder Compliance-Anforderung an deterministischen Code. | Integrations-Adapter, Policy-Modul, System of Record, Audit/Redaction und Least Privilege. Messen: freigegebene irreversible Aktionen, Idempotenz-Verletzungen, PII in Logs, Audit-Vollständigkeit und Aufwand neuer Integrationen. |

### 4.2 Was die Primärquellen zu Handoffs und Multi-Agenten belegen

- **LiveKit** nennt getrennte Agenten als sinnvoll bei unterschiedlichen Rollen, Modell-Spezialisierung, unterschiedlichen Permissions und spezialisierten Gesprächsphasen. Gleichzeitig verlangt es explizite Kontextübergabe und Context Preservation/Summarization.[Q1]
- **LiveKit Workflows** nennt als Split-Signale unter anderem Instruction Bloat, konfligierende Tool-Zugriffe und mehrstufige Datensammlung. Jedes zusätzliche Pattern über einem einzelnen Agenten erhöht Komplexität, Latenz oder Kontextverwaltung.[Q2]
- **Anthropic** unterscheidet vordefinierte Workflows von stärker modellgesteuerten Agenten und empfiehlt, mit der einfachsten ausreichenden Lösung zu beginnen.[Q27]
- **LangChain** verlangt bei Handoffs eine ausdrückliche Context-Filterung und lässt dabei bewusst steuern, welcher Verlauf der empfangende Agent sieht.[Q29]
- **Gemini Live bei LiveKit** ist ein konkreter Warnfall: Ein Handoff mit anderen Instructions, Tools oder Chat Context startet eine **neue Session ohne die frühere Conversation**. Informationen müssen deshalb in die neuen Instructions übernommen werden.[Q6]
- **OpenAI Agents SDK** unterscheidet Agents-as-Tools und Handoffs mit eigenen Tradeoffs. Ein Handoff gibt die Kontrolle nicht automatisch an den vorherigen Agenten zurück.[Q17]
- **n8n** kann vor einer Tool-Ausführung auf menschliche Freigabe warten und zwischen Approve und Deny unterscheiden; das ist besonders für irreversible Aktionen relevant.[Q26]
- **Anthropic** berichtet in einem internen Research-Eval **90,2 % bessere Ergebnisse** für ein Multi-Agenten-Setup, gleichzeitig etwa **15× mehr Tokens als Chats** und einen durch Token-Nutzung erklärten Varianzanteil von **80 %**. Das ist ein konkreter Fallbefund, kein allgemeingültiger Business Case.[Q28]
- Die **MAST-Studie** analysiert **150 Traces** und identifiziert **14 Fehlermodi in drei Kategorien**: Systemdesign, Inter-Agent-Misalignment sowie Task-Verifikation/Termination. Sie stützt die Forderung nach explizitem Design und Verifikation, beweist aber nicht, dass jedes Multi-Agenten-System scheitert.[Q30]

### 4.3 Gemeinsame Entscheidungsregel

**Architekturbewertung:** Ein Modul oder Agent wird erst geteilt, wenn mindestens eines der folgenden Signale vorliegt:

1. An der Seam existieren **zwei echte Adapter** oder ein zweiter ist konkret beauftragt, beispielsweise Produktion und Fake.
2. Es gibt eine **natürliche Prozess- oder Gesprächsgrenze**, an der der Kontext tatsächlich zusammenfassbar ist.
3. Ein **messbares Problem** existiert: Instruction Bloat, konfligierende Tool-Rechte, Multi-Turn-Sammlung mit Backtracking oder ein Latenz-/Qualitätsproblem.

Ohne diese Signale bleibt der **einzelne Agent mit zentraler Orchestrierung und tiefen Code-Modulen** der Default. Eine Seam nur für mögliche zukünftige Austauschbarkeit einzuführen, ist Overengineering.

## 5. Konsequenzen für A und B

### 5.1 A = `StepSales_v2`

**Codebasis des Review-Agenten:** `/Users/activi/StepSales_v2`. Diese Dateien wurden vom Parent nicht erneut gelesen; die folgenden Nachweise sind daher als **Agentenbeleg** gekennzeichnet.

| Befund | Vom Review-Agenten gelesene Stellen | Architekturbewertung |
|---|---|---|
| Produktions- und Test-Client nutzen dasselbe `call()`-Interface | `agent/src/stepsales_agent/n8n_client.py:56,98`; `agent/src/stepsales_agent/web_test.py:131,152`; Verwendung in `main.py:633-635,691` | Hier existiert bereits eine echte Seam mit Produktions- und Fake-Adapter. Nicht noch eine zusätzliche Abstraktion darüber legen. |
| Zentrale Outbound-/Inbound-Orchestrierung | `agent/src/stepsales_agent/main.py:350-358,361,384-388,583,859,434,1023` | Zentralisierung kann Locality für Exit-Routen und State schaffen. Zerlegung nur in Code-Module, nicht automatisch in LLM-Agenten. |
| `CallState` und `SalesAgent` sind direkt verdrahtet | `agent/src/stepsales_agent/sales_agent.py:125,167-175,199-226`; `main.py:463,632,690-694` | Ein autoritatives State-Objekt beibehalten. Tool-Guards können bei weiterem Wachstum als eigenes Code-Modul mit Vertrags-Tests herausgelöst werden. |
| Webhook-Vertrag mit Idempotenz und SPOF-Konsequenz | `docs/adr/0005-agent-tools-ueber-einen-n8n-webhook.md:12,16`; `n8n_client.py:5-7,111-113` | Idempotenz, Timeouts, `unclear`-Semantik und Fallbacks sind Teil des Interface und dürfen bei Refaktorierungen nicht verloren gehen. |
| Simulationen und End-Hook vorhanden | `agent/simulations/webtest.yaml`, `daten-komplett.yaml`; `main.py:387`; `web_test.py:308` | Vor Refaktorierungen als Verhaltenssicherung nutzen und um Exit-/Kontextfälle ergänzen. |

**Empfehlung für A:**

- **Zentrale Orchestrierung, `CallState` und zentrale Exit-Route grundsätzlich behalten.**
- `main.py` nur in benannte **Code-Module** mit engen Interfaces zerlegen, beispielsweise Dial/AMD, Inbound-Zuordnung, Session-Wiring, Reporting und Tracing.
- **Keine zusätzlichen LLM-Agenten oder Handoffs** ohne messbares Split-Signal. Ein Handoff würde State-Divergenz und Kontextverlust riskieren.
- Bestehende Produktions-/Fake-Adapter und deren Interface unverändert lassen; neue Integrationen nur mit Produktions- **und** Test-Adapter einführen.
- Guards im Code belassen und Tracing um Tool-/Handoff-Events ergänzen, bevor weitere Modulgrenzen entstehen.

Das ist mit der bisherigen Empfehlung **„A als Funktionsbasis schrittweise refaktorieren“ vereinbar**, solange damit ein verhaltenserhaltender Umbau in Code-Module gemeint ist – nicht ein Rewrite oder Multi-Agenten-Umbau.

### 5.2 B = `StepSalesMistral`

Die Struktur wurde zusätzlich direkt im aktuellen Checkout geprüft: `core.py`, `state.py`, `tools.py`, `agents.py`, `prompts.py`/`prompts_bs.py`, `i18n.py` und die kleine `main.py`.

**Empfehlung für B:**

1. **Nicht weiter zerlegen.** Für die aktuelle Größe ist die vorhandene Aufteilung angemessen; zusätzliche Guard-, Booking- oder Service-Module wären derzeit Overengineering.
2. **Vorhandene Seams mit echten Produktions-Adaptern unterlegen.** `CRM_STUB` und `PACKAGES` durch produktive Adapter mit identischem Vertrags-JSON ersetzen, während Fakes und Tools unverändert bleiben.
3. **Handoff-Kontextverlust messen.** Deutsche und bosnische Simulationen sollen nach dem Handoff gezielt bereits gesammelte Fakten abfragen und Wiederholungsfragen zählen. `exclude_instructions=True` allein beweist keinen vollständigen Faktentransfer.
4. **Bosnische Duplikation prüfen.** Agentenklassen und Tool-Wrapper nur vereinheitlichen, wenn das verwendete SDK sprachspezifische Beschreibungen pro Session sicher unterstützt.
5. **Beim produktiven Wachstum Idempotenz und Fehler-Semantik als eigene ADR-Entscheidung festlegen.** Das A-Muster aus authentifiziertem Webhook, Idempotenz-Schlüsseln und `unclear` ist eine Option, kein automatischer Kopierbefehl.

## 6. Gemeinsame Empfehlung zum Vorgehen

**Kein großer Repository-Merge und keine 1:1-Übernahme aller 25 bisherigen Vergleichskategorien.**

Empfohlen wird eine verhaltenserhaltende Reihenfolge:

1. **Scope und aktuellen Remote-/Post-Merge-Stand verifizieren.** Outbound/Inbound, Sprachen, Modelle und reale Mensch-Übergabe festlegen.
2. **Charakterisierungstests an vorhandenen Interfaces schreiben.** Observable Outcomes prüfen, nicht interne Implementation-Details.
3. **Fachkern und State hinter kleinen Interfaces vertiefen.** Pro Fachregel genau einen autoritativen Ort zwischen Python und n8n festlegen.
4. **Adapter nur an echten Seams einführen.** Produktions- und Test-Adapter müssen wirklich variieren; bestehende A-Adapter schrittweise weiterverwenden.
5. **Handoff und optionalen Scope produktseitig entscheiden.** Keine Agent-Splits aus architektonischer Kosmetik.
6. **Erst danach kleine PRs mit Review und grüner CI.** Vor jeder Ausführung den aktuellen Remote-Stand erneut prüfen.

## 7. Offene Prüfpunkte und Grenzen

- **A-Code:** Die detaillierten A-Nachweise stammen vom `domain-review`-Agenten aus `/Users/activi/StepSales_v2`; der Parent hat diese Dateien nicht unabhängig erneut gelesen.
- **Aktueller Remote-Stand:** Frühere Berichte über bereits erfolgte Merges wurden in dieser Recherche nicht erneut gegen GitHub verifiziert. Vor jeder Merge-Ausführung ist ein neuer Ist-Stand erforderlich.
- **Framework-Details:** Versionen, Lizenzen, Sprach-Support, Test-Provider und Migrationsstände einzelner Frameworks sind nicht vollständig verifiziert.
- **Marktplatz/Registry:** Ein kuratierter Marktplatz für fertige modulare Agentenbau-Skills wurde nicht bestätigt. Registry-Treffer und Skill-Zahlen sind keine Qualitäts- oder Sicherheitsprüfung.
- **Recht und Security:** OWASP-, NIST-, AI-Act- und Durable-Execution-Verweise aus dem Agentenbericht wurden nicht vollständig im Original geprüft. Dieser Bericht ist keine Rechts- oder Security-Freigabe.
- **Ausführung:** Es wurden keine Frameworks installiert, keine Produktivsysteme aufgerufen und keine Agenten- oder Simulationstests ausgeführt.

## 8. Primärquellen

### LiveKit

- **[Q1]** Agents and Handoffs: https://docs.livekit.io/agents/logic/agents-handoffs/
- **[Q2]** Workflows: https://docs.livekit.io/agents/logic/workflows/
- **[Q3]** Models Overview: https://docs.livekit.io/agents/models/
- **[Q4]** Offizielle Plugin-Packages: https://github.com/livekit/agents/tree/main/livekit-plugins
- **[Q5]** Agent Simulations: https://docs.livekit.io/testing/simulations/
- **[Q6]** Gemini Live API: https://docs.livekit.io/agents/models/realtime/gemini/

### Vibe und Agent Skills

- **[Q7]** Vibe Skills: https://docs.mistral.ai/vibe/code/cli/skills
- **[Q8]** Vibe Plugins: https://docs.mistral.ai/vibe/code/cli/plugins
- **[Q9]** Vibe Agents: https://docs.mistral.ai/vibe/code/cli/agents
- **[Q10]** Agent-Skills-Specification: https://agentskills.io/specification
- **[Q11]** Agent-Skills-Repository: https://github.com/agentskills/agentskills

### ADK, LangGraph und OpenAI

- **[Q12]** Google ADK Agents: https://google.github.io/adk-docs/agents/
- **[Q13]** Google ADK Workflows: https://google.github.io/adk-docs/workflows/
- **[Q14]** Google ADK Plugins: https://google.github.io/adk-docs/plugins/
- **[Q15]** LangGraph Graph API: https://docs.langchain.com/oss/python/langgraph/graph-api
- **[Q16]** LangGraph Subgraphs: https://docs.langchain.com/oss/python/langgraph/use-subgraphs.md
- **[Q17]** OpenAI Agent Orchestration: https://openai.github.io/openai-agents-python/multi_agent/
- **[Q18]** OpenAI Guardrails: https://openai.github.io/openai-agents-python/guardrails/
- **[Q29]** LangChain Handoffs: https://docs.langchain.com/oss/python/langchain/multi-agent/handoffs

### Microsoft, CrewAI und n8n

- **[Q19]** Microsoft Agent Framework Workflow Concepts: https://learn.microsoft.com/en-us/agent-framework/concepts/workflows/
- **[Q20]** Microsoft AutoGen Repository: https://github.com/microsoft/autogen
- **[Q21]** CrewAI Flows: https://docs.crewai.com/v1.15.56/en/concepts/flows.md
- **[Q22]** CrewAI Agents: https://docs.crewai.com/v1.15.56/en/concepts/agents.md
- **[Q23]** n8n AI Agent Node: https://docs.n8n.io/integrations/builtin/cluster-nodes/root-nodes/n8n-nodes-langchain.agent/
- **[Q24]** n8n AI Agent Tool Node: https://docs.n8n.io/integrations/builtin/cluster-nodes/sub-nodes/n8n-nodes-langchain.toolaiagent/
- **[Q25]** n8n Community Nodes: https://docs.n8n.io/integrations/community-nodes/
- **[Q26]** n8n Human-in-the-Loop for Tools: https://docs.n8n.io/advanced-ai/human-in-the-loop-tools/

### Architektur- und Forschungsquellen

- **[Q27]** Anthropic – Building Effective Agents: https://www.anthropic.com/engineering/building-effective-agents
- **[Q28]** Anthropic – Multi-Agent Research System: https://www.anthropic.com/research/multi-agent-research-system
- **[Q30]** Cetin et al. – Why Do Multi-Agent LLM Systems Fail? (MAST): https://arxiv.org/abs/2503.13657

## Nachtrag 2026-12-30 – Modellentscheidung #18

Die Modellplanung vom 2026-12-29 ist für **B – StepSalesMistral** durch [ADR-0009](../adr/0009-gpt-live-1-2-direkt-openai-global.md) ersetzt: direkter OpenAI-Zugang über den **globalen** Endpunkt, `gpt-live-1.2` mit Backend `gpt-6-luna`, separate BS-Variablen mit Fallback und zunächst unveränderter Handoff. Phase 1 wurde lokal umgesetzt; echte OpenAI-Calls, Audio-Abnahme und Deployment stehen weiterhin aus. Die vollständige OpenAI-Residency-Tabelle listet 1.2 inzwischen für US und EU. Die übrigen Architekturbefunde dieses Berichts bleiben unverändert. Details: [Aktuelle Modellrecherche](gpt-live-1-2-direct-openai-migration.md).
