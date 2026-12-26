#!/usr/bin/env python3
"""Caption-track selection with explicit language provenance for the Any Video workflow."""
import argparse
from datetime import datetime, timezone
import json
import re
from urllib.parse import parse_qs, urlsplit

ALIASES = {'hindi': 'hi', 'हिन्दी': 'hi', 'हिंदी': 'hi', 'arabic': 'ar', 'العربية': 'ar', 'عربي': 'ar', 'english': 'en'}
YOUTUBE_HOSTS = {'youtube.com', 'www.youtube.com', 'm.youtube.com', 'music.youtube.com', 'youtube-nocookie.com', 'www.youtube-nocookie.com'}
ID_PATTERN = re.compile(r'[A-Za-z0-9_-]{11}')


def normalize_language(value):
    code = value.strip().lower().replace('_', '-')
    return ALIASES.get(code, code)


def extract_video_id(value):
    value = value.strip()
    if ID_PATTERN.fullmatch(value):
        return value
    parsed = urlsplit(value if '://' in value else 'https://' + value)
    if parsed.scheme not in {'http', 'https'} or parsed.username or parsed.password:
        raise ValueError('A public YouTube locator or video ID is required')
    host = (parsed.hostname or '').lower()
    components = parsed.path.strip('/').split('/')
    candidate = ''
    if host in {'youtu.be', 'www.youtu.be'} and len(components) == 1:
        candidate = components[0]
    elif host in YOUTUBE_HOSTS:
        if components == ['watch']:
            candidate = parse_qs(parsed.query).get('v', [''])[0]
        elif len(components) == 2 and components[0] in {'shorts', 'embed', 'live'}:
            candidate = components[1]
    if not ID_PATTERN.fullmatch(candidate):
        raise ValueError('Invalid YouTube locator; use the general video route for other sites')
    return candidate


def select_track(tracks, languages=None):
    if not tracks:
        raise ValueError('No caption tracks are available')
    if languages:
        for language in languages:
            wanted = normalize_language(language)
            exact = [t for t in tracks if normalize_language(t.language_code) == wanted]
            regional = [] if '-' in wanted else [t for t in tracks if normalize_language(t.language_code).startswith(wanted + '-')]
            candidates = exact or regional
            if candidates:
                return sorted(candidates, key=lambda t: bool(t.is_generated))[0], 'requested_language'
        raise ValueError('Requested captions unavailable. Available: ' + ', '.join(t.language_code for t in tracks))
    generated = next((t for t in tracks if t.is_generated), None)
    if generated is None:
        return tracks[0], 'first_available_track'
    candidates = [t for t in tracks if t.language_code == generated.language_code]
    return sorted(candidates, key=lambda t: bool(t.is_generated))[0], 'auto_generated_language_hint'


def track_metadata(track):
    return {key: getattr(track, key) for key in ('language', 'language_code', 'is_generated')}


def fetch_transcript(video_id, languages=None, list_only=False):
    from youtube_transcript_api import YouTubeTranscriptApi
    tracks = list(YouTubeTranscriptApi().list(extract_video_id(video_id)))
    generated_codes = {t.language_code for t in tracks if t.is_generated}
    result = dict(video_id=video_id, source_url='https://www.youtube.com/watch?v=' + video_id,
                  retrieved_at_utc=datetime.now(timezone.utc).isoformat(),
                  spoken_language_verification='not_checked', original_language_code=None,
                  available_languages=[track_metadata(t) for t in tracks], caption_selection_warnings=[])
    if len(generated_codes) > 1:
        result['caption_selection_warnings'].append('Several generated languages are available. Auto-dub captions may be included; their order does not identify original speech.')
    if list_only:
        return result
    chosen, selection = select_track(tracks, languages)
    segments = [dict(start=s.start, duration=s.duration, text=s.text) for s in chosen.fetch()]
    if not any(item['text'].strip() for item in segments):
        raise ValueError('Caption track contains no text')
    result.update(track_metadata(chosen))
    result.update(segments=segments, selection=selection, translated_by_helper=False)
    return result


def format_timestamp(value):
    whole_seconds = int(value)
    hours = whole_seconds // 3600
    minute_seconds = whole_seconds % 3600
    prefix = str(hours) + ':' if hours else ''
    minutes = f'{minute_seconds // 60:02d}' if hours else str(minute_seconds // 60)
    return prefix + minutes + f':{minute_seconds % 60:02d}'


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('url')
    cli.add_argument('-l', '--language')
    cli.add_argument('--list-languages', action='store_true')
    cli.add_argument('-t', '--timestamps', action='store_true')
    cli.add_argument('--text-only', action='store_true')
    options = cli.parse_args()
    try:
        identity = extract_video_id(options.url)
        preferences = None
        if options.language and options.language.strip().lower() != 'auto':
            preferences = [normalize_language(code) for code in options.language.split(',') if code.strip()]
            if not preferences or 'auto' in preferences:
                raise ValueError('Choose language codes or auto alone')
        result = fetch_transcript(identity, preferences, options.list_languages)
        if not options.list_languages:
            cues = result['segments']
            result['segment_count'] = len(cues)
            result['caption_end_seconds'] = max(cue['start'] + cue['duration'] for cue in cues)
            result['duration'] = format_timestamp(result['caption_end_seconds'])
            result['full_text'] = ' '.join(cue['text'] for cue in cues)
            timed = '\n'.join(format_timestamp(cue['start']) + ' ' + cue['text'] for cue in cues)
            if options.timestamps:
                result['timestamped_text'] = timed
            if options.text_only:
                print(timed if options.timestamps else result['full_text'])
                return
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except Exception as error:
        print(json.dumps({'error_type': type(error).__name__, 'error': str(error)}, ensure_ascii=False))
        raise SystemExit(1)


if __name__ == '__main__':
    main()
