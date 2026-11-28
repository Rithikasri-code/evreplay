from dataclasses import dataclass, field
from typing import List, Dict, Any


@dataclass
class Event:
    offset: int
    event_type: str
    payload: Dict[str, Any]
    timestamp: str


@dataclass
class ReplayState:
    offset: int
    state: Dict[str, Any]
    applied_events: List[Event]
