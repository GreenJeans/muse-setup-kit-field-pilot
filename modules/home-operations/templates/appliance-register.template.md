# Appliance register

One row per appliance. Sizes come from the appliance's plate, its
manual, or the user's own record — never from memory. A size not
yet verified is `unknown`; the row exists so it gets chased.
A bulk consumable — salt, fuel — has no size: record `n/a` (the
size is not unknown, it does not exist). Some consumables are
checked, not replaced: their interval is a check cadence
("checked monthly"), and a check-only row is well-formed, not an
exception. Updated in place when a size is verified or a
replacement lands.

| Appliance | Location | Filter / consumable | Size | Replace every | Last replaced |
|---|---|---|---|---|---|
| <appliance> | <where it is> | <what it takes> | <exact size, n/a, or unknown> | <interval, or check cadence> | <YYYY-MM-DD, or never> |
