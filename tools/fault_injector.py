"""Seeded fault injection for the fake tools. Off unless FAULT_RATE > 0.

Env vars:
  FAULT_RATE       0..1, share of tool calls that get a fault (default 0 = off)
  FAULT_TYPE       error | empty | malformed | timeout   (default error)
  FAULT_SEED       integer seed (default 12345)
  FAULT_TIMEOUT_S  seconds a 'timeout' fault sleeps (default 10)
  FAULT_LOG        optional path of a .jsonl file that records every fault
"""
import functools
import json
import os
import random
import time

_rng = None
_calls = 0
_events = []


def get_events():
    return list(_events)


def inject_faults(tool_fn):
    name = tool_fn.__name__

    @functools.wraps(tool_fn)
    def wrapper(*args, **kwargs):
        global _rng, _calls
        rate = float(os.environ.get("FAULT_RATE", "0") or 0)
        if rate <= 0:
            return tool_fn(*args, **kwargs)
        if _rng is None:
            _rng = random.Random(int(os.environ.get("FAULT_SEED", "12345")))
        _calls += 1
        if _rng.random() >= rate:
            return tool_fn(*args, **kwargs)

        ftype = os.environ.get("FAULT_TYPE", "error")
        event = {"call": _calls, "tool": name, "type": ftype, "args": str(args)[:80]}
        _events.append(event)
        path = os.environ.get("FAULT_LOG")
        if path:
            with open(path, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(event) + "\n")

        if ftype == "empty":
            return ""
        if ftype == "malformed":
            out = tool_fn(*args, **kwargs)
            return out[: max(1, len(out) // 2)]
        if ftype == "timeout":
            time.sleep(float(os.environ.get("FAULT_TIMEOUT_S", "10")))
            return "Error: tool timed out"
        return "Error: tool temporarily unavailable"

    return wrapper