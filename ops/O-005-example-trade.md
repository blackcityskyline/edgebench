# O-005: what the engine sees around the owner's example trade

Goal: compare the engine with one trade the owner took by hand, SOLUSDT long on 2025-10-27
(entry about 198.52, stop 198.40, target 201.00; chart time was UTC-4, the window below is UTC).
The question is whether the zone engine and the pattern detectors saw this setup at all: which H1
zones were touched, which patterns fired, which candidates came out and how they ended, next to the
first-passage result of the hand trade on the same M1 bars.

```bash
. .venv/bin/activate
nohup edgebench ops example > ops/.last.log 2>&1 &
```

Poll with `edgebench ops status O-005`. Expect 5 to 10 minutes (one SOLUSDT run, then a query of it).
Steps: `run_sol` (strategy_v1 on SOLUSDT, dev split), `inspect` (writes `reports/ops/O-005/inspect.md`),
`charts` (up to 12 candidate charts of the window into `reports/ops/O-005/charts/`).

If a step fails, escalate as in O-001 (`ops/O-001-first-run.md`). Do not fix anything.

Done means `ops/STATUS.md` shows `O-005 | done` and `reports/ops/O-005/REPORT.md` is on `main`.
