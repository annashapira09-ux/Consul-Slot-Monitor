from __future__ import annotations

import json
from pathlib import Path
from config import SUBSCRIBERS_FILE

CONSULATES = {"uk", "ch"}


def _load() -> dict:
    path = Path(SUBSCRIBERS_FILE)
    if not path.exists():
        return {c: [] for c in CONSULATES}
    data = json.loads(path.read_text())
    for c in CONSULATES:
        data.setdefault(c, [])
    return data


def _save(data: dict) -> None:
    Path(SUBSCRIBERS_FILE).write_text(json.dumps(data, indent=2))


def subscribe(user_id: int, consulate: str) -> bool:
    if consulate not in CONSULATES:
        return False
    data = _load()
    if user_id in data[consulate]:
        return False
    data[consulate].append(user_id)
    _save(data)
    return True


def unsubscribe(user_id: int, consulate: str | None = None) -> int:
    data = _load()
    removed = 0
    targets = [consulate] if consulate else list(CONSULATES)
    for c in targets:
        if user_id in data.get(c, []):
            data[c].remove(user_id)
            removed += 1
    _save(data)
    return removed


def subscribers_for(consulate: str) -> list[int]:
    return _load().get(consulate, [])


def subscriptions_of(user_id: int) -> list[str]:
    data = _load()
    return [c for c in CONSULATES if user_id in data.get(c, [])]
