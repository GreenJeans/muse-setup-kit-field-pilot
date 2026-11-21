# Verify — Home Operations (field/home-operations)

## At install

- [ ] All three files exist at the locations recorded in the
      plan, and the plan's baseline lines carry their classes
      (register and log `accumulating`, checklist hashed
      `static-rendered`).
- [ ] Every appliance row carries a size, `n/a` (a bulk
      consumable that has no size — salt, fuel), or the word
      `unknown` — no size is stated that did not come from the
      appliance's plate, its manual, or the user's own record.
- [ ] If the morning brief is installed, the module's surfacing
      block sits inside the brief job file's `ext:brief-sources`
      anchor, and the module wrote nowhere else in that file.
- [ ] The rendered checklist names the items dropped at install
      and the items marked hired out; nothing was dropped
      silently.
- [ ] The service log is empty or carries only entries the user
      supplied at install, each with a date and a source (a
      receipt, the user's report).

## Deferred

- [ ] **First season surfacing** (due: the first brief after the
      season turns, or install + 30 days on-demand): in-season
      unchecked items and any consumable past its interval are
      named; a quiet period reports nothing.
- [ ] **First service entry** (due: the first upkeep done after
      install, or install + 90 days): the entry is written at
      the time, from the receipt or the user's report, and the
      register's last-replaced date moves in the same edit when
      the work was a replacement.
