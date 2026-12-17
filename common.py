"""Paths and settings shared by login.py and agent.py."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
HOME = Path.home() / ".p2-agent"      # private: login session and keys, outside the project folder
SECRETS = HOME / "secrets.json"
SESSION = HOME / "telegram"
STATE = HOME / "state.json"
LOG = HERE / "agent-log.txt"
CONFIG = json.loads((HERE / "config.json").read_text(encoding="utf-8"))
