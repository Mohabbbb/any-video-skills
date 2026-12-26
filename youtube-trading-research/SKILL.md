---
name: youtube-trading-research
description: Turn Hindi, Arabic, English and other trading videos from accessible websites, uploads or local files into timestamped evidence, traceable strategy rules, Python/Pine/MQL5 code, example checks and reproducible backtest records. Use for video-derived indicators, strategies or backtests; preserve missing rules and distinguish source fidelity from simulated performance.
---

# Any Video: trading research

Use the trading project and implementation language selected by the user or established in the current conversation. Read that project's instructions and relevant handoff before edits. Match the user's current language. Preserve other contributors' work. If no trading destination is established, prepare source notes first and ask where code should go; an unrelated current directory is not a trading-project choice.

For video/caption access, use the companion `youtube-content` skill (normally `../youtube-content/SKILL.md`), now supporting other sites, uploads and local files. If installed, use `backtest-expert` for additional methodology; the validation references here remain usable without it. Choose Python, Pine Script, or MQL5 to fit the existing workflow. Review visuals through an available video-understanding tool when chart examples determine the rules.

An existing legacy MT5 trading-platform project has project-specific examples and gates below. Apply those only when working in that project and after verifying the files still exist; do not redirect other work there. `docs/research/youtube-1-plan.md` is an example, not a parameter preset.

## From source to specification

- Accept Hindi, Arabic, English and other source languages supported by available captions or video tools. Retrieve source-language captions where possible, retain them, and translate the explanation into the user's requested language (otherwise match the conversation). Distinguish source captions, machine captions, and translated notes; do not present a translation as a verbatim original quote.
- For Hindi/English mixed narration or Arabic dialects, preserve uncertain trading terms alongside short original phrases and timestamps. Verify negations, above/below conditions, number words, decimal separators, units, prices, sessions and timeframes before coding. A translation ambiguity that changes a trade rule stays unresolved until source context or the user clarifies it. Use conventional English code identifiers/API names; explanatory comments and reports can follow the user's language.

- Retrieve actual captions/transcript through an available video transcript connector. Discover current schemas; don't assume tool names, provider availability or price. If the result is retained, read it through its returned continuation rather than buying another fetch. Record the source URL or file locator/hash, platform ID when present, title, language, caption/ASR origin, retrieval date and relevant source timestamps. Local clips need their own timebase and any verified original-source offset. Web descriptions are not transcripts. If captions are unavailable, use supported audio/video inspection or ASR on authorized material. If source access remains unavailable, state that and request source material instead of inventing rules.
- Watch relevant chart examples when entry/zone/anchor definitions depend on visuals. Do not infer a complete strategy from narration that points at an unseen chart.
- Write a concise source summary and a separate executable specification: symbol/feed, session/timezone/DST, timeframe, completed-bar or intrabar condition, entry fill, SL, exits, sizing, simultaneous positions, costs and missing rules. Mark every engineering choice as an adaptation. Do not attach a claimed win rate or the presenter's performance to our implementation.
- For discretionary structure/POC ideas, extract an indicator specification first. Missing reaction/zone/stop definitions block a faithful strategy backtest. Tick volume is not centralized exchange volume or proof of institutional order flow.

## Research and integration

Before implementation, follow the evidence and validation stages below. Detailed record formats are in [research records](references/research-records.md); behavioral checks and run commands are in [validation and runs](references/validation-and-runs.md). Apply each stage when the user's requested scope reaches it. A request for a summary alone does not authorize or require a full backtest.

- Check the selected project's research log and existing platform results for duplicates and already inspected samples. Keep failed variants archived. Label reused history honestly; a later date split is not automatically unseen.
- Record the universe, parameters, cost stress, neighbouring parameters, date boundaries and acceptance criteria before historical evaluation. Follow the selected project's version-control requirements; the legacy MT5 project uses a committed docs/research protocol. Never tune after viewing results under the same protocol.
- The legacy MT5 project's default execution is closed-bar signal / next real bar open. In other projects specify and test causal signal/fill timing explicitly. If a video's intrabar execution differs, either model it in a separate explicitly approved protocol or label the next-open adaptation prominently. No Heikin-Ashi fills. Record source hashes, actual coverage, invalid bars and missing-data limits.
- Keep research modules pure and separate from the live strategy registry. Test causal prefix stability, DST/session boundaries, adverse gaps, costs, position exits and period boundaries with small synthetic cases before history runs.
- Legacy MT5 runner: `node tools/run-youtube-turtle.mjs` is ONLY the frozen YOUTUBE-1-H1 adaptation. It does not backtest arbitrary URLs. For a new strategy, write the actual strategy and its runner or MQL5 EA; use `docs/mt5-tester.md` for the native path, inspect tester availability first, and never attach an EA to a live chart.
- Distinguish code tests, local simulation, native MT5 tester, Pine parity and forward trading evidence. A preliminary screening pass cannot enable signals. Full project gate plus holdout/forward requirements still apply. Report each instrument; pooled trade R is not a risk-managed portfolio. Closed-trade drawdown is not intrabar equity drawdown.
- No broker orders, credential-file reads/prints/edits, paid hosting or new data purchases are implied. Existing authenticated helper programs may use configured credentials without displaying them.

## Save and resume

Save source notes/specification, protocol, code, reproducible command, data hashes, results and limitations under the selected project. Follow its handoff convention; the legacy MT5 project uses HANDOFF.md and dated docs/conversations notes. A skill installation is not proof that every video is accessible or contains a complete strategy. The retained `youtube-trading-research` identifier is compatible with existing invocations; the workflow applies to any accessible video source. Keep the canonical skill here; install a copy in the user's discovery directory when authorized.

## Evidence and validation stages

### 1. Check language and chart evidence

Read the companion `youtube-content/references/source-review.md` for actual access routes and bounded review steps. Independently check spoken language when audio is accessible. Caption selection, titles and repeated translations of one caption track do not verify spoken language. Record unavailable verification without fabricating certainty.

Review chart windows around actual entries, exits, invalidations and settings. Assign evidence IDs and distinguish video time from chart time. Record what is visible, unreadable or contradictory; do not infer hidden OHLC values. Discover current video-tool schemas; local-file-only tools cannot accept arbitrary website URLs. Follow the general video skill’s access routes. If access is missing, continue supported notes and identify the exact rule that needs a screenshot, clip or clarification. Do not claim to have watched/heard transcript-only material.

### 2. Build a traceable rule ledger

Assign stable rule IDs and link each source rule to source timestamps/evidence IDs. Classify each as source-explicit, visual-inferred, user-specified, engineering-adaptation or unresolved. Record contradictory evidence as well as support. Link implemented rules to code locations and relevant checks.

Specify market/feed, bar construction, indicator formulas/settings, warm-up, session/timezone/DST, signal timing, order/fill rules, stops, targets, time exits, sizing, position limits, re-entry and costs. An entry signal alone is not a complete trading strategy. Discretionary context without executable criteria may support only an indicator or incomplete specification.

Rule-critical unknowns block a claim of faithful implementation. Continue independent work and ask only for material missing choices. If the user wants exploratory adaptations, label and version them separately and expose assumptions before reporting their results. Never silently invent a stop or fill rule. Follow existing user authorization and project requirements; these stages do not add approval requirements for ordinary work.

### 3. Validate source examples before performance

Use identifiable video examples as source-fidelity cases. Capture expected signals, entry bars, invalidations and exits from the source before seeing implementation output. Include failed/no-entry examples when available; do not invent examples the video omits. Compare signals and timing, not just whether a trade wins.

Use exact feed/time bars where available. If date, feed or OHLC is missing, mark the example not reproducible or only qualitatively comparable. Synthetic approximations check logic only and must not be called exact video parity. Resolve mismatches or classify the adaptation before broader performance evaluation. A missing exact example need not stop an explicitly labeled exploratory simulation, but it prevents a claim of faithful parity.

Run relevant behavioral checks: prefix stability/no future information, indicator confirmation time, signal/fill timing, warm-up, DST/session boundaries, position state, adverse gaps, costs, missing bars and same-bar stop/target ambiguity. Use the validation reference to select cases relevant to the implementation. Compilation alone does not establish correct trading behavior.

### 4. Freeze and reproduce each run

Record the protocol and planned variants before historical evaluation: exact feed/data coverage, costs, parameters, chronological development/holdout boundaries, previously inspected samples and acceptance criteria. Save the actual platform/runtime versions and dependency record. New hypotheses or changes after viewing results need a new protocol/run and disclosed data reuse.

Use [scripts/record_run.py](scripts/record_run.py) to snapshot explicitly identified source, specification, protocol, code, config, environment and data files before a run. The helper records content hashes and a command string; it does not execute a strategy or certify when the research decisions were made. Verify the input snapshot after execution and save a separate output snapshot with logs, exit status, trades and results. Never overwrite a previous run to hide a changed assumption.

Run the baseline before predeclared sensitivity/cost tests and preserve all results, including failures. Report net/gross metrics, modeled costs, trade count, expectancy units, period breakdown, drawdown definition and data/source limitations. Keep truly uninspected holdout separate; do not relabel reused data as unseen. A heuristic assessment or a presenter's claimed performance is not live evidence.

### 5. Report stage outcomes honestly

In the handoff, mark source access, specification, implementation checks, source examples, historical simulation, native/platform comparison and forward evidence separately as passed, failed, blocked, not-run or not-applicable, with reasons. Keep the reproduction command and open issues. Passing an earlier stage does not imply later stages passed. Installing these skills does not itself perform a historical backtest.


## Watch Video integration

The companion `watch-video` skill (normally `../watch-video/SKILL.md`) adds local frame/contact-sheet extraction, decoded timestamps and video-to-reusable-skill synthesis. Use it for saved visual evidence or a requested learned skill. Keep this skill’s language, provenance and validation requirements; do not run the upstream downloader automatically. For local evidence use `watch-video/scripts/review_local.py`, which requires a new output directory and does not download media.
