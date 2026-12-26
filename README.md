# Any Video Skills

Three connected skills for Claude Code and Codex: multilingual video notes, visual evidence, reusable methods, and strategy research.

## Give this to Claude

> Install all three skills from https://github.com/Mohabbbb/any-video-skills into my Claude skills directory. Read README.md and the skill files first. Preserve existing versions using the installer’s backup option. Use watch-video as the entrypoint. Check dependencies and report anything missing; do not download media or ASR models during installation.

## Install

Download or clone this repository, open its directory, then run:

```bash
python3 install.py --target claude --backup-existing
```

For Codex:

```bash
python3 install.py --target codex --backup-existing
```

For a project or custom directory, use `--dest /path/to/skills`. The installer copies only the three skill folders, backs up existing folders when requested, and never downloads tools, media or models. Start a new assistant turn/session if the skills are not immediately listed.

## Included

| Skill | Purpose |
|---|---|
| `watch-video` | Entry point; local contact sheets and decoded-frame timestamps; video-to-skill synthesis |
| `youtube-content` | Accessible sites/uploads/local files; Hindi, Arabic, English and other available languages; captions and SRT/VTT normalization |
| `youtube-trading-research` | Evidence-to-rule mapping, strategy code, causal checks and reproducible backtest records |

The historical YouTube skill names are retained for compatibility. Support for each website or language depends on the host’s tools and accessible source material.

## Dependencies

- Python 3.9+ for bundled helpers.
- `youtube-transcript-api==1.2.6` for the caption client, installed in the Python environment used for that helper.
- `ffmpeg` and `ffprobe` for local visual evidence.
- Speech recognition is optional and not bundled. Use a supported host tool or prepare a compatible ASR runtime separately.

## Examples

- “Use watch-video to extract this tutorial’s method with timestamped evidence.”
- “Summarize this local video in Arabic; keep uncertain terms visible.”
- “Normalize these Hindi subtitles and review the chart between 2:00 and 3:00.”
- “Extract this strategy and prepare an explicitly labeled XAUUSD adaptation for backtesting.”

A local visual review:

```bash
python3 watch-video/scripts/review_local.py /path/to/video.mp4 --out /path/to/new-review --every 10 --height 720
```

The output folder must be new. Inspect the saved frames before claiming visual review. Timestamped captions are not independent audio verification; sampled frames do not establish continuous viewing. No live trading is authorized by these skills.

## Validation

Run helper tests separately:

```bash
python3 -m unittest discover -s youtube-content/scripts -p 'test_*.py'
python3 -m unittest discover -s youtube-trading-research/scripts -p 'test_*.py'
python3 -m unittest discover -s watch-video/scripts -p 'test_*.py'
python3 -m unittest discover -s tests -p 'test_*.py'
```

Caption tests mock API responses. Local visual tests use synthetic silent clips and require FFmpeg. Live access to every website, ASR accuracy and a new trading backtest are not established by these tests.

See [SOURCES.md](SOURCES.md) for upstream credits and the boundary of this public package.
