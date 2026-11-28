# evreplay

Deterministic event-log replay debugger, state stepping, and transition diffing engine.

## Overview

evreplay replays append-only event streams against pure reducer functions. When production state divergences occur, evreplay enables engineers to step through state mutations event-by-event, jump to arbitrary offsets, snapshot intermediate states, and calculate structural diffs between two execution points.

## Features

- Append-only JSON Lines event stream loader
- Pure reducer contract: `(state, event) -> next_state`
- Step-by-step state machine execution with snapshotting
- Structural state diffing between arbitrary stream offsets
- CLI for inspection, offset jumping, stepping, and diffing

## Installation

```bash
pip install -r requirements.txt
pip install -e .
```

## Usage

Replay entire log to compute final state:

```bash
python -m evreplay.cli replay fixtures/sample.jsonl
```

Replay up to a specific offset:

```bash
python -m evreplay.cli replay fixtures/sample.jsonl --to 4
```

Inspect transition at a specific offset:

```bash
python -m evreplay.cli step fixtures/sample.jsonl --from 2
```

Diff state between two offsets:

```bash
python -m evreplay.cli diff fixtures/sample.jsonl --offset-a 1 --offset-b 3
```

List all events in stream:

```bash
python -m evreplay.cli inspect fixtures/sample.jsonl
```

## Event Schema

JSON Lines format where each record specifies offset, event_type, payload, and ISO timestamp:

```json
{"offset": 0, "event_type": "deposit", "payload": {"amount": 1000}, "timestamp": "2024-01-01T10:00:00Z"}
```

## Custom Reducers

```python
from evreplay.models import Event

def custom_reducer(state: dict, event: Event) -> dict:
    next_state = dict(state)
    if event.event_type == "credit":
        next_state["balance"] = next_state.get("balance", 0) + event.payload["val"]
    return next_state
```

## Architecture

- `evreplay.models`: Event and ReplayState dataclasses
- `evreplay.log`: Append-only event stream reader and indexer
- `evreplay.engine`: ReplayEngine with replay_to, step, diff_runs, and snapshot
- `evreplay.reducers`: Example banking domain state transition reducer
- `evreplay.cli`: CLI subcommands replay, step, diff, inspect

## Testing

```bash
python -m pytest tests/
```

## License

MIT
