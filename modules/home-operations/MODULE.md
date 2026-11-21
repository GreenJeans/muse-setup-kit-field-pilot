# Module — Home Operations (field library pilot)

**Reads:** the appliance register, the seasonal checklist, and the service log.
**Writes:** the register and the service log, updated in place; checklist items checked off in season; the brief job file, ext:brief-sources anchor only.
**Network:** none. **Jobs:** none of its own; due items surface through the brief when one is installed.

**Data classes:** personal, third-party — a home's appliances,
their sizes, and its upkeep history; the service log names who
did the work, including hired services (procedures §13 in the
core library). The service log's costs are incidental household
amounts, recorded as part of the personal record — the log holds
no statements, balances, or tax material, so §13's money-records
class does not attach to it.
**Action classes:** none.

## Purpose

A home runs on small recurring facts that are easy to lose: which
filter the furnace takes, when the water heater was last flushed,
whether anyone checked the gutters this year. This module keeps
those facts in three files the agent maintains with the user, so
"what's due, what size do I buy, who did it last" are lookups, not
guesses.

## The three files

- **Appliance register** (accumulating) — one row per appliance:
  what it is, where it is, the filter or consumable it takes, the
  exact size, how often it is replaced, and when it last was. The
  size is recorded once, from the appliance's plate or manual —
  the original record, not a memory of it. A bulk consumable has
  no size to record — salt, fuel — and is entered `n/a`; some
  consumables are checked, not replaced, and their row carries a
  check cadence instead of a replacement interval. Both shapes
  are well-formed rows, not exceptions.
- **Seasonal checklist** (accumulating — rendered at install,
  then checked off in use) — the year's upkeep grouped by
  season. An item is checked off when it is done; an item not
  done in its season carries forward and is named as carried,
  never silently dropped. The class is accumulating because the
  check-offs are the content: a hashed baseline line would read
  every check-off as drift.
- **Service log** (accumulating) — one entry per piece of work:
  date, what was done, who did it (the user, a household member,
  a hired service), what it cost, and a note. An entry is written
  when the work is done, from the receipt or the user's report —
  not reconstructed later.

## Surfacing

The module runs no jobs of its own. With the core library's
morning brief installed, the brief's Today section names: items
in their season not yet checked off, consumables whose
replacement interval has passed (register's last-replaced date
plus its interval), and nothing else — a quiet home is not news.
The registration is mechanical, and it is the only write this
module ever makes outside its own files: the install writes the
module's source lines into the brief job file at its
`ext:brief-sources` anchor (module 00's extension-point registry
in the core library), as a delimited block keyed by this
module's qualified id:

```
<!-- ext:brief-sources:block field/home-operations -->
- [IF field/home-operations installed] Home operations: <the three files' location> — items in their season not yet checked off, and consumables whose replacement interval has passed, surface in the brief's Today section.
<!-- /ext:brief-sources:block field/home-operations -->
```

— that block, and nothing else in that file. Without a
brief (this module's `degrades_without`), the files are read on
demand: the user asks, the agent answers from the files.

## Install

1. Create the three files from the templates, in a `home/` folder
   in the workspace (or where the user's setup keeps household
   files — record the location in the plan).
2. Fill the appliance register with the user, appliance by
   appliance. A size nobody can verify today is recorded as
   `unknown`, never guessed; the register row exists so it can be
   chased the next time someone is standing in front of the
   appliance.
3. Render the seasonal checklist for the user's seasons: drop
   items that cannot apply (no furnace, no gutters) and record
   the drops in the plan, per the kit's keep/drop rule. Mark the
   items the user hires out as hired out — the checklist tracks
   that they happened, not who did them.
4. Record all three files in the plan's installed-file baseline
   with their classes and this module's qualified id (all three
   accumulating: the register and the log grow by design, and
   the checklist is checked off in use).
5. If the morning brief is installed, register the surfacing
   (see Surfacing): write this module's delimited block into the
   brief job file at its `ext:brief-sources` anchor, as part of
   the approved plan; the brief file's baseline line is
   re-stamped by the same plan. Write nowhere else in that file.

## Uninstall

The three files are the user's content: offer them for export
before removing anything, per the core library's UNINSTALL.md.
Uninstall also removes exactly the module's delimited block
from the brief job file's `ext:brief-sources` anchor — nothing
else in that file — and re-stamps the brief file's baseline
line in the same approved plan, so the removal does not read
as drift on the next doctor run. Nothing in this module exists
anywhere else.
