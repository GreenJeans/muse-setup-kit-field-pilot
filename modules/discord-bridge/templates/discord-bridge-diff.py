#!/usr/bin/env python3
"""Watch detector for the Discord bridge (field/discord-bridge).

Rendered at install: BRIDGE_CMD is the command that runs the bridge
where it lives — directly when the bridge is on this machine, or
through whatever shell route reaches the bridge host. The detector
calls the bridge's `poll`, which returns only new messages; an empty
list stays silent. Errors stay silent too, except a run of
consecutive failures wakes the agent, because a watch that cannot
run is itself the news.

A dry run (HATCH_HOOK_DRY_RUN=1) calls the bridge's `me` instead of
`poll`, so a test never consumes the watermark, and never writes
state.

Prints exactly one HOOK_DECISION:{json} line for the .sh wrapper.
"""

import json
import os
import shlex
import subprocess
import sys

BRIDGE_CMD = os.environ.get("DISCORD_BRIDGE_CMD", "<RENDER: bridge command>")
STATE = os.path.expanduser("~/hooks/state/discord-bridge-diff.json")
DRY = os.environ.get("HATCH_HOOK_DRY_RUN") == "1"
FAIL_WAKE_THRESHOLD = 3


def decide(decision, reason, payload):
    print("HOOK_DECISION:" + json.dumps(
        {"decision": decision, "reason": reason, "payload": payload}))
    sys.exit(0)


def load_state():
    try:
        with open(STATE, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:
        return {"consecutive_failures": 0}


def save_state(state):
    if DRY:
        return
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    tmp = STATE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(state, fh)
    os.replace(tmp, STATE)


def run_bridge(*args):
    proc = subprocess.run(
        shlex.split(BRIDGE_CMD) + list(args),
        capture_output=True, text=True, timeout=100,
    )
    return proc.returncode, proc.stdout.strip(), proc.stderr.strip()


def fail(state, why):
    state["consecutive_failures"] = state.get("consecutive_failures", 0) + 1
    save_state(state)
    n = state["consecutive_failures"]
    # Failure is news once, then on a widening cadence: wake at the
    # threshold, again an hour later, then every ~2.5 hours (at a
    # 5-minute poll). Waking on every poll forever is spam.
    if n == FAIL_WAKE_THRESHOLD or n == 15 or (n > 15 and (n - 15) % 30 == 0):
        decide("wake", "discord bridge failing repeatedly",
               {"failures": n, "last_error": why})
    decide("silent", "bridge error, staying silent",
           {"failures": n, "last_error": why})


def main():
    state = load_state()
    if DRY:
        code, out, err = run_bridge("me")
        ok = code == 0 and '"status": 200' in out
        decide("silent", "dry run, bridge me check",
               {"ok": ok, "stderr": err[:200]})
    code, out, err = run_bridge("poll")
    if code != 0:
        fail(state, (out or err)[:300])
    try:
        msgs = json.loads(out)
    except Exception:
        fail(state, "unparseable bridge output: " + out[:200])
    if isinstance(msgs, dict) and "error" in msgs:
        fail(state, json.dumps(msgs)[:300])
    state["consecutive_failures"] = 0
    save_state(state)
    if not msgs:
        decide("silent", "no new discord messages", {"count": 0})
    decide("wake", f"{len(msgs)} new discord message(s)",
           {"messages": msgs})


if __name__ == "__main__":
    main()
