#!/usr/bin/env python3
"""Discord bridge — field/discord-bridge module tool.

Runs on an always-on host the agent can reach (the adopter's own
machine, a home server, a small VM). It calls Discord's REST API as a
bot user and holds the per-channel watermarks the polling watch
compares against. Zero dependencies beyond Python 3.9+.

Configuration, all through the environment:
  DISCORD_TOKEN_FILE   path to the file holding the bot token
                       (default: ~/.discord-bot-token). The file is
                       owner-only (mode 600) and the owner placed the
                       token there through hidden input. This script
                       reads it at runtime and never prints it.
  DISCORD_GUILD_ID     the one server this bridge serves (required
                       for channels, init, and poll).
  DISCORD_BRIDGE_STATE path to the watermark state file
                       (default: ~/.discord-bridge-state.json).

Commands:
  me                      GET /users/@me — the harmless first read
  guilds                  GET /users/@me/guilds — must list exactly
                          the one server, or stop and report
  channels                GET the server's channels
  init                    baseline watermarks at the current latest
                          message per channel, emitting no history
  poll                    print a JSON list of new messages since
                          the watermarks; an empty list means no
                          change and the caller stays silent
  send <channel_id> <text>
                          post one message as the bot. Posting is
                          governed by the module's ticket rule (see
                          MODULE.md); this script does not enforce
                          it, the operator does.

A 401 or 403 is stop-and-report: the token was reset or the bot was
removed, which is the kill switch working, not a fault to route
around. Never re-auth, never improvise a new credential path.
"""

import json
import os
import sys
import time
import urllib.error
import urllib.request

API_BASE = "https://discord.com/api/v10"
TOKEN_FILE = os.environ.get(
    "DISCORD_TOKEN_FILE", os.path.expanduser("~/.discord-bot-token"))
STATE_FILE = os.environ.get(
    "DISCORD_BRIDGE_STATE", os.path.expanduser("~/.discord-bridge-state.json"))
GUILD_ID = os.environ.get("DISCORD_GUILD_ID", "")
UA = "DiscordBot (field/discord-bridge, 0.1)"


def token():
    with open(TOKEN_FILE, "r", encoding="utf-8") as fh:
        return fh.read().strip()


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise RuntimeError("redirect refused, verify the endpoint")


def request(method, path, body=None):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(API_BASE + path, data=data, method=method)
    req.add_header("Authorization", f"Bot {token()}")
    req.add_header("User-Agent", UA)
    req.add_header("Accept", "application/json")
    if data is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.build_opener(NoRedirect()).open(req, timeout=30) as resp:
            raw = resp.read()
            return resp.status, json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        raw = exc.read()
        try:
            detail = json.loads(raw)
        except Exception:
            detail = {"raw": raw.decode("utf-8", "replace")[:300]}
        if exc.code == 429 and isinstance(detail, dict) and "retry_after" in detail:
            time.sleep(float(detail["retry_after"]) + 0.5)
            return request(method, path, body)
        return exc.code, detail


def load_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r", encoding="utf-8") as fh:
            return json.load(fh)
    return {"channels": {}}


def save_state(state):
    tmp = STATE_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(state, fh, indent=2)
    os.replace(tmp, STATE_FILE)


def text_channels():
    if not GUILD_ID:
        raise SystemExit("DISCORD_GUILD_ID is not set")
    status, chans = request("GET", f"/guilds/{GUILD_ID}/channels")
    if status != 200:
        raise SystemExit(f"channels failed: {status} {chans}")
    # type 0 = guild text channel
    return [c for c in chans if c.get("type") == 0]


def cmd_init():
    state = load_state()
    for chan in text_channels():
        status, msgs = request(
            "GET", f"/channels/{chan['id']}/messages?limit=1"
        )
        if status == 200 and msgs:
            state["channels"][chan["id"]] = msgs[0]["id"]
        else:
            state["channels"].setdefault(chan["id"], "0")
    save_state(state)
    print(json.dumps({"initialized": sorted(state["channels"].keys())}))


def cmd_poll():
    state = load_state()
    new = []
    for chan in text_channels():
        cid = chan["id"]
        after = state["channels"].get(cid, "0")
        status, msgs = request(
            "GET", f"/channels/{cid}/messages?after={after}&limit=100"
        )
        if status != 200:
            print(json.dumps({"error": status, "channel": cid, "detail": msgs}))
            return 1
        for msg in reversed(msgs):  # API returns newest first
            new.append(
                {
                    "channel_id": cid,
                    "channel": chan.get("name"),
                    "id": msg["id"],
                    "author": msg.get("author", {}).get("username"),
                    "author_id": msg.get("author", {}).get("id"),
                    "bot": msg.get("author", {}).get("bot", False),
                    "content": msg.get("content", ""),
                    "timestamp": msg.get("timestamp"),
                }
            )
        if msgs:
            state["channels"][cid] = msgs[0]["id"]
    save_state(state)
    print(json.dumps(new, indent=2))
    return 0


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    cmd = argv[1]
    if cmd == "me":
        status, out = request("GET", "/users/@me")
    elif cmd == "guilds":
        status, out = request("GET", "/users/@me/guilds")
    elif cmd == "channels":
        if not GUILD_ID:
            print("DISCORD_GUILD_ID is not set")
            return 2
        status, out = request("GET", f"/guilds/{GUILD_ID}/channels")
    elif cmd == "init":
        cmd_init()
        return 0
    elif cmd == "poll":
        return cmd_poll()
    elif cmd == "send" and len(argv) == 4:
        status, out = request(
            "POST", f"/channels/{argv[2]}/messages", {"content": argv[3]}
        )
    else:
        print(__doc__)
        return 2
    print(json.dumps({"status": status, "result": out}, indent=2))
    return 0 if 200 <= status < 300 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
