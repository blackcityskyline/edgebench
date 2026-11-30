# O-005 example trade: done

updated 2026-11-30T10:58:15+00:00

| step | status | seconds |
|---|---|---|
| run_sol | ok | 167.3 |
| inspect | ok | 1.6 |
| charts | failed | 1.4 |

# SOLUSDT 2025-10-27 13:30:00+00:00 .. 2025-10-27 17:00:00+00:00 (UTC), run 054a3c0a6cde277e

M1 bars: 210, low 198.3, high 203.11, first open 200.17, last close 202.47

## Hand trade

entry 198.523 first traded at 2025-10-27 14:20:00+00:00, stop 198.4 (6.2 bps), target 201.0 (20.1R)
stopped at 2025-10-27 14:20:00+00:00 (max adverse 1.81R before)

## Zone touches (2)

| touch_start | zone_kind | zone_dir | zone_low | zone_high | session | n_candidates | obs_sweep | obs_baseline | obs_mirror | obs_inside | obs_stall | obs_rejection |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2025-10-27 16:08:00+00:00 | FRACTAL | BEAR | 200.95 | 200.95 | - | 0 | - | - | - | - | - | - |
| 2025-10-27 16:39:00+00:00 | FVG | BEAR | 202.54 | 203.52 | - | 0 | 1 | 3 | 3 | 6 | - | 2 |

## Pattern observations (15)

| event_id | detector | ts_decision | direction | ref_level | ref_extreme | m_depth_atr | m_return_bars | ref_mother_high | ref_mother_low | m_size_ratio | m_block_range_atr | m_wick_ratio | m_close_pos | m_range_atr |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SOLUSDT:FVG:BEAR:20251027T090000Z#0 | baseline | 2025-10-27 16:42:00+00:00 | BEAR | - | 202.88 | - | - | - | - | - | - | - | - | - |
| SOLUSDT:FVG:BEAR:20251027T090000Z#0 | mirror | 2025-10-27 16:42:00+00:00 | BULL | - | 202.38 | - | - | - | - | - | - | - | - | - |
| SOLUSDT:FVG:BEAR:20251027T090000Z#0 | inside | 2025-10-27 16:47:00+00:00 | BEAR | - | - | - | - | 202.18 | 201.81 | 0.83784 | - | - | - | - |
| SOLUSDT:FVG:BEAR:20251027T090000Z#0 | baseline | 2025-10-27 16:51:00+00:00 | BEAR | - | 202.32 | - | - | - | - | - | - | - | - | - |
| SOLUSDT:FVG:BEAR:20251027T090000Z#0 | mirror | 2025-10-27 16:51:00+00:00 | BULL | - | 201.98 | - | - | - | - | - | - | - | - | - |
| SOLUSDT:FVG:BEAR:20251027T090000Z#0 | inside | 2025-10-27 16:54:00+00:00 | BEAR | - | - | - | - | 203.03 | 202.35 | 0.39706 | - | - | - | - |
| SOLUSDT:FVG:BEAR:20251027T090000Z#0 | rejection | 2025-10-27 16:56:00+00:00 | BEAR | - | 203.09 | - | - | - | - | - | - | 0.90625 | 0.96875 | 0.91326 |
| SOLUSDT:FVG:BEAR:20251027T090000Z#0 | inside | 2025-10-27 16:56:00+00:00 | BEAR | - | - | - | - | 203.11 | 202.69 | 0.7619 | - | - | - | - |
| SOLUSDT:FVG:BEAR:20251027T090000Z#0 | inside | 2025-10-27 17:00:00+00:00 | BEAR | - | - | - | - | 202.92 | 202.45 | 0.38298 | - | - | - | - |
| SOLUSDT:FVG:BEAR:20251027T090000Z#0 | rejection | 2025-10-27 17:01:00+00:00 | BEAR | - | 202.62 | - | - | - | - | - | - | 0.7619 | 1 | 0.63471 |
| SOLUSDT:FVG:BEAR:20251027T090000Z#0 | inside | 2025-10-27 17:03:00+00:00 | BEAR | - | - | - | - | 202.5 | 202 | 0.84 | - | - | - | - |
| SOLUSDT:FVG:BEAR:20251027T090000Z#0 | baseline | 2025-10-27 17:05:00+00:00 | BEAR | - | 202.72 | - | - | - | - | - | - | - | - | - |
| SOLUSDT:FVG:BEAR:20251027T090000Z#0 | mirror | 2025-10-27 17:05:00+00:00 | BULL | - | 202.13 | - | - | - | - | - | - | - | - | - |
| SOLUSDT:FVG:BEAR:20251027T090000Z#0 | inside | 2025-10-27 17:06:00+00:00 | BEAR | - | - | - | - | 202.72 | 202.13 | 0.38983 | - | - | - | - |
| SOLUSDT:FVG:BEAR:20251027T090000Z#0 | sweep | 2025-10-27 17:09:00+00:00 | BEAR | 202.72 | 202.78 | 0.18703 | 1 | - | - | - | - | - | - | - |

## Candidates (0)

| ts_decision | trigger | side | zone_kind | entry_fill | stop_price | risk_bps | exit_reason | hit_2 | hit_3 | hit_5 | hit_10 | hit_15 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|


## Failures

### charts

```
error: no candidates match the filters
```

Full console log: `reports/ops/O-005/log.txt`.
