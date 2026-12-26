#!/usr/bin/env python3
"""Install the three local skill folders; no network calls or dependency installation."""
import argparse
from datetime import datetime, timezone
from pathlib import Path
import shutil

SKILLS = ('watch-video', 'youtube-content', 'youtube-trading-research')


def install(source, destination, backup_existing=False):
    source, destination = Path(source).resolve(), Path(destination).expanduser().resolve()
    if destination == source or source in destination.parents:
        raise ValueError('Choose a skill directory outside this repository')
    for name in SKILLS:
        if not (source/name/'SKILL.md').is_file():
            raise ValueError(f'Missing skill: {name}')
        if (destination/name).exists() and not backup_existing:
            raise FileExistsError(f'Existing skill {name}; use --backup-existing to preserve and replace it')
    destination.mkdir(parents=True, exist_ok=True)
    backup = None
    if any((destination/name).exists() for name in SKILLS):
        backup = destination.parent/('any-video-backup-' + datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
        backup.mkdir(exist_ok=False)
    for name in SKILLS:
        target = destination/name
        if target.exists():
            shutil.move(str(target), str(backup/name))
        try:
            shutil.copytree(source/name, target, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
        except Exception:
            if target.exists():
                shutil.rmtree(target)
            if backup and (backup/name).exists():
                shutil.move(str(backup/name), str(target))
            raise
    return backup


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument('--target', choices=('claude', 'codex'), default='claude')
    choice.add_argument('--dest', type=Path)
    parser.add_argument('--backup-existing', action='store_true')
    args = parser.parse_args()
    dest = args.dest or Path.home()/('.' + args.target)/'skills'
    try:
        backup = install(Path(__file__).resolve().parent, dest, args.backup_existing)
        print(f'Installed {len(SKILLS)} skills in {dest}')
        if backup:
            print(f'Previous versions: {backup}')
    except (OSError, ValueError) as error:
        parser.exit(1, str(error)+'\n')


if __name__ == '__main__':
    main()
