# snapshots/

One folder per weekly scan: `snapshots/YYYY-MM-DD/` containing that week's PTIRU + website pull
(same JSON shapes as `data/baseline-2026-06/`).

The newsletter = the **diff between this week and last week**. The diff engine (in `scripts/`)
compares the two and emits a structured "what changed" list per school/segment:
new programs, tuition deltas, new campuses, cert/status changes, enforcement actions, closures,
and visible website changes.

`data/baseline-2026-06/` is the first baseline — the first real diff happens on the next scan.
