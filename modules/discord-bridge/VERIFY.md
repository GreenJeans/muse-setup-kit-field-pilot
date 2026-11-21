# Verify — Discord Bridge (field/discord-bridge)

## At install

- [ ] The bot's role in the server carries exactly View
      Channel, Send Messages, and Read Message History, and
      the invite that added it carried permissions integer
      `68608` and scope `bot` only. Message Content intent is
      on; Presence and Server Members are off.
- [ ] The token sits in exactly one home (the vault connection
      or the owner-only file on the bridge host), and a search
      of the workspace, the agent's memory, and the shell
      history the install touched finds no copy of it. The
      agent never saw it.
- [ ] Read-only verification from the bridge host: `me`
      returns the bot user the SCOPE file names, `guilds`
      lists exactly the one server, and `channels` matches the
      server as built. If the vault route was used and calls
      returned 401, the failure record names the signature
      (fingerprint changed on reconnect, token verified from
      the owner's machine) and the route taken instead; there
      is no trail of repeated reconnects.
- [ ] `init` baselined every text channel, and the first real
      `poll` returned an empty list or only messages newer
      than the baseline.
- [ ] The watch's dry run stayed silent and consumed no
      watermark, and its wake path was hand-verified against a
      stub bridge (decision wake, fake message in the payload)
      before the watch was enabled.
- [ ] The trial post landed in the channel the owner named,
      byte-identical to the ticketed text, and the watch
      surfaced it on a later poll.
- [ ] The SCOPE file's standing-pattern list is empty, or
      every entry is ticket-shaped (channel, content class,
      cap, fallback) with the owner's approval date.

## Deferred

- [ ] **First organic wake** (due: the first new message from
      someone other than the bot after the trial, or install
      + 7 days): the watch woke the agent, the report reached
      the owner in the workstream's home chat with channel,
      author, and full content, and nothing was posted in
      reply without a ticket.
- [ ] **First failure run** (due: the first time the bridge
      errors three polls in a row, or install + 30 days with
      none, recorded as "no failure run yet"): the wake named
      the failure count and last error, and nobody re-authed
      or routed around a 401 or 403.
- [ ] **Permission drift** (due: install + 90 days, then with
      each server reorganization): the bot's role still
      carries exactly the three permissions, the bot is in no
      server but the one named, and the token still has
      exactly one home.
