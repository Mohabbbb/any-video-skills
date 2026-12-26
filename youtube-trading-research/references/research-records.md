# Research records

Adapt these records to the selected project's format. Create them as their stage is reached; do not fabricate results to fill a template. Use JSON, CSV or Markdown as appropriate. Preserve stable IDs across source notes, specification, code and tests.

## Source and review

Record URL/video ID, title if verified, retrieval UTC, caption file/tool, selected caption language and generated/manual status, spoken-language verification and evidence, translated-note language, visual/audio access, reviewed windows and limitations. Preserve original caption responses. A later review may supersede an interpretation without rewriting its source.

## Rule ledger

| Rule ID | Executable condition | Origin | Source/evidence locator | Interpretation or conflict | Code location | Check ID | Status |
|---|---|---|---|---|---|---|---|

- Origin: source-explicit, visual-inferred, user-specified, engineering-adaptation or unresolved. Source-explicit needs a supporting timestamp. Adaptations need a rationale and version, not an invented video timestamp.
- Locator: video start/end seconds, evidence ID or precise user clarification. Keep both narration and visual locators when they differ. Short original phrases can clarify an ambiguous translation; use paraphrases and timestamps for longer content.
- Status: specified, ambiguous, conflicting or missing. Code/test fields may say not implemented/not checked. Absence of a test is not a pass.
- Every material entry, invalidation, stop, target, sizing, timing and filter must resolve to a rule. Discretionary words such as strong or clean remain unresolved until an executable definition exists.

## Executable specification

Record the following when they affect the strategy:

- Instrument, broker/exchange/feed, tick/point value, contract size, price precision and volume interpretation.
- Timeframes, bar construction, bid/ask/mid/last price, ordinary versus synthetic candles, timezone, sessions, DST and warm-up.
- Indicator formulas, lengths, anchors and resets; structure confirmation time and future-bar dependency. A pivot requiring later bars is available only after confirmation, not on its historical anchor bar.
- Entry predicates, signal evaluation time, order type, earliest permissible fill, expiration, repeat signals and re-entry.
- Stops/targets/trailing/breakeven/time exits, gaps, same-bar ambiguity, open trades at data boundaries and simultaneous orders.
- Sizing, risk unit, maximum positions, spread, commission, slippage, financing/swap and currency conversion where relevant.
- Missing decisions, explicit adaptations, baseline version and linked rules.

No parameter should silently inherit a prior video's values. State any platform default being used and its effect on execution.

## Source-example cases

| Case ID | Source window | Rule IDs | Symbol/feed/timeframe and chart time | Expected behavior from source | Reproduction data | Actual behavior | Outcome/reason |
|---|---|---|---|---|---|---|---|

Outcomes: matched, mismatched, ambiguous, not-reproducible or not-run. Capture expectations before running code. Compare signals and timing as well as profit/loss: the same winning outcome can hide a different entry. Chart images alone may support qualitative agreement but not exact fill-price parity; say which was checked.

Keep source-image examples separate from synthetic fixtures. Constructed fixtures need explicit bars and expected transitions and must be labeled synthetic. They are not historical performance data.

## Protocol and handoff

Protocol: hypothesis; baseline/protocol versions; strategy code/spec hashes; instrument/feed/data version and coverage; date/timezone convention; invalid/missing/duplicate bar handling; parameters; fill/cost assumptions; development/holdout split; already examined periods; planned sensitivities; acceptance criteria; platform/runtime versions; exact reproduction command.

Handoff: files and command; completed stage outcomes; unresolved evidence/rules; failed checks; actual data limits; holdout exposure; next action. Preserve every completed result, including losses and rejected hypotheses.
