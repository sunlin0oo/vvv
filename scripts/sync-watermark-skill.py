"""Compare or update a local installation from the repository's watermark skill."""
import argparse
from hashlib import sha256
from pathlib import Path
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'skills/video-watermark-removal'


def sync(destination, backups, *, apply):
    """Only manage the skill entry, reference documents and Python template."""
    dest = destination.resolve()
    if dest.name != SOURCE.name or dest == SOURCE or destination.is_symlink():
        raise ValueError('Choose a separate video-watermark-removal installation directory.')
    if not dest.is_dir():
        raise ValueError('Choose an existing installation directory.')
    files = [Path('SKILL.md'), Path('scripts/pipeline_template.py')]
    files.extend(sorted(p.relative_to(SOURCE) for p in (SOURCE / 'references').glob('*.md')))
    before = {}
    expected = {}
    for name in files:
        src, target = SOURCE / name, dest / name
        for path in (src, target):
            if path.is_symlink() or path.resolve() != path or (path.exists() and not path.is_file()):
                raise ValueError(f'Expected a regular file without redirects: {path}')
        expected[name] = src.read_bytes()
        if target.exists():
            before[name] = target.read_bytes()
    changes = [name for name in files if expected[name] != before.get(name)]
    if changes:
        print('Changed files:', ', '.join(map(str, changes)))
        if not apply:
            return False
        backups.mkdir(parents=True, exist_ok=True)
        backup = Path(tempfile.mkdtemp(prefix='watermark-', dir=backups))
        print('Backup:', backup)
        for name, data in before.items():
            saved = backup / name
            saved.parent.mkdir(parents=True, exist_ok=True)
            saved.write_bytes(data)
            if saved.read_bytes() != data:
                raise OSError(f'Backup verification failed for {name}')
        # Update the entry last so new routes have targets when they become visible.
        for name in reversed(changes):
            target = dest / name
            target.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as stage:
                stage.write(expected[name])
            staged = Path(stage.name)
            try:
                if (target.read_bytes() if target.exists() else None) != before.get(name):
                    raise OSError(f'Installation changed during sync: {target}')
                staged.replace(target)
            finally:
                staged.unlink(missing_ok=True)
    for name, data in expected.items():
        if sha256((dest / name).read_bytes()).digest() != sha256(data).digest():
            raise OSError(f'Installed copy differs: {name}')
    print(f'Verified {len(files)} files by SHA-256.')
    return True


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', type=Path, help='Existing video-watermark-removal directory')
    parser.add_argument('--apply', action='store_true', help='Back up managed files and update the installed copy')
    args = parser.parse_args()
    try:
        matched = sync(args.destination, ROOT / '.work/skill-backups', apply=args.apply)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    raise SystemExit(0 if matched else 1)
