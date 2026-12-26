#!/usr/bin/env python3
"""Normalize UTF-8 SRT/WebVTT cues without fetching media or modifying inputs."""
import argparse
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

STAMP = r'(?:\d{2,}:)?\d{2}:\d{2}[.,]\d{3}'
TIMING = re.compile(rf'^({STAMP})\s+-->\s+({STAMP})(?:\s+.*)?$')


def seconds(value):
    parts = value.replace(',', '.').split(':')
    hours, minutes, sec = (int(parts[0]), int(parts[1]), float(parts[2])) if len(parts) == 3 else (0, int(parts[0]), float(parts[1]))
    if minutes >= 60 or sec >= 60:
        raise ValueError(f'Invalid timestamp: {value}')
    return hours * 3600 + minutes * 60 + sec


def parse_subtitles(text):
    text = text.lstrip('\ufeff').replace('\r\n', '\n').replace('\r', '\n').strip()
    if not text:
        raise ValueError('Empty subtitle file')
    is_vtt = bool(re.match(r'^WEBVTT(?:[ \t].*)?(?:\n|$)', text))
    blocks = re.split(r'\n[ \t]*\n', text)
    if is_vtt:
        header = blocks.pop(0)
        if '-->' in header:
            raise ValueError('WebVTT header must be separated from cues by a blank line')
    segments = []
    previous_start = -1.0
    for block in blocks:
        lines = block.splitlines()
        if is_vtt and re.match(r'^(NOTE(?:[ \t].*)?|STYLE|REGION)$', lines[0]):
            continue
        timing_index = 0 if TIMING.fullmatch(lines[0].strip()) else 1
        if timing_index >= len(lines):
            raise ValueError('Cue has no timing line')
        match = TIMING.fullmatch(lines[timing_index].strip())
        if not match:
            raise ValueError(f'Malformed cue timing: {lines[timing_index]}')
        start, end = map(seconds, match.groups())
        if end <= start or start < previous_start:
            raise ValueError('Cue ends before/at its start or is out of chronological order')
        payload = '\n'.join(lines[timing_index + 1:])
        if not payload.strip():
            raise ValueError('Cue has no text')
        segments.append({'start': start, 'duration': round(end-start, 6), 'text': payload})
        previous_start = start
    if not segments:
        raise ValueError('No subtitle cues found')
    return ('vtt' if is_vtt else 'srt'), segments


def normalize(path, language=None, source=None):
    raw = Path(path).read_bytes()
    kind, segments = parse_subtitles(raw.decode('utf-8-sig'))
    return {
        'schema_version': 1, 'source_locator': source, 'subtitle_file': Path(path).name,
        'subtitle_sha256': hashlib.sha256(raw).hexdigest(), 'format': kind,
        'retrieved_at_utc': datetime.now(timezone.utc).isoformat(),
        'language_code': language, 'language_label_origin': 'caller' if language else 'unknown',
        'spoken_language_verification': 'not_checked', 'caption_origin': 'provided_subtitle',
        'is_generated': None, 'translated_by_helper': False, 'timebase': 'subtitle_relative',
        'source_offset_seconds': None, 'segments': segments, 'segment_count': len(segments),
        'caption_end_seconds': max(s['start'] + s['duration'] for s in segments),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    parser.add_argument('--language', help='Caller-supplied language code; not detected')
    parser.add_argument('--source', help='Source locator recorded only; never fetched')
    parser.add_argument('--output', type=Path, help='New JSON file; refuses overwrite')
    args = parser.parse_args()
    try:
        result = normalize(args.input, args.language, args.source)
        payload = json.dumps(result, ensure_ascii=False, indent=2) + '\n'
        if args.output:
            with args.output.open('x', encoding='utf-8') as handle:
                handle.write(payload)
        else:
            print(payload, end='')
    except (OSError, UnicodeError, ValueError) as exc:
        parser.exit(1, json.dumps({'error_type': type(exc).__name__, 'error': str(exc)}, ensure_ascii=False) + '\n')


if __name__ == '__main__':
    main()
