import os
from evreplay.models import Event
from evreplay.log import EventLog
from evreplay.engine import ReplayEngine
from evreplay.reducers import bank_account_reducer

FIXTURES_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "fixtures")


def test_load_events():
    log = EventLog(os.path.join(FIXTURES_DIR, "sample.jsonl"))
    events = log.read_all()
    assert len(events) == 10
    assert events[0].offset == 0
    assert events[0].event_type == "deposit"
    assert events[9].offset == 9


def test_replay_to_offset():
    log = EventLog(os.path.join(FIXTURES_DIR, "sample.jsonl"))
    engine = ReplayEngine(log, bank_account_reducer)
    state = engine.replay_to(2)
    assert state.offset == 2
    assert state.state["balance"] == 1300
    assert len(state.applied_events) == 3


def test_step():
    log = EventLog(os.path.join(FIXTURES_DIR, "sample.jsonl"))
    engine = ReplayEngine(log, bank_account_reducer)
    s0 = engine.replay_to(0)
    assert s0.state["balance"] == 1000
    s1 = engine.step(s0)
    assert s1.offset == 1
    assert s1.state["balance"] == 800


def test_diff_runs():
    log = EventLog(os.path.join(FIXTURES_DIR, "sample.jsonl"))
    engine = ReplayEngine(log, bank_account_reducer)
    diff = engine.diff_runs(1, 3)
    assert "balance" in diff
    assert diff["balance"]["at_a"] == 800
    assert diff["balance"]["at_b"] == 1200


def test_reducer_deposit_directly():
    event = Event(0, "deposit", {"amount": 500}, "2024-01-01T00:00:00Z")
    state = bank_account_reducer({}, event)
    assert state["balance"] == 500
    assert state["status"] == "active"
    assert len(state["transactions"]) == 1
