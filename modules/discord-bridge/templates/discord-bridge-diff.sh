#!/usr/bin/env bash
set -euo pipefail
source "$HATCH_HOOK_RUNTIME"

OUT="$(python3 "$HOME/hooks/scripts/discord-bridge-diff.py" 2>/tmp/discordbridge.err)" || {
  log "detector_error" "{\"stderr\":\"$(tail -c 300 /tmp/discordbridge.err | tr '"' "'")\"}"
  silent "detector error — staying silent" '{}'
  exit 0
}
if [ -s /tmp/discordbridge.err ]; then
  log "source_errors" "{\"stderr\":\"$(tail -c 300 /tmp/discordbridge.err | tr '"' "'")\"}"
fi
LINE="$(printf '%s\n' "$OUT" | grep '^HOOK_DECISION:' | tail -1 | sed 's/^HOOK_DECISION://')"
DECISION="$(printf '%s' "$LINE" | jq -r '.decision')"
REASON="$(printf '%s' "$LINE" | jq -r '.reason')"
PAYLOAD="$(printf '%s' "$LINE" | jq -c '.payload')"
log "poll" "{\"decision\":\"$DECISION\",\"reason\":\"$REASON\"}"
if [ "$DECISION" = "wake" ]; then
  wake "$REASON" "$PAYLOAD"
else
  silent "$REASON" "$PAYLOAD"
fi
