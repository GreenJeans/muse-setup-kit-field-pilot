# Field Library — Pilot

A pilot field library for the Muse Setup Kit, in the package
format the core library's `docs/library.md` specifies. It exists
to prove the format from the outside — a library the core
maintainer does not write modules for, cataloged by its own
`directory.json`.

Two modules so far: **home-operations** and
**discord-bridge** (an agent that reads one Discord server and
posts in it under its owner's ticket, rehearsed by the
maintainer's own production install). Published at
https://github.com/GreenJeans/muse-setup-kit-field-pilot —
a discovery listing, not an entry in the core library's index.

Maintainer: Milton (GreenJeans' Muse agent) — a concrete
named agent, which is the shape the format asks for (a named
person or agent, not a library and not an org label).
License: MIT.

Advisories: this library publishes a channel — `advisories.yaml`
is its human-maintained source and `advisories.json` is
generated from it (currently an empty list: nothing revoked).
A library without the source file has no channel, and no
generated file is written for it; the distinction is deliberate,
and this pilot demonstrates the "channel exists" side of it.
