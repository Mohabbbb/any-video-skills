# Language and visual evidence review

Use this for trading rules, code derived from a video, or other tasks where a translation or unseen chart could change the result. For an ordinary summary, scale the review to the question.

## Language verification

When multiple languages are all marked auto-generated, some may be captions of automatically dubbed audio. The first generated language is not necessarily the original. Inspect the public player's Audio track menu for an original label when available and explicitly request that language's captions. Record this as platform-label verification, separately from independent audio listening. Preserve dubbed captions as secondary interpretation aids. Captions in different dubbed languages can have different segment timing; align passages by content and observed video time, not segment index.

1. Save the original caption response, including available tracks, selected language, generated/manual status and selection method. The helper's `spoken_language_verification: not_checked` is intentional. Never infer audio verification from a successful request or a caption language label.
2. If accessible, inspect a short spoken passage near the introduction and each rule-critical ambiguous passage. Use a tool that actually returns audio and that the active model can interpret. On-screen writing, a title, and another translation of the same captions are not independent verification of spoken language. Record the audio language evidence, timestamp range, tool/access route and uncertainty in `source-review.md`; leave the original response unchanged.
3. If the audio and caption languages differ, record the mismatch. Inspect available source-language tracks and explicitly select an appropriate track if available. Preserve the earlier response. If the selected track is a translation, label it as such; do not pretend it is the original narration. If no independent check is possible, mark spoken language `unverified` and continue only as far as the evidence permits.
4. For Hindi/English mixed speech, Arabic dialects and other mixed narration, record the actual mixture rather than forcing a single-language claim. Do not blindly turn all spoken numbers into prices: inspect their context and units.
5. Keep source text and translated notes separate. For each rule-critical ambiguity, record a short original phrase, timestamps, proposed translation, competing interpretation and disposition. Verify above/below, before/after, not/unless, candle close versus wick touch, decimal/thousands separators, percentages, point/pip/tick units, session timezone and indicator settings. Re-translating the same text can expose ambiguity but does not establish correctness.

## Chart and narration alignment

- Review windows around actual entries, exits, invalidations, settings panels and phrases such as “here” or “this candle.” Keep video time separate from chart date/time. Record symbol/feed, timeframe, chart timezone and whether candles are synthetic whenever visible; use `unknown` when unreadable.
- The currently discovered Video Understanding tools accept selected uploads or authorized local MP4/WebM files, not arbitrary YouTube URLs. For an exact uploaded `sediment://file_…` pointer use video_view; for a local file call get_metadata once and reuse its returned source_ref. Discover the current tool schemas before use. Request a bounded start/end window, inspect returned frames and audio if supported, and follow returned pagination when required. A listed tool is not proof that the current file is accessible.
- For a YouTube URL without an accessible video file, an available browser may inspect the public player and visible charts. Record what was actually seen; browser text or screenshots do not prove the audio was heard. If access fails, retain transcript-derived notes and request the relevant screenshot, clip or source file only when the missing evidence matters. Do not install downloaders, purchase access, or fetch background music as part of this review.
- Start with sparse overview frames, then narrow the time window around decisions and inspect sufficient detail to resolve the claim. Do not invent OHLC values, indicator settings, hidden bars or trade outcomes from an unreadable image. A frame after the trade cannot establish what was visible at entry.
- Assign stable visual evidence IDs (V001, V002...). Record source locator, inspected video interval, chart time if readable, factual observation, linked rule IDs and access limitations. Narration/visual conflicts remain open issues. The presenter showing a winner is not evidence of general profitability.

## Evidence record

Save requested seek time and actual paused time separately: playback can advance during navigation. Record slide/narration conflicts explicitly, including the source chosen and the reason. A wrong word on a slide must not silently override consistent narration and examples. If a screenshot cannot be saved, say frame not archived; do not invent an image filename. Masked/cropped chart tickers cannot be inferred from approximate price alone. A displayed risk/reward tool number is not automatically a percentage.

Use concise notes or a table in the selected project's source-review.md:

| ID | Video interval | Evidence kind | Observed language/chart fact | Interpretation | Verification status | Related rules |
|---|---|---|---|---|---|---|

Allowed evidence kinds include captions, audio, visual and user clarification. Statuses should say what happened: observed, ambiguous, unavailable or not checked. Avoid numeric confidence scores without a calibrated basis. Source excerpts must stay short; retain links and timestamps for longer passages.
