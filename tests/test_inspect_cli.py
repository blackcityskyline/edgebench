"""``edgebench inspect``: the hand-trade first-passage check and the end-to-end report."""

from pathlib import Path

import pandas as pd
import pytest

from edgebench.cli import build_parser
from edgebench.inspect_cli import hand_trade
from tests.test_run_cli import repo, run  # noqa: F401


def _bars(rows: list[tuple[float, float, float, float]]) -> pd.DataFrame:
    ts = pd.date_range("2025-10-27 14:00", periods=len(rows), freq="1min", tz="UTC")
    return pd.DataFrame(
        {
            "ts_open": ts,
            **dict(zip(["open", "high", "low", "close"], zip(*rows, strict=True), strict=True)),
        }
    )


def test_hand_trade_reports_the_first_passage() -> None:
    entry_time = pd.Timestamp("2025-10-27 14:00", tz="UTC")
    win = _bars(
        [(100, 100.2, 99.9, 100.1), (100.1, 100.5, 100.0, 100.4), (100.4, 103.0, 100.3, 102.9)]
    )
    text = hand_trade(win, entry_time, 100.0, 99.5, 102.0)
    assert "target reached at 2025-10-27 14:02" in text and "4.0R" in text
    loss = _bars(
        [(100, 100.2, 99.9, 100.1), (100.1, 100.3, 99.4, 99.5), (99.5, 103.0, 99.4, 102.0)]
    )
    assert "stopped at 2025-10-27 14:01" in hand_trade(loss, entry_time, 100.0, 99.5, 102.0)
    # the stop printed inside the fill bar itself is not counted: the order of prints is unknown
    fill_bar = _bars([(100, 100.2, 99.4, 100.1), (100.1, 103.0, 100.0, 102.9)])
    assert "target reached at 2025-10-27 14:01" in hand_trade(
        fill_bar, entry_time, 100.0, 99.5, 102.0
    )
    never = _bars([(101, 101.5, 100.8, 101.2)])
    assert "not traded" in hand_trade(never, entry_time, 100.0, 99.5, 102.0)


@pytest.mark.slow
def test_inspect_lists_events_observations_and_candidates(
    repo: Path,  # noqa: F811
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert run("--instruments", "EURUSD") == 0
    run_id = next(p for p in (repo / "runs").iterdir() if p.is_dir()).name
    cands = pd.read_parquet(next((repo / "data" / "runs").iterdir()) / "candidates.parquet")
    day = pd.Timestamp(cands["ts_decision"].iloc[len(cands) // 2]).tz_convert("UTC").normalize()
    args = build_parser().parse_args(
        [
            "inspect",
            "--run",
            run_id,
            "--instrument",
            "EURUSD",
            "--from",
            str(day.tz_localize(None)),
            "--to",
            str((day + pd.Timedelta(days=1)).tz_localize(None)),
            "--out",
            str(repo / "x.md"),
        ]
    )
    assert args.func(args) == 0
    text = (repo / "x.md").read_text()
    assert (
        "## Zone touches" in text and "## Candidates" in text and "## Pattern observations" in text
    )
    assert "## Zones near the window" in text and "configured end" in text
