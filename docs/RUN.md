# Running a backtest

Prerequisites: data ingested (`docs/DATA.md`), split frozen (`edgebench data split --write`, commit `config/splits.yaml`).

```bash
edgebench config-check                       # lists placeholders you have not confirmed
edgebench run --strategy strategy_v1 --instruments EURUSD,BTCUSDT
edgebench run --strategy strategy_v1 --cost-mult 2     # cost sensitivity: spread, slippage and fees x2
```

Output:

- `runs/<run_id>/report.md` and `manifest.json` (small, commit them so the architect can read them);
  `runs/ledger.jsonl` records every run and gives the "trials so far" counter.
- `data/runs/<run_id>/candidates.parquet` and `events.parquet` (git-ignored): one row per candidate
  and per touch episode, for any analysis you want to do in pandas.

How to read the report: each row is a group of candidate trades; `E[R] @kR` is the average net result
of the policy "target at kR, stop at the stop, timeout after `max_hold_minutes`", with a 95% interval
from resampling whole days. The `baseline` trigger is a random bar inside the same zone episodes with
the same stop rule; **"Trigger minus baseline"** is the part of the result that a pattern adds over just
being at the zone. `*` marks an interval that excludes zero. With dozens of cells on a page some stars
appear by chance, and the more strategy variants were tried (`trials so far`), the less one star means.

Holdout: `--split holdout --holdout-reason "..."` with `EDGEBENCH_HOLDOUT_TOKEN` set in your own shell.
The result is printed only and is never written to `runs/` (contract 7.2). Use it once per finished idea.

Current limits: only the `market_next_open` entry policy; fixed spread per instrument from
`config/instruments.yaml` (placeholders) even where ask candles exist; sessions apply to all instruments.

## Looking at candidates

```bash
pip install -e '.[viz]'
edgebench chart --run <run_id_prefix> --trigger rejection --instrument EURUSD --sample 8
edgebench chart --run <run_id_prefix> --candidate '<candidate_id>' --blind
```

PNG files go to `data/charts/<run_id>/`. A normal chart shows the H1 zone, the decision moment, the
pattern markers, the stop, the fill and the 1R/2R/3R levels. `--blind` shows only what was known at the
decision (bars closed by then, no outcome), the view used for labeling. Use it to check by eye that the
detectors mark what you would mark; disagreements are the most useful input for tuning the definitions.

## Cost study

Net results at micro-stops are dominated by friction, so judge entries in three steps:
`edgebench ops cost-study` (task O-002) runs the same candidates at cost x0 (no spread, slippage or
fees), x1 and x2. Filters use the nominal spread, so the candidate set is identical across the three.
Read `reports/ops/O-002/cost-study.md`: `x0` is what the entry is worth before costs (for the
`baseline` trigger it should be near zero), `cost R @x1` is the median friction as a fraction of the
risk, and "Trigger minus baseline" is the effect of the pattern at each cost level. The per-run
reports also show `stop bps` and `cost R` per group. `edgebench run --jobs N` runs instruments in parallel.

## Controls

`strategy_v1` also runs a `mirror` control next to `baseline`: the same random bars in the opposite
direction. The report section "Zone effect vs artifact" reads: `zone effect` = (baseline - mirror) / 2 is
what trading with the zone earns; `artifact` = (baseline + mirror) / 2 is what any entry earns from the
data or the engine and should be near zero at cost x0. `strategy_v1_optimistic` counts a bar that reaches
a target and the stop as the target (default is the stop); the two bracket the bar-level ambiguity.
Task O-004 (`edgebench ops controls`) runs both. The cost study also lists E[R] for every target from
1R to 15R, gross and net.

## Break-even statistics

Every run also simulates a break-even stop (`exits.be_triggers_r`, default 1R, 2R and 3R; the owner's rule is 3R): once a trade has
reached the trigger, the stop sits at the entry fill from the next bar on. The original path keeps
running, so each break-even exit is classified by what the original stop and target did next. The
report section "Break-even" shows, per trigger and per instrument: how many trades arm the break-even,
how many of those come back to the entry, and of those the share that would have gone on to the target
(`killed winners`), to the original stop (`saved losers`) or neither (`open`), and the net R with and
without break-even with a day-block interval. The columns `be<b>_r_<k>` and `be<b>_c_<k>` in
`candidates.parquet` hold the per-trade result for trigger b and target k.
