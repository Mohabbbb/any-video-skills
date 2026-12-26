import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('normalizer', Path(__file__).with_name('normalize_subtitles.py'))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class SubtitleTests(unittest.TestCase):
    def test_multilingual_bom_and_line_breaks(self):
        kind, cues = m.parse_subtitles('\ufeff1\r\n00:00:01,250 --> 00:00:03,500\r\nالسعر أعلى\r\nकीमत ऊपर\r\n')
        self.assertEqual(kind, 'srt')
        self.assertEqual(cues, [{'start': 1.25, 'duration': 2.25, 'text': 'السعر أعلى\nकीमत ऊपर'}])

    def test_vtt_settings_ids_and_metadata(self):
        kind, cues = m.parse_subtitles('WEBVTT\nLanguage: ar\n\nNOTE example\nskip\n\nSTYLE\n::cue { color: red; }\n\nREGION\nid:one\n\ncue-id\n00:01.250 --> 00:02.500 align:start\n<v Speaker>hello</v>')
        self.assertEqual(kind, 'vtt')
        self.assertEqual(cues[0]['text'], '<v Speaker>hello</v>')

    def test_overlap_preserved_and_max_end(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/'a.srt'
            p.write_text('1\n00:00:01,000 --> 00:00:10,000\na\n\n2\n00:00:02,000 --> 00:00:03,000\nb')
            r = m.normalize(p)
            self.assertEqual(r['caption_end_seconds'], 10)
            self.assertEqual(len(r['segments']), 2)
            self.assertIsNone(r['language_code'])
            self.assertEqual(r['subtitle_sha256'], hashlib.sha256(p.read_bytes()).hexdigest())

    def test_invalid_times_fail(self):
        for times in ['00:61:00,000 --> 01:02:00,000', '00:00:60,000 --> 00:01:02,000', '00:00:03,000 --> 00:00:02,000', '00:00:02,000 --> 00:00:02,000']:
            with self.subTest(times=times), self.assertRaises(ValueError):
                m.parse_subtitles('1\n'+times+'\nx')

    def test_unordered_rejected(self):
        with self.assertRaises(ValueError):
            m.parse_subtitles('1\n00:00:03,000 --> 00:00:04,000\nx\n\n2\n00:00:01,000 --> 00:00:02,000\ny')

    def test_empty_or_malformed_rejected(self):
        for text in ['', 'WEBVTT\n\nNOTE only', 'bad', '1\n00:00:01,000 --> 00:00:02,000', 'WEBVTT\n00:01.000 --> 00:02.000\nx']:
            with self.subTest(text=text), self.assertRaises(ValueError):
                m.parse_subtitles(text)

    def test_cli_records_provenance_and_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            p, out = Path(tmp)/'captions.vtt', Path(tmp)/'out.json'
            p.write_text('WEBVTT\n\n00:01.000 --> 00:02.000\nمرحبا')
            cmd = [sys.executable, str(Path(m.__file__)), str(p), '--language', 'ar', '--source', 'video.mp4', '--output', str(out)]
            first = subprocess.run(cmd, capture_output=True)
            self.assertEqual(first.returncode, 0, first.stderr)
            original = out.read_bytes()
            r = json.loads(original)
            self.assertEqual(r['source_locator'], 'video.mp4')
            self.assertEqual(r['language_label_origin'], 'caller')
            self.assertEqual(r['spoken_language_verification'], 'not_checked')
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
            self.assertEqual(out.read_bytes(), original)


if __name__ == '__main__':
    unittest.main()
