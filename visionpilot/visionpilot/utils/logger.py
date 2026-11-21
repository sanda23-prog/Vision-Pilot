"""Appends timestamped events to logs/events.log."""
import os
from datetime import datetime

LOG_PATH = os.path.join("logs", "events.log")


def log_event(message):
    os.makedirs("logs", exist_ok=True)
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(f"{datetime.now():%Y-%m-%d %H:%M:%S}  {message}\n")
