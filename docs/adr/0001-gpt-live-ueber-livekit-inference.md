---
status: accepted
---
# GPT-Live über LiveKit Inference mit DuplexModel und geteilten Instructions

Kontext: Der Agent soll das Full-Duplex-Sprachmodell GPT-Live nutzen. Entschieden: Zugriff über **LiveKit Inference** (`inference.DuplexModel`) statt über das OpenAI-Plugin mit eigenem API-Key; Default-Modell `openai/gpt-live-1.1`, weil `openai/gpt-live-1` laut Docs deprecated ist (Abschaltung 2027-06-01). Modell, Stimme und Backend-Modell sind über `.env` konfigurierbar (`TELESALES_MODEL`, `TELESALES_VOICE`, `TELESALES_BACKEND_MODEL`).

**Warum:** Abrechnung und Credentials laufen über das vorhandene LiveKit-Cloud-Konto — kein weiterer Provider-Account und kein zusätzlicher Key in jeder Umgebung; ein Modellwechsel ist eine `.env`-Änderung. GPT-Live ist nur als `DuplexModel` nutzbar (nicht als String-Descriptor) und hat **zwei getrennte Instruction-Sets**: Das Voice-Modell bekommt die Agenten-Instructions, das Backend-Modell (Reasoning und Tool-Calls) bekommt `BACKEND_INSTRUCTIONS` aus `responses_options`. Prompt-Änderungen müssen deshalb beide Schichten bedenken.

**Considered Options:** OpenAI-Plugin direkt (eigener OpenAI-Key, eigene Abrechnung) — verworfen, weil Inference weniger Credentials und einfachere Modellwechsel bietet. Klassische STT-LLM-TTS-Pipeline — verworfen, weil ausdrücklich GPT-Live (Full-Duplex) gewünscht war.

**Consequences:** Turn-Tests laufen mit einem Pipeline-LLM (ADR-0005), nicht mit GPT-Live; das Audio-Verhalten wird über Simulationen geprüft.
