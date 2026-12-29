---
status: accepted
---
# Sprachvarianten als eigene Worker statt zweiter Agent im selben Prozess

Kontext: Der Agent soll zusätzlich auf Bosnisch existieren (de + bs). Entschieden: Jede Sprache läuft als **eigener Worker/Deployment** mit `TELESALES_LANGUAGE` und eigenem Dispatch-Namen (`stellenanzeigen-telesales` bzw. `stellenanzeigen-telesales-bs`), statt zwei Agenten in einem Prozess zu registrieren.

**Warum:** Der installierte SDK (livekit-agents 1.9.7) erlaubt nur **eine** `rtc_session`-Registrierung pro AgentServer – zwei Decorators im selben Prozess scheitern zur Laufzeit („The AgentServer currently only supports registering only one rtc_session", verifiziert). Die LiveKit-Docs (/agents/server/agent-dispatch/) empfehlen zudem **explizites Dispatch über `agent_name`** („allows multiple agents within a single project"). Pro Worker ist die Sprache eine Start-Umgebungsvariable und wird als expliziter Parameter durchgereicht – keine globalen Sprach-Variablen, damit sich die Varianten nicht vermischen. `core.py` und `LeadState` bleiben sprachneutral gemeinsam genutzt.

**Considered Options:** Zwei `rtc_session`-Registrierungen in einem Prozess — verworfen (SDK-Limit, zur Laufzeit verifiziert). Sprachwahl pro Raum über Room-Metadata in einer einzigen Registrierung — nicht verworfen, aber auf später verschoben (würde Dispatch-Metadata-Plumbing erfordern; für zwei klar getrennte Varianten ist Worker-pro-Sprache einfacher zu betreiben, zu testen und zu hören).

**Consequences:** Zwei Worker/Deployments zu betreiben (lokal zwei Terminals, Cloud zwei Deployments mit eigener Env); neue Sprache = Textmodul (`prompts_<lang>.py`) + Klassen-Mapping in `main.py` + Env-Doku; Dispatch-Regeln und `lk agent console` wählen über den Dispatch-Namen. Simulationen müssen das CLI-Projekt an das `.env`-Projekt angleichen (`--subdomain` aus der `LIVEKIT_URL`), sonst läuft der Lauf im falschen Projekt.
