#!/usr/bin/env python3
"""Snapshot explicit research files or verify them later. Never execute commands."""

import argparse
import hashlib
import json
import platform
import re
import sys
from datetime import datetime, timezone
from pathlib import Path


def fingerprint(path):
    with path.open('rb') as stream:
        before = path.stat()
        digest = hashlib.sha256()
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
        after = path.stat()
    if (before.st_size, before.st_mtime_ns, before.st_ino) != (
            after.st_size, after.st_mtime_ns, after.st_ino):
        raise ValueError(f'File changed during capture: {path}')
    return {'size_bytes': after.st_size, 'sha256': digest.hexdigest()}


def resolve_file(root, value):
    path = Path(value).expanduser()
    return (path if path.is_absolute() else root / path).resolve()


def snapshot(args):
    root = Path(args.root).expanduser().resolve(strict=True)
    if not root.is_dir():
        raise ValueError('Project root must be a directory')
    output = resolve_file(root, args.output)
    if not output.is_relative_to(root):
        raise ValueError('Output must be inside the selected project root')
    if output.exists():
        raise FileExistsError(f'Refusing to overwrite {output}')
    artifacts = []
    seen = set()
    for item in args.artifact:
        role, separator, value = item.partition('=')
        if not separator or not re.fullmatch(r'[a-z][a-z0-9_-]*', role) or not value:
            raise ValueError('Each artifact must be role=path, with a lowercase role')
        path = resolve_file(root, value)
        if path == output:
            raise ValueError('Output cannot also be an input artifact')
        if not path.is_file():
            raise ValueError(f'Artifact is not a regular file: {path}')
        if (role, path) in seen:
            raise ValueError(f'Duplicate artifact: {role}={path}')
        seen.add((role, path))
        # External files are explicit inputs; keep absolute locators for verification.
        locator = str(path.relative_to(root)) if path.is_relative_to(root) else str(path)
        artifacts.append({'role': role, 'path': locator, **fingerprint(path)})
    record = {
        'schema_version': 1,
        'run_id': args.run_id,
        'protocol_version': args.protocol_version,
        'phase': args.phase,
        'captured_at_utc': datetime.now(timezone.utc).isoformat(),
        'project_root': str(root),
        'command_record_only': args.command,
        'recorder_python': platform.python_version(),
        'artifacts': artifacts,
        'scope': 'File integrity only; not a backtest, source-parity or performance assessment.',
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    # Exclusive create preserves prior run records, including concurrent creations.
    with output.open('x', encoding='utf-8') as stream:
        json.dump(record, stream, ensure_ascii=False, indent=2)
        stream.write('\n')
    return {'status': 'recorded', 'manifest': str(output), 'artifacts': len(artifacts)}


def verify(manifest):
    record = json.loads(Path(manifest).expanduser().read_text(encoding='utf-8'))
    if not isinstance(record, dict) or record.get('schema_version') != 1:
        raise ValueError('Unsupported manifest schema')
    root = Path(record['project_root'])
    if not root.is_absolute():
        raise ValueError('Manifest root must be absolute')
    artifacts = record.get('artifacts')
    if not isinstance(artifacts, list) or not artifacts:
        raise ValueError('Manifest must contain artifacts')
    differences = []
    for artifact in artifacts:
        path = resolve_file(root, artifact['path'])
        expected = {'size_bytes': artifact['size_bytes'], 'sha256': artifact['sha256']}
        if (not isinstance(expected['size_bytes'], int) or expected['size_bytes'] < 0
                or not isinstance(expected['sha256'], str)
                or not re.fullmatch(r'[a-f0-9]{64}', expected['sha256'])):
            raise ValueError('Invalid artifact fingerprint')
        try:
            actual = fingerprint(path)
            if actual != expected:
                differences.append({'path': str(path), 'status': 'changed'})
        except (OSError, ValueError) as error:
            differences.append({'path': str(path), 'status': 'unavailable', 'error': str(error)})
    return {'status': 'changed' if differences else 'verified',
            'artifacts_checked': len(artifacts), 'differences': differences}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest='action', required=True)
    capture = actions.add_parser('snapshot')
    capture.add_argument('--root', required=True)
    capture.add_argument('--run-id', required=True)
    capture.add_argument('--protocol-version', required=True)
    capture.add_argument('--phase', choices=['before', 'after'], required=True)
    capture.add_argument('--command', required=True, help='Recorded as text; never executed')
    capture.add_argument('--artifact', action='append', required=True, help='role=path; repeat as needed')
    capture.add_argument('--output', required=True)
    check = actions.add_parser('verify')
    check.add_argument('manifest')
    args = parser.parse_args()
    try:
        result = snapshot(args) if args.action == 'snapshot' else verify(args.manifest)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(json.dumps({'status': 'error', 'error': str(error)}, ensure_ascii=False))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if result['status'] == 'changed' else 0


if __name__ == '__main__':
    sys.exit(main())
