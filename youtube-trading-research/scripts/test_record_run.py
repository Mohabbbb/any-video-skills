import argparse
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).with_name('record_run.py')
spec = importlib.util.spec_from_file_location('record_run', SCRIPT)
recorder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(recorder)


class RunRecordTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.data = self.root / 'bars.csv'
        self.data.write_text('date,close\n2026-01-01,100\n')
        self.manifest = self.root / 'runs' / 'before.json'
        self.args = argparse.Namespace(root=str(self.root), run_id='baseline-1',
            protocol_version='v1', phase='before', command='example command',
            artifact=['data=bars.csv'], output='runs/before.json')

    def test_snapshot_and_verify(self):
        recorder.snapshot(self.args)
        self.assertEqual(recorder.verify(self.manifest)['status'], 'verified')
        data = json.loads(self.manifest.read_text())
        self.assertEqual(data['artifacts'][0]['path'], 'bars.csv')

    def test_same_size_change_detected(self):
        recorder.snapshot(self.args)
        self.data.write_text(self.data.read_text().replace('100', '101'))
        result = recorder.verify(self.manifest)
        self.assertEqual(result['differences'][0]['status'], 'changed')

    def test_missing_input_detected(self):
        recorder.snapshot(self.args)
        self.data.unlink()
        self.assertEqual(recorder.verify(self.manifest)['status'], 'changed')

    def test_refuses_overwrite(self):
        recorder.snapshot(self.args)
        old = self.manifest.read_bytes()
        with self.assertRaises(FileExistsError):
            recorder.snapshot(self.args)
        self.assertEqual(self.manifest.read_bytes(), old)

    def test_no_partial_record_on_missing_artifact(self):
        self.args.artifact.append('code=missing.py')
        with self.assertRaises(ValueError):
            recorder.snapshot(self.args)
        self.assertFalse(self.manifest.exists())

    def test_command_is_never_executed(self):
        marker = self.root / 'MUST_NOT_EXIST'
        self.args.command = 'touch ' + str(marker)
        recorder.snapshot(self.args)
        self.assertFalse(marker.exists())
        self.assertEqual(json.loads(self.manifest.read_text())['command_record_only'], self.args.command)

    def test_output_outside_project_rejected(self):
        self.args.output = '../outside.json'
        with self.assertRaises(ValueError):
            recorder.snapshot(self.args)

    def test_duplicate_input_rejected(self):
        self.args.artifact.append('data=./bars.csv')
        with self.assertRaises(ValueError):
            recorder.snapshot(self.args)

    def test_cli_exit_codes(self):
        recorder.snapshot(self.args)
        command = [sys.executable, str(SCRIPT), 'verify', str(self.manifest)]
        self.assertEqual(subprocess.run(command, capture_output=True).returncode, 0)
        self.data.write_text('changed')
        self.assertEqual(subprocess.run(command, capture_output=True).returncode, 1)
        self.manifest.write_text('{}')
        self.assertEqual(subprocess.run(command, capture_output=True).returncode, 2)


if __name__ == '__main__':
    unittest.main()
