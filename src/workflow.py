"""Confirmation boundary and privacy-preserving local event records."""

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from pydantic import ValidationError

from .profiles import Preferences
from .recommender import recommend_songs

ROOT = Path(__file__).resolve().parents[1]


class EventLog:
    """Only fixed event labels and booleans are persisted; never prompt/model text."""

    def __init__(self, path: Path | None = None):
        self.path = path
        self.write_failed = False

    def record(
        self,
        event: Literal["interpretation", "fallback", "confirmation", "validation", "ranking"],
        *,
        success: bool,
        corrected: bool = False,
    ) -> None:
        if self.path is None:
            return
        if event not in {"interpretation", "fallback", "confirmation", "validation", "ranking"}:
            raise ValueError("Unsupported event type")
        record = {"timestamp": datetime.now(timezone.utc).isoformat(), "event": event,
                  "success": bool(success), "corrected": bool(corrected)}
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(record) + "\n")
        except OSError:
            self.write_failed = True


def confirmed_recommendations(
    values: dict, songs: list[dict], *, confirmed: bool, k: int = 5,
    original: Preferences | None = None, events: EventLog | None = None,
) -> list[tuple[dict, float, str]]:
    events = events or EventLog()
    if confirmed is not True:
        events.record("confirmation", success=False)
        raise ValueError("Review and confirm your preferences before getting recommendations.")
    try:
        profile = Preferences.model_validate(values)
        if type(k) is not int or not 1 <= k <= 10:
            raise ValueError("Choose between 1 and 10 recommendations.")
    except (ValidationError, ValueError):
        events.record("validation", success=False)
        raise ValueError("Use supported genres and moods, values from 0 to 1, and tempo from 40 to 220 BPM.") from None
    events.record("validation", success=True)
    events.record("confirmation", success=True, corrected=original is not None and profile != original)
    result = recommend_songs(profile.scoring_values(), songs, k=k)
    events.record("ranking", success=True)
    return result
