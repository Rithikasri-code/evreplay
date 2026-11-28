import json
from typing import List
from evreplay.models import Event


class EventLog:
    def __init__(self, path: str):
        self._path = path
        self._events: List[Event] = []
        self._load()

    def _load(self):
        with open(self._path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                obj = json.loads(line)
                self._events.append(
                    Event(
                        offset=obj["offset"],
                        event_type=obj["event_type"],
                        payload=obj["payload"],
                        timestamp=obj["timestamp"],
                    )
                )

    def read_all(self) -> List[Event]:
        return list(self._events)

    def read_range(self, start: int, end: int) -> List[Event]:
        return [e for e in self._events if start <= e.offset <= end]

    def read_at(self, offset: int) -> Event:
        for e in self._events:
            if e.offset == offset:
                return e
        raise KeyError(f"No event at offset {offset}")
