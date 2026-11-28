import argparse
import json
import sys
from evreplay.log import EventLog
from evreplay.engine import ReplayEngine
from evreplay.models import ReplayState
from evreplay.reducers import bank_account_reducer


def cmd_replay(args):
    log = EventLog(args.log_file)
    engine = ReplayEngine(log, bank_account_reducer)
    all_events = log.read_all()
    max_offset = max(e.offset for e in all_events) if all_events else 0
    target = args.to if args.to is not None else max_offset
    state = engine.replay_to(target)
    if args.format == "json":
        print(json.dumps(engine.snapshot(state), indent=2))
    else:
        print(f"State at offset {target}:")
        for k, v in state.state.items():
            print(f"  {k}: {v}")


def cmd_step(args):
    log = EventLog(args.log_file)
    engine = ReplayEngine(log, bank_account_reducer)
    if args.from_offset == 0:
        event = log.read_at(0)
        state_before = {}
        new_state = bank_account_reducer(state_before, event)
        result = ReplayState(0, new_state, [event])
    else:
        base_state = engine.replay_to(args.from_offset - 1)
        event = log.read_at(args.from_offset)
        result_state = bank_account_reducer(dict(base_state.state), event)
        result = ReplayState(offset=args.from_offset, state=result_state, applied_events=list(base_state.applied_events) + [event])
    print(f"Event at offset {args.from_offset}: type={event.event_type} payload={event.payload}")
    print("Resulting state:")
    for k, v in result.state.items():
        print(f"  {k}: {v}")


def cmd_diff(args):
    log = EventLog(args.log_file)
    engine = ReplayEngine(log, bank_account_reducer)
    diff = engine.diff_runs(args.offset_a, args.offset_b)
    if not diff:
        print("No differences between the two states.")
    else:
        print(f"Diff between offset {args.offset_a} and offset {args.offset_b}:")
        for key, change in diff.items():
            print(f"  {key}: {change['at_a']} -> {change['at_b']}")


def cmd_inspect(args):
    log = EventLog(args.log_file)
    events = log.read_all()
    print(f"{'Offset':>8}  {'Type':<20}  {'Timestamp'}")
    print(f"{'--------':>8}  {'--------------------':<20}  {'---------'}")
    for e in events:
        print(f"{e.offset:>8}  {e.event_type:<20}  {e.timestamp}")


def main():
    parser = argparse.ArgumentParser(description="Deterministic event-log replay debugger")
    subparsers = parser.add_subparsers(dest="command")

    replay_p = subparsers.add_parser("replay", help="Replay log and print final state")
    replay_p.add_argument("log_file", help="Path to JSONL event log")
    replay_p.add_argument("--to", type=int, default=None, help="Replay up to this offset")
    replay_p.add_argument("--format", choices=["text", "json"], default="text")

    step_p = subparsers.add_parser("step", help="Show event at offset and resulting state")
    step_p.add_argument("log_file", help="Path to JSONL event log")
    step_p.add_argument("--from", dest="from_offset", type=int, required=True)

    diff_p = subparsers.add_parser("diff", help="Diff states at two offsets")
    diff_p.add_argument("log_file", help="Path to JSONL event log")
    diff_p.add_argument("--offset-a", type=int, required=True)
    diff_p.add_argument("--offset-b", type=int, required=True)

    inspect_p = subparsers.add_parser("inspect", help="List all events")
    inspect_p.add_argument("log_file", help="Path to JSONL event log")

    args = parser.parse_args()
    if args.command == "replay":
        cmd_replay(args)
    elif args.command == "step":
        cmd_step(args)
    elif args.command == "diff":
        cmd_diff(args)
    elif args.command == "inspect":
        cmd_inspect(args)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
