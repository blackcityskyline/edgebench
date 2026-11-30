"""``edgebench inspect``: what the engine saw in a time window of a finished run.

Used to compare the engine with a trade taken by hand: which zones were touched, which patterns
fired, which candidates came out and how they ended, next to the first-passage result of the hand
trade (entry, stop and target prices) on the same M1 bars. Times are UTC.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

from edgebench.config import ConfigError, load_all
from edgebench.data.errors import DataError
from edgebench.data.store import read_raw_m1
from edgebench.data_cli import data_root
from edgebench.report import _table
from edgebench.run_cli import RepoRoot, _find_run

LADDER_SHOWN = (2, 3, 5, 10, 15)


def hand_trade(
    bars: pd.DataFrame, entry_time: pd.Timestamp, entry: float, stop: float, target: float
) -> str:
    """First-passage result of a hand-placed trade on bid-based M1 bars (stop wins a shared bar)."""
    long = target > entry
    risk = abs(entry - stop)
    after = bars[bars["ts_open"] >= entry_time]
    filled = after[(after["low"] <= entry) & (after["high"] >= entry)]
    if filled.empty:
        return "the entry price was not traded after the entry time"
    start = filled.iloc[0]["ts_open"]
    lines = [
        f"entry {entry} first traded at {start}, stop {stop} ({1e4 * risk / entry:.1f} bps), "
        f"target {target} ({abs(target - entry) / risk:.1f}R)"
    ]
    worst = 0.0
    for _, b in after[after["ts_open"] >= start].iterrows():
        hit_stop = b["low"] <= stop if long else b["high"] >= stop
        hit_target = b["high"] >= target if long else b["low"] <= target
        worst = max(worst, (entry - b["low"] if long else b["high"] - entry) / risk)
        if hit_stop:
            lines.append(f"stopped at {b['ts_open']} (max adverse {worst:.2f}R before)")
            return "\n".join(lines)
        if hit_target:
            lines.append(
                f"target reached at {b['ts_open']}, {b['ts_open'] - start} after the entry "
                f"(max adverse {worst:.2f}R before)"
            )
            return "\n".join(lines)
    lines.append("neither the stop nor the target was reached in the window")
    return "\n".join(lines)


def _fmt(value: object) -> str:
    if isinstance(value, float):
        return "-" if pd.isna(value) else f"{value:.5g}"
    return str(value)


def _cmd_inspect(args: argparse.Namespace, repo_root: RepoRoot) -> int:
    repo = repo_root()
    root = data_root(repo)
    config = load_all(repo / "config")
    run_dir = _find_run(root, args.run)
    t0 = pd.Timestamp(args.start, tz="UTC")
    t1 = pd.Timestamp(args.end, tz="UTC")
    spec = config.instruments.instruments[args.instrument]
    bars = read_raw_m1(root, spec.source, spec.symbol, t0, t1)
    cands = pd.read_parquet(run_dir / "candidates.parquet")
    events = pd.read_parquet(run_dir / "events.parquet")
    obs = pd.read_parquet(run_dir / "observations.parquet")
    cands = cands[(cands["instrument"] == args.instrument)]
    cands = cands[(cands["ts_decision"] >= t0) & (cands["ts_decision"] <= t1)]
    events = events[events["instrument"] == args.instrument]
    events = events[(events["touch_start"] >= t0) & (events["touch_start"] <= t1)]
    obs = obs[(obs["instrument"] == args.instrument) & obs["event_id"].isin(events["event_id"])]
    out = [f"# {args.instrument} {t0} .. {t1} (UTC), run {run_dir.name}", ""]
    out.append(
        f"M1 bars: {len(bars)}, low {bars['low'].min():.6g}, high {bars['high'].max():.6g}, "
        f"first open {bars['open'].iloc[0]:.6g}, last close {bars['close'].iloc[-1]:.6g}"
    )
    if args.entry is not None:
        entry_time = pd.Timestamp(args.entry_time, tz="UTC") if args.entry_time else t0
        out += [
            "",
            "## Hand trade",
            "",
            hand_trade(bars, entry_time, args.entry, args.stop, args.target),
        ]
    cols = ["touch_start", "zone_kind", "zone_dir", "zone_low", "zone_high", "session",
            "n_candidates"]  # fmt: skip
    cols += [c for c in events.columns if c.startswith("obs_")]
    out += ["", f"## Zone touches ({len(events)})", ""]
    out.append(_table(cols, [[_fmt(r[c]) for c in cols] for _, r in events[cols].iterrows()]))
    ocols = [c for c in obs.columns if c not in ("instrument",)]
    out += ["", f"## Pattern observations ({len(obs)})", ""]
    out.append(_table(ocols, [[_fmt(r[c]) for c in ocols] for _, r in obs[ocols].iterrows()]))
    shown = [f"hit_{k}" for k in LADDER_SHOWN if f"hit_{k}" in cands]
    ccols = ["ts_decision", "trigger", "side", "zone_kind", "entry_fill", "stop_price", "risk_bps",
             "exit_reason", *shown]  # fmt: skip
    out += ["", f"## Candidates ({len(cands)})", ""]
    cands = cands.sort_values("ts_decision")
    out.append(_table(ccols, [[_fmt(r[c]) for c in ccols] for _, r in cands[ccols].iterrows()]))
    text = "\n".join(out) + "\n"
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(text, encoding="utf-8")
    print(text)
    return 0


def register(sub: argparse._SubParsersAction[argparse.ArgumentParser], repo_root: RepoRoot) -> None:
    p = sub.add_parser("inspect", help="what a run saw in a time window, next to a hand trade")
    p.add_argument("--run", required=True, help="run id or unique prefix")
    p.add_argument("--instrument", required=True)
    p.add_argument("--from", dest="start", required=True, help="UTC, e.g. 2025-10-27T13:30")
    p.add_argument("--to", dest="end", required=True, help="UTC")
    p.add_argument("--entry", type=float, help="hand trade: entry price")
    p.add_argument("--stop", type=float, help="hand trade: stop price")
    p.add_argument("--target", type=float, help="hand trade: target price")
    p.add_argument("--entry-time", help="hand trade: UTC time from which the entry may fill")
    p.add_argument("--out", help="also write the markdown here")

    def go(args: argparse.Namespace) -> int:
        try:
            if args.entry is not None and (args.stop is None or args.target is None):
                raise DataError("--entry needs --stop and --target")
            return _cmd_inspect(args, repo_root)
        except (DataError, ConfigError, OSError, KeyError, ValueError) as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1

    p.set_defaults(func=go)
