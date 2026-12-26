import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('local_review', Path(__file__).with_name('review_local.py'))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


@unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'), 'Requires ffmpeg/ffprobe')
class LocalReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name)
        cls.source = cls.root/'synthetic.mp4'
        subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-n', '-f', 'lavfi', '-i', 'testsrc2=size=320x180:rate=5:duration=3', '-an', '-c:v', 'mpeg4', str(cls.source)], check=True)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_actual_pts_and_saved_height(self):
        out = self.root/'actual'
        r = m.review(self.source, out, every=0.5, height=360)
        self.assertEqual([v['decoded_time_seconds'] for v in r['frames']], [0.0, 0.6, 1.2, 1.8, 2.4])
        self.assertFalse(r['has_audio'])
        self.assertEqual(r['audio_review'], 'not_checked')
        self.assertTrue(all(v['review_status'] == 'not_checked' for v in r['frames']))
        size = json.loads(m.run(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', str(out/r['frames'][0]['file'])]).stdout)
        self.assertEqual(size['streams'][0]['height'], 360)
        self.assertEqual(len(list((out/'sheets').glob('*.png'))), 1)

    def test_window_and_cap(self):
        r = m.review(self.source, self.root/'window', every=0.4, start=0.6, end=2, max_frames=2, height=180)
        self.assertEqual(r['frame_count'], 2)
        self.assertTrue(r['frame_limit_reached'])
        self.assertTrue(all(0.6 <= v['decoded_time_seconds'] < 2 for v in r['frames']))

    def test_subtitles_keep_language_and_uncertain_alignment(self):
        sub = self.root/'ar.srt'
        sub.write_text('1\n00:00:00,125 --> 00:00:02,000\nمرحبا')
        out = self.root/'subs'
        r = m.review(self.source, out, every=1, height=180, subtitles=sub, language='ar')
        record = json.loads((out/'captions.json').read_text())
        self.assertEqual(record['segments'][0]['start'], 0.125)
        self.assertEqual(record['segments'][0]['text'], 'مرحبا')
        self.assertEqual(r['subtitle_alignment'], 'not_verified')

    def test_existing_output_not_changed(self):
        out = self.root/'existing'
        out.mkdir()
        marker = out/'previous.txt'
        marker.write_text('preserve')
        with self.assertRaises(FileExistsError):
            m.review(self.source, out)
        self.assertEqual(marker.read_text(), 'preserve')
        self.assertEqual(len(list(out.iterdir())), 1)

    def test_reject_remote_and_invalid_parameters(self):
        for source, kwargs in [('https://example.com/video.mp4', {}), (self.source, {'every': 0}), (self.source, {'every': float('nan')}), (self.source, {'end': -1}), (self.source, {'start': 5}), (self.source, {'max_frames': 0})]:
            with self.subTest(source=source, kwargs=kwargs), self.assertRaises(ValueError):
                m.review(source, self.root/'invalid', **kwargs)
        self.assertFalse((self.root/'invalid').exists())


if __name__ == '__main__':
    unittest.main()
