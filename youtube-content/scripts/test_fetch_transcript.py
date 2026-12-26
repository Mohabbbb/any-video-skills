import contextlib
import importlib.util
import io
import json
import unittest
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

spec = importlib.util.spec_from_file_location('helper', Path(__file__).with_name('fetch_transcript.py'))
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)


def track(code, generated=False, text='caption'):
    return SimpleNamespace(language_code=code, language=code,
                           is_generated=generated,
                           fetch=Mock(return_value=[SimpleNamespace(text=text, start=1.25, duration=2.5)]))


class MultilingualTests(unittest.TestCase):
    def test_youtube_urls_and_id(self):
        for value in ['9RcaFbmzE6U', 'https://youtu.be/9RcaFbmzE6U?t=10', 'https://www.youtube.com/watch?v=9RcaFbmzE6U', 'youtube.com/shorts/9RcaFbmzE6U', 'https://www.youtube-nocookie.com/embed/9RcaFbmzE6U']:
            self.assertEqual(helper.extract_video_id(value), '9RcaFbmzE6U')

    def test_non_youtube_and_invalid_urls_rejected(self):
        for value in ['https://example.com/watch?v=9RcaFbmzE6U', 'https://youtube.com.evil.example/watch?v=9RcaFbmzE6U', 'https://youtube.com/watch?v=short', 'https://youtu.be/9RcaFbmzE6Uextra', 'ftp://youtube.com/watch?v=9RcaFbmzE6U']:
            with self.subTest(value=value), self.assertRaises(ValueError):
                helper.extract_video_id(value)

    def test_source_hint_over_english_manual(self):
        en, hi = track('en'), track('hi', True)
        self.assertIs(helper.select_track([en, hi])[0], hi)

    def test_manual_in_same_language(self):
        generated, manual = track('ar', True), track('ar')
        self.assertIs(helper.select_track([generated, manual])[0], manual)

    def test_explicit_order_over_generation_type(self):
        en, hi = track('en'), track('hi', True)
        self.assertIs(helper.select_track([en, hi], ['Hindi', 'en'])[0], hi)

    def test_alias_and_region(self):
        ar = track('ar-SA')
        self.assertIs(helper.select_track([ar], ['العربية'])[0], ar)
        self.assertEqual(helper.normalize_language('हिंदी'), 'hi')

    def test_other_language(self):
        ta = track('ta')
        self.assertIs(helper.select_track([ta])[0], ta)

    def test_missing_language_is_not_silent_fallback(self):
        with self.assertRaisesRegex(ValueError, 'Available: en'):
            helper.select_track([track('en')], ['hi'])

    def test_no_tracks(self):
        with self.assertRaisesRegex(ValueError, 'No caption tracks'):
            helper.select_track([])

    def test_unicode_json_metadata_and_timestamps(self):
        for code, text in [('hi', 'कीमत ऊपर बंद हो'), ('ar', 'يغلق السعر أعلى المستوى')]:
            with self.subTest(code=code), patch('youtube_transcript_api.YouTubeTranscriptApi') as api:
                api.return_value.list.return_value = [track(code, True, text)]
                out = io.StringIO()
                with patch('sys.argv', ['helper', '0KC2BQBxNq8', '--language', code, '--timestamps']), contextlib.redirect_stdout(out):
                    helper.main()
                result = json.loads(out.getvalue())
                self.assertEqual(result['language_code'], code)
                self.assertEqual(result['full_text'], text)
                self.assertIn(text, out.getvalue())
                self.assertEqual(result['segments'][0]['start'], 1.25)
                self.assertTrue(result['is_generated'])
                self.assertFalse(result['translated_by_helper'])
                self.assertIn(text, result['timestamped_text'])
                self.assertEqual(result['spoken_language_verification'], 'not_checked')
                self.assertEqual(result['source_url'], 'https://www.youtube.com/watch?v=0KC2BQBxNq8')
                self.assertIsNotNone(datetime.fromisoformat(result['retrieved_at_utc']).tzinfo)

    def test_list_does_not_fetch_text(self):
        ar = track('ar')
        with patch('youtube_transcript_api.YouTubeTranscriptApi') as api:
            api.return_value.list.return_value = [ar]
            result = helper.fetch_transcript('0KC2BQBxNq8', list_only=True)
            self.assertEqual(result['available_languages'][0]['language_code'], 'ar')
            ar.fetch.assert_not_called()

    def test_empty_text_fails(self):
        with patch('youtube_transcript_api.YouTubeTranscriptApi') as api:
            api.return_value.list.return_value = [track('hi', text=' ')]
            with self.assertRaisesRegex(ValueError, 'no text'):
                helper.fetch_transcript('0KC2BQBxNq8')

    def test_multiple_generated_languages_do_not_imply_original(self):
        with patch('youtube_transcript_api.YouTubeTranscriptApi') as api:
            api.return_value.list.return_value = [track('ar', True), track('hi', True)]
            result = helper.fetch_transcript('0KC2BQBxNq8')
            self.assertIsNone(result['original_language_code'])
            self.assertTrue(result['caption_selection_warnings'])
            self.assertEqual(result['spoken_language_verification'], 'not_checked')


if __name__ == '__main__':
    unittest.main()
