import importlib.util
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('installer', Path(__file__).resolve().parents[1]/'install.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class InstallTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.source = Path(self.tmp.name)/'source'
        self.target = Path(self.tmp.name)/'skills'
        for name in m.SKILLS:
            p = self.source/name/'SKILL.md'
            p.parent.mkdir(parents=True)
            p.write_text('new ' + name)

    def test_installs_only_skills(self):
        (self.source/'unrelated.txt').write_text('excluded')
        m.install(self.source, self.target)
        self.assertEqual(set(p.name for p in self.target.iterdir()), set(m.SKILLS))
        self.assertEqual((self.target/'watch-video/SKILL.md').read_text(), 'new watch-video')

    def test_existing_requires_backup_before_any_changes(self):
        existing = self.target/'youtube-content/SKILL.md'
        existing.parent.mkdir(parents=True)
        existing.write_text('previous')
        with self.assertRaises(FileExistsError):
            m.install(self.source, self.target)
        self.assertEqual(existing.read_text(), 'previous')
        self.assertFalse((self.target/'watch-video').exists())

    def test_backup_preserves_old_version(self):
        existing = self.target/'watch-video/SKILL.md'
        existing.parent.mkdir(parents=True)
        existing.write_text('previous')
        backup = m.install(self.source, self.target, True)
        self.assertEqual((backup/'watch-video/SKILL.md').read_text(), 'previous')
        self.assertEqual(existing.read_text(), 'new watch-video')

    def test_missing_source_and_nested_target_fail(self):
        with self.assertRaises(ValueError):
            m.install(self.source, self.source/'nested')
        (self.source/'youtube-content/SKILL.md').unlink()
        with self.assertRaises(ValueError):
            m.install(self.source, self.target)
        self.assertFalse(self.target.exists())


if __name__ == '__main__':
    unittest.main()
