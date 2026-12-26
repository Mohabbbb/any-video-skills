#!/usr/bin/env python3
"""Create local video frames, contact sheets and optional subtitle evidence. No downloads."""
import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import re
import shutil
import subprocess


def positive(value):
    number = float(value)
    if not math.isfinite(number) or number <= 0:
        raise argparse.ArgumentTypeError('Must be finite and greater than zero')
    return number


def run(argv):
    return subprocess.run(argv, check=True, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def checksum(path):
    digest = hashlib.sha256()
    with path.open('rb') as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def review(source, output, every=10.0, height=720, start=0.0, end=None, max_frames=120, subtitles=None, language=None):
    source = Path(source).expanduser().resolve()
    output = Path(output).expanduser().resolve()
    if not source.is_file() or source.suffix.lower() not in {'.mp4', '.webm', '.mov', '.mkv', '.avi', '.m4v', '.mpeg', '.mpg'}:
        raise ValueError('Provide an existing local video file; website URLs and playlists use the connected/browser workflow')
    if not math.isfinite(every) or every <= 0 or not math.isfinite(start) or start < 0:
        raise ValueError('Invalid sample interval or start')
    if end is not None and (not math.isfinite(end) or end <= start):
        raise ValueError('End must be finite and after start')
    if not 64 <= height <= 2160 or not 1 <= max_frames <= 1000:
        raise ValueError('Height must be 64–2160; frame limit 1–1000')
    for executable in ('ffmpeg', 'ffprobe'):
        if not shutil.which(executable):
            raise ValueError(f'{executable} is required; no tools were installed')
    if output.exists():
        raise FileExistsError(f'Output already exists; choose a new run folder: {output}')
    # file/pipe only prevents network protocols inside a locally supplied container.
    raw = run(['ffprobe', '-v', 'error', '-protocol_whitelist', 'file,pipe', '-show_format', '-show_streams', '-of', 'json', str(source)])
    info = json.loads(raw.stdout)
    streams = [s for s in info.get('streams', []) if s.get('codec_type') == 'video' and not s.get('disposition', {}).get('attached_pic')]
    if not streams:
        raise ValueError('No usable video stream')
    reported_duration = info.get('format', {}).get('duration')
    duration = float(reported_duration) if reported_duration else None
    if duration is not None and not math.isfinite(duration):
        duration = None
    if duration is not None and start >= duration:
        raise ValueError('Start is beyond reported duration')
    subrecord = None
    if subtitles:
        spec = importlib.util.spec_from_file_location('subtitle_helper', Path(__file__).with_name('normalize_subtitles.py'))
        helper = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(helper)
        subrecord = helper.normalize(subtitles, language, source.name)
    output.mkdir(parents=True, exist_ok=False)
    (output/'frames').mkdir()
    (output/'sheets').mkdir()
    (output/'metadata.json').write_text(json.dumps(info, indent=2, ensure_ascii=False)+'\n')
    interval_end = end if end is not None else duration
    selection = f'gte(t,{start})'
    if interval_end is not None:
        selection += f'*lt(t,{interval_end})'
    selection += f'*(isnan(prev_selected_t)+gte(t-prev_selected_t,{every}))'
    filters = f"setpts=PTS-STARTPTS,select='{selection}',scale=-2:{height},showinfo"
    command = ['ffmpeg', '-hide_banner', '-nostdin', '-loglevel', 'info', '-n', '-protocol_whitelist', 'file,pipe', '-i', str(source), '-map', f'0:{streams[0]["index"]}', '-an', '-sn', '-dn', '-vf', filters, '-fps_mode', 'vfr', '-frames:v', str(max_frames), str(output/'frames/frame_%05d.jpg')]
    extracted = run(command)
    # showinfo may log a lookahead frame; associate only written frame indexes.
    stamps = {}
    for line in extracted.stderr.splitlines():
        match = re.search(r'\bn:\s*(\d+)\s+pts:.*?pts_time:([\d.eE+\-]+)', line)
        if 'showinfo' in line and match:
            stamps[int(match.group(1))] = float(match.group(2))
    files = sorted((output/'frames').glob('frame_*.jpg'))
    if not files or any(i not in stamps for i in range(len(files))):
        raise ValueError('Could not pair extracted frames with actual decoded timestamps; run folder retained for inspection')
    evidence = [{'id': f'V{i+1:03d}', 'file': str(file.relative_to(output)), 'decoded_time_seconds': stamps[i], 'sheet': f'sheets/sheet_{i//16+1:03d}.png', 'row': (i%16)//4+1, 'column': i%4+1, 'review_status': 'not_checked'} for i, file in enumerate(files)]
    run(['ffmpeg', '-hide_banner', '-nostdin', '-loglevel', 'error', '-n', '-start_number', '1', '-i', str(output/'frames/frame_%05d.jpg'), '-vf', 'scale=320:-2,tile=4x4:padding=6:color=black', '-frames:v', str(math.ceil(len(files)/16)), str(output/'sheets/sheet_%03d.png')])
    sheets = sorted((output/'sheets').glob('sheet_*.png'))
    if len(sheets) != math.ceil(len(files)/16):
        raise ValueError('Contact sheet count mismatch')
    if subrecord:
        (output/'captions.json').write_text(json.dumps(subrecord, ensure_ascii=False, indent=2)+'\n')
    record = {'schema_version': 1, 'source_file': source.name, 'source_sha256': checksum(source), 'has_audio': any(s.get('codec_type') == 'audio' for s in info.get('streams', [])), 'audio_review': 'not_checked', 'transcript_status': 'provided_subtitles_unverified' if subrecord else 'not_provided', 'timebase': 'seconds relative to first decoded video frame (PTS-STARTPTS)', 'subtitle_alignment': 'not_verified' if subrecord else 'not_applicable', 'requested_window': {'start': start, 'end': end}, 'sample_interval_seconds': every, 'frame_count': len(files), 'frame_limit': max_frames, 'frame_limit_reached': len(files) == max_frames, 'reported_duration_seconds': duration, 'frames': evidence}
    (output/'evidence.json').write_text(json.dumps(record, ensure_ascii=False, indent=2)+'\n')
    lines = ['# Video evidence review', '', f'Source: {source.name}', f'Extracted {len(files)} sampled frames. Visual review and audio listening are not yet performed.', 'Timestamps are decoded video-relative times, not inferred from sample indexes. Subtitle alignment is unverified.', 'A reached frame cap means this may be only partial coverage.', '', '| ID | Decoded seconds | Frame | Sheet row/column |', '|---|---:|---|---|']
    for item in evidence:
        lines.append(f'| {item["id"]} | {item["decoded_time_seconds"]:.6f} | [{Path(item["file"]).name}]({item["file"]}) | [{item["row"]}/{item["column"]}]({item["sheet"]}) |')
    (output/'WATCH.md').write_text('\n'.join(lines)+'\n')
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source')
    parser.add_argument('--out', required=True)
    parser.add_argument('--every', type=positive, default=10.0)
    parser.add_argument('--height', type=int, default=720)
    parser.add_argument('--start', type=float, default=0.0)
    parser.add_argument('--end', type=float)
    parser.add_argument('--max-frames', type=int, default=120)
    parser.add_argument('--subtitles')
    parser.add_argument('--language')
    args = parser.parse_args()
    try:
        record = review(args.source, args.out, args.every, args.height, args.start, args.end, args.max_frames, args.subtitles, args.language)
        print(json.dumps({'frame_count': record['frame_count'], 'output': str(Path(args.out).resolve()), 'transcript_status': record['transcript_status']}))
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        detail = exc.stderr[-1500:] if isinstance(exc, subprocess.CalledProcessError) and exc.stderr else str(exc)
        parser.exit(1, detail+'\n')


if __name__ == '__main__':
    main()
