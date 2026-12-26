# Example validation and reproducible runs

## Separate evidence levels

Report stages independently as passed, failed, blocked, not-run or not-applicable, with reasons:

1. Source access: captions, language review and required visual/audio windows.
2. Specification: material rules resolved, adaptations labeled and conflicts recorded.
3. Implementation: compiler/runtime check and relevant behavioral tests.
4. Source examples: signals/entries/exits compared to accessible examples; if exact data is missing, report qualitative or not-reproducible, not exact parity.
5. Historical simulation: identified data, reproducible inputs, costs and actual trade results.
6. Native/platform comparison and forward evidence: only when actually run.

An unavailable source example need not stop independent code work or an explicitly labeled exploratory simulation. It prevents a claim of faithful parity. Material unresolved entry/exit rules prevent a complete faithful strategy; present the supported indicator/specification or identify the adaptation needed.

## Behavioral checks

Select cases relevant to the implementation:

- Prefix stability: bars through time T must produce the same past signals when future bars are appended. Confirmed pivots, higher-timeframe values and warm-up must not use future information. Current unclosed bars must not be silently treated as final.
- Timing: a close-derived signal cannot fill at the same bar's earlier open. Use the next available tradable bar, not an invented bar during a gap or closure.
- Session: boundary bars, overnight sessions, timezone conversion and DST changes when applicable; no duplicate signals from repeated timestamps.
- Execution: spread direction, commission per side, slippage, contract value, rounding, invalid prices and insufficient history. Model adverse gaps explicitly rather than assuming every stop fills at its requested price.
- Ambiguity: if stop and target touch in one OHLC bar, use adequate lower-timeframe evidence or report conservative/alternative ordering sensitivity. Do not choose the profitable ordering without evidence.
- State: entry/exit on one bar, repeated signals, position limits, order cancellation, trailing updates and re-entry. Check omitted or duplicated costs.
- Data boundaries: missing/duplicate/out-of-order bars, open trades at end, warm-up before holdout, and indicator continuity without future leakage.

For platform comparisons align timestamps, feed, bars, formulas and execution assumptions. Compare signals/trades before aggregate metrics. Diagnose mismatches rather than changing rules merely to match reported profit.

## Recording runs

`scripts/record_run.py` uses Python's standard library. It reads only explicitly listed files and records SHA-256 checksums, byte sizes, paths, a command string, run/protocol IDs and capture time. It never executes the command, accesses the network or assesses a strategy. Its Python version describes the recorder only; save the actual strategy platform/runtime/dependency record as an artifact.

Use a new run directory and explicitly list the complete input set, including imported strategy modules, config, source notes, exact data files/partitions and environment record. Do not collect an entire home directory or include authentication material or sensitive command arguments. Export a database query into an identified immutable snapshot instead of hashing a changing database. Verification detects changed content; it does not establish data quality, causality, honest pre-registration or completeness of the file list.

Replace the example paths with actual verified project files:

```bash
python3 scripts/record_run.py snapshot \
  --root '/path/to/trading-project' --run-id 'baseline-001' --protocol-version 'v1' \
  --phase before --command 'python3 research/run_strategy.py --config research/config.json' \
  --artifact source=research/source.json --artifact spec=research/strategy.md \
  --artifact protocol=research/protocol.md --artifact code=research/run_strategy.py \
  --artifact config=research/config.json --artifact data=data/bars.csv \
  --artifact environment=research/runtime.txt \
  --output research/runs/baseline-001/inputs.json
```

Execute the recorded command through normal authorized tooling. Save actual stdout/stderr, exit status, native tester report when applicable, trade log, equity series, costs and results. Zero exit status alone does not establish valid results. Verify the input files afterward:

```bash
python3 scripts/record_run.py verify \
  '/path/to/trading-project/research/runs/baseline-001/inputs.json'
```

Take a second snapshot with `--phase after`, a new output path, the same input artifacts and additional results/trades/log files as appropriate. Preserve both snapshots. Times and phase labels are records, not trusted attestations. Changed inputs require investigation and a new run/version; do not regenerate the original manifest to conceal changes. Verification returns nonzero for missing/changed files and checks current files against one manifest, not two manifests against each other.

## Performance report

State instrument/feed, exact period, trade count, gross/net performance, costs, expectancy units, profit-factor definition, exposure and drawdown definition, with development/holdout and period breakdowns when run. Disclose missing coverage, excluded periods, failed variants, unmodeled costs and source-parity limits. A profitable simulation or heuristic score is not live-trading evidence or approval. No historical simulation should be reported during skill installation alone.
