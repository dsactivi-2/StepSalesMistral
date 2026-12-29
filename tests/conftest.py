"""Root-conftest: macht src/ importierbar, OHNE LiveKit zu importieren.

So laufen die reinen Logik-Tests (tests/test_core.py) auch auf einer Maschine
ohne installiertes livekit-agents. Framework-Fixtures liegen in tests/agent/.
"""
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))
