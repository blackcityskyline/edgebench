# O-006: the example trade again, with the zone lifecycle

O-005 showed that the engine did not see the owner's SOLUSDT long of 2025-10-27 (no bullish H1 zone
touch near 14:20 UTC). The `inspect` command now also replays the H1 zone detectors from 9 days
before the window and lists every zone near the window's prices with its raw touch times and what the
configured rules did with it (invalidated, mitigated, expired, alive). The hand-trade check no longer
counts the fill bar as a stop. This task reruns the example with a wider window, 10:00 to 18:00 UTC.

```bash
. .venv/bin/activate
nohup edgebench ops example-zones > ops/.last.log 2>&1 &
```

Poll with `edgebench ops status O-006`. Expect about 5 minutes (one SOLUSDT run, then a query).
Steps: `run_sol`, `inspect` (writes `reports/ops/O-006/inspect.md`). No charts.

If a step fails, escalate as in O-001 (`ops/O-001-first-run.md`). Do not fix anything.

Done means `ops/STATUS.md` shows `O-006 | done` and `reports/ops/O-006/REPORT.md` is on `main`.
