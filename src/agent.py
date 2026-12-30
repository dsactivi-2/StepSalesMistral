"""CLI-Entrypoint für `lk agent dev` / `lk agent console` / `lk agent simulate`.

Die LiveKit-CLI sucht den Entrypoint standardmäßig u. a. unter src/agent.py
(Doku: "The default template assumes src/agent.py for Python projects").
Die eigentliche Verdrahtung (Session, GPTLiveModel, Agenten) liegt in
telesales/main.py — diese Datei ist nur der dünne Einstieg, damit die
Standard-Erkennung der CLI funktioniert. Alternativ geht auch der
explizite Aufruf: lk agent dev src/agent.py
"""
from livekit import agents

from telesales.main import server

if __name__ == "__main__":
    agents.cli.run_app(server)
