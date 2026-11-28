from typing import List, Dict, Any
from evreplay.models import Event, ReplayState
from evreplay.log import EventLog


class ReplayEngine:
    def __init__(self, log: EventLog, reducer):
        self._log = log
        self._reducer = reducer

    def replay_to(self, offset: int) -> ReplayState:
        events = self._log.read_range(0, offset)
        state: Dict[str, Any] = {}
        applied: List[Event] = []
        for event in events:
            state = self._reducer(state, event)
            applied.append(event)
        return ReplayState(offset=offset, state=state, applied_events=applied)

    def step(self, state: ReplayState) -> ReplayState:
        next_offset = state.offset + 1
        event = self._log.read_at(next_offset)
        new_state = self._reducer(dict(state.state), event)
        return ReplayState(
            offset=next_offset,
            state=new_state,
            applied_events=list(state.applied_events) + [event],
        )

    def diff_runs(self, offset_a: int, offset_b: int) -> Dict[str, Any]:
        state_a = self.replay_to(offset_a).state
        state_b = self.replay_to(offset_b).state
        diff: Dict[str, Any] = {}
        all_keys = set(state_a.keys()) | set(state_b.keys())
        for key in all_keys:
            val_a = state_a.get(key)
            val_b = state_b.get(key)
            if val_a != val_b:
                diff[key] = {"at_a": val_a, "at_b": val_b}
        return diff

    def snapshot(self, state: ReplayState) -> Dict[str, Any]:
        return {
            "offset": state.offset,
            "state": state.state,
            "applied_events": [
                {
                    "offset": e.offset,
                    "event_type": e.event_type,
                    "payload": e.payload,
                    "timestamp": e.timestamp,
                }
                for e in state.applied_events
            ],
        }
