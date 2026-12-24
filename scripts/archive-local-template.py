#!/usr/bin/env python3
"""Archive finalized local-only templates into assets/templates/.

Remotion templates produce self-contained `.vvv` packages (VVV format 1.0,
kind="project") that remain compatible with `vvv.py verify/inspect/unpack`.
Non-Remotion templates (e.g. Python/FFmpeg) produce standard `.zip` archives
carrying `ARCHIVE_META.json` and `integrity.json`.

All archives stay outside Git (under ignored `assets/templates/` by default),
exclude dependencies, caches, nested archives, local overrides and
download-only/personal audio, and preserve workspace root documentation under
`docs/` (or at archive root when `projectDir` is `"."`).
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import fnmatch
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import tempfile
import unicodedata
import zipfile
import zlib

ROOT = Path(__file__).resolve().parents[1]
VVV_SCRIPTS = ROOT / 'skills' / 'vvv' / 'scripts'
if str(VVV_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(VVV_SCRIPTS))

import vvv_package  # noqa: E402
import vvv_project  # noqa: E402

ARCHIVE_FORMAT = 'vvv-local-archive/1'
REGISTRY_VERSION = '1.0'
MANIFEST_VERSION = '1.0'
DEFAULT_OUTPUT_DIR = ROOT / 'assets' / 'templates'
DEFAULT_REGISTRY = DEFAULT_OUTPUT_DIR / 'registry.json'
DEFAULT_MANIFEST = DEFAULT_OUTPUT_DIR / 'manifest.json'
DEFAULT_WORK_ROOT = ROOT / '.work' / 'templates'
DEFAULT_KIT_LICENSES = ROOT / 'kits' / 'remotion' / 'package-licenses.json'

CHUNK_SIZE = 1024 * 1024
ZIP_TIME = (1980, 1, 1, 0, 0, 0)
TEMPLATE_ID_RE = re.compile(r'^[a-z0-9][a-z0-9-]*$')
HOST_ABS_PATH_RE = re.compile(r'(?:(?<![A-Za-z0-9])[A-Za-z]:[\\/]|/(?:Users|home)/[^\s/"]+|\\\\[^\\/\s]+\\)')
HTTP_URL_RE = re.compile(r'https?://[^\s"\']+')

# Mandatory non-bypassable exclusions.
EXCLUDED_DIRS = frozenset({
    'node_modules',
    'build',
    'dist',
    'out',
    '.remotion',
    '.git',
    '__pycache__',
    '.venv',
    '.voice_cache',
    '.cache',
    'scratch',
    'intake',
    'review',
    'delivery',
    'private-fonts',
})
EXCLUDED_DIR_PREFIXES = ('build-', 'backup-')
EXCLUDED_NAMES = frozenset({
    '.DS_Store',
    'Thumbs.db',
    '.env',
    'inputs.local.json',
})
EXCLUDED_FILE_SUFFIXES = (
    '.log',
    '.tmp',
    '.vvv',
    '.zip',
    '.7z',
    '.rar',
    '.tar',
    '.tar.gz',
    '.tgz',
)
EXCLUDED_GLOBS = (
    'public/music/mixkit-*.mp3',
    'public/sfx/mixkit-*.wav',
    'public/music/personal-*',
)
# Extensions that are already compressed; store without re-deflating.
STORED_SUFFIXES = frozenset({
    '.mp4',
    '.mov',
    '.mkv',
    '.webm',
    '.jpg',
    '.jpeg',
    '.png',
    '.webp',
    '.gif',
    '.woff2',
    '.woff',
    '.mp3',
    '.m4a',
    '.aac',
    '.ogg',
    '.flac',
})
# Stale package-level records dropped before repacking a Remotion bundle.
STRIP_TOP_FILES = frozenset({'mimetype', 'integrity.json', 'licenses.json'})
STRIP_TOP_DIRS = frozenset({'check', 'preview'})

LOCAL_BUNDLE_RULES = [
    {
        'id': 'local-template-docs',
        'kinds': ['project'],
        'match': ['docs/**'],
        'license': "Owner's material",
        'source': 'Local template workspace documentation',
        'redistribute': 'owner',
    },
    {
        'id': 'local-workspace-extras',
        'kinds': ['project'],
        'match': ['workspace-extras/**', 'tools/**'],
        'license': "Owner's material",
        'source': 'Local template helper scripts and extras',
        'redistribute': 'owner',
    },
    {
        'id': 'local-bundle-media',
        'kinds': ['project'],
        'match': ['public/**'],
        'license': "Owner's material",
        'source': 'Local self-contained template media',
        'redistribute': 'owner',
    },
    {
        'id': 'local-project-files',
        'kinds': ['project'],
        'match': ['**'],
        'license': "Owner's material",
        'source': 'Local self-contained template project file',
        'redistribute': 'owner',
    },
]
FORBIDDEN_RULE_IDS = ('mixkit-download-only', 'personal-songs')


class ArchiveError(ValueError):
    pass


def fail(code: str, message: str) -> None:
    raise ArchiveError(f'{code}: {message}')


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding='utf-8'))


def dump_bytes(value) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


def write_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f'.{path.name}.tmp')
    try:
        tmp.write_bytes(dump_bytes(value))
        os.replace(tmp, path)
    finally:
        if tmp.exists():
            tmp.unlink()


def nfc_member(name: str) -> str:
    return vvv_package.safe_member(unicodedata.normalize('NFC', name))


def file_digest_and_size(path: Path) -> tuple[str, int]:
    digest = hashlib.sha256()
    total = 0
    with path.open('rb') as handle:
        while True:
            chunk = handle.read(CHUNK_SIZE)
            if not chunk:
                break
            digest.update(chunk)
            total += len(chunk)
    return digest.hexdigest(), total


def item_digest_and_size(source: Path | bytes) -> tuple[str, int]:
    if isinstance(source, (bytes, bytearray)):
        data = bytes(source)
        return hashlib.sha256(data).hexdigest(), len(data)
    return file_digest_and_size(source)


def glob_match(path: str, pattern: str) -> bool:
    return vvv_package.glob_match(path, pattern)


def is_excluded_dir(name: str) -> bool:
    return name in EXCLUDED_DIRS or any(name.startswith(prefix) for prefix in EXCLUDED_DIR_PREFIXES)


def is_excluded_filename(name: str) -> bool:
    if name in EXCLUDED_NAMES or name.startswith('.env.'):
        return True
    lower = name.lower()
    return any(lower.endswith(suffix) for suffix in EXCLUDED_FILE_SUFFIXES)


def exclusion_reason(relative: str, extra_excludes: list[str] | tuple[str, ...] = (), *, allow_report: bool = False) -> str | None:
    """Return a short reason if `relative` must be excluded, else None."""
    parts = relative.split('/')
    if allow_report and len(parts) == 2 and parts[0] == 'out' and parts[1].endswith('.report.json'):
        return None
    for part in parts[:-1]:
        if is_excluded_dir(part):
            return f'dir:{part}'
    filename = parts[-1]
    if is_excluded_filename(filename):
        return f'file:{filename}'
    for pattern in EXCLUDED_GLOBS:
        if glob_match(relative, pattern):
            return f'glob:{pattern}'
    for pattern in extra_excludes:
        if glob_match(relative, pattern) or fnmatch.fnmatchcase(relative, pattern):
            return f'extra:{pattern}'
    return None


def resolve_under(base: Path, rel: str, label: str) -> Path:
    if not isinstance(rel, str) or not rel or '\\' in rel or '\0' in rel:
        fail('INVALID_CONFIG', f'{label} must be a non-empty POSIX relative path: {rel!r}')
    if Path(rel).is_absolute() or re.match(r'^[A-Za-z]:', rel):
        fail('INVALID_CONFIG', f'{label} must be relative: {rel!r}')
    if rel != '.':
        for part in rel.rstrip('/').split('/'):
            if part in ('', '.', '..'):
                fail('INVALID_CONFIG', f'{label} contains invalid segment: {rel!r}')
    base_resolved = base.resolve()
    target = (base / rel) if rel != '.' else base
    if target.is_symlink():
        fail('PACK_SYMLINK', f'{label}: {rel}')
    resolved = target.resolve()
    if resolved != base_resolved and base_resolved not in resolved.parents:
        fail('UNSAFE_PATH', f'{label} escapes workspace: {rel}')
    return target


def normalize_entry(raw: dict) -> dict:
    tid = raw.get('id')
    if not isinstance(tid, str) or not TEMPLATE_ID_RE.fullmatch(tid):
        fail('INVALID_CONFIG', f'Invalid template id: {tid!r}')
    engine = raw.get('engine', 'remotion')
    if engine not in ('remotion', 'python', 'generic'):
        fail('INVALID_CONFIG', f'{tid}: unsupported engine {engine!r}')
    category = raw.get('category')
    if not isinstance(category, str) or not category.strip():
        fail('INVALID_CONFIG', f'{tid}: missing category')
    workspace = raw.get('workspace')
    if not isinstance(workspace, str) or not workspace.strip():
        fail('INVALID_CONFIG', f'{tid}: missing workspace')
    project_dir = raw.get('projectDir', 'project')
    if not isinstance(project_dir, str) or not project_dir.strip():
        fail('INVALID_CONFIG', f'{tid}: invalid projectDir')
    version = raw.get('version', '1.0.0')
    if not isinstance(version, str) or not vvv_package.SEMVER.fullmatch(version):
        fail('INVALID_CONFIG', f'{tid}: version must be semver, got {version!r}')
    root_docs = raw.get('rootDocs', [])
    extra_dirs = raw.get('extraDirs', [])
    extra_excludes = raw.get('extraExcludes', [])
    if not all(isinstance(v, list) and all(isinstance(x, str) for x in v) for v in (root_docs, extra_dirs, extra_excludes)):
        fail('INVALID_CONFIG', f'{tid}: rootDocs/extraDirs/extraExcludes must be string lists')
    normalized = {
        'id': tid,
        'category': category,
        'workspace': workspace.replace('\\', '/').rstrip('/'),
        'projectDir': project_dir.replace('\\', '/').rstrip('/') or '.',
        'engine': engine,
        'version': version,
        'rootDocs': [d.replace('\\', '/').lstrip('./') for d in root_docs],
        'extraDirs': [d.replace('\\', '/').strip('/') for d in extra_dirs],
        'extraExcludes': [p.replace('\\', '/') for p in extra_excludes],
    }
    if raw.get('entry'):
        normalized['entry'] = str(raw['entry']).replace('\\', '/')
    return normalized


def load_registry(registry_path: Path) -> list[dict]:
    if not registry_path.is_file():
        return []
    data = read_json(registry_path)
    entries = data.get('templates')
    if not isinstance(entries, list):
        fail('INVALID_REGISTRY', f'{registry_path}: expected "templates" list')
    seen = set()
    result = []
    for raw in entries:
        entry = normalize_entry(raw)
        if entry['id'] in seen:
            fail('INVALID_REGISTRY', f"Duplicate template id: {entry['id']}")
        seen.add(entry['id'])
        result.append(entry)
    return result


def load_manifest(manifest_path: Path) -> dict:
    if not manifest_path.is_file():
        return {'version': MANIFEST_VERSION, 'templates': {}}
    data = read_json(manifest_path)
    if not isinstance(data.get('templates'), dict):
        return {'version': MANIFEST_VERSION, 'templates': {}}
    return data


def archive_filename(entry: dict) -> str:
    ext = '.vvv' if entry['engine'] == 'remotion' else '.zip'
    return entry['id'] + ext


def resolve_workspace(entry: dict, root: Path) -> Path:
    ws = Path(entry['workspace'])
    if not ws.is_absolute():
        ws = root / ws
    return ws


def walk_clean_files(
    root_dir: Path,
    *,
    prefix: str = '',
    extra_excludes: list[str] | tuple[str, ...] = (),
    strip_package_records: bool = False,
    allow_out_reports: bool = False,
) -> tuple[dict[str, Path], dict[str, int]]:
    """Collect regular files under `root_dir`, rejecting symlinks and recording exclusions."""
    collected: dict[str, Path] = {}
    excluded_counts: dict[str, int] = {}

    if not root_dir.is_dir():
        fail('SOURCE_MISSING', f'Directory does not exist: {root_dir}')

    def bump(reason: str) -> None:
        excluded_counts[reason] = excluded_counts.get(reason, 0) + 1

    def walk(current: Path) -> None:
        for child in sorted(current.iterdir(), key=lambda p: p.name):
            rel = child.relative_to(root_dir).as_posix()
            if child.is_symlink():
                # Only allow skipping excluded dirs/files? Safer: reject symlinks inside included trees.
                # If a directory itself is excluded (e.g. node_modules symlink), check dir exclusion first?
                # No: reject all symlinks inside source trees except excluded build/cache dirs.
                if child.is_dir() and is_excluded_dir(child.name):
                    bump(f'dir:{child.name}')
                    continue
                fail('PACK_SYMLINK', rel)
            if child.is_dir():
                if strip_package_records and '/' not in rel and rel in STRIP_TOP_DIRS:
                    bump(f'strip:{rel}')
                    continue
                if rel == 'out' and allow_out_reports:
                    for item in sorted(child.iterdir(), key=lambda p: p.name):
                        item_rel = item.relative_to(root_dir).as_posix()
                        if item.is_symlink():
                            fail('PACK_SYMLINK', item_rel)
                        if item.is_file() and item.name.endswith('.report.json'):
                            collected[nfc_member(prefix + item_rel)] = item
                        else:
                            bump('dir:out')
                    continue
                if is_excluded_dir(child.name):
                    bump(f'dir:{child.name}')
                    continue
                walk(child)
            elif child.is_file():
                if strip_package_records and '/' not in rel and rel in STRIP_TOP_FILES:
                    bump(f'strip:{rel}')
                    continue
                reason = exclusion_reason(rel, extra_excludes, allow_report=False)
                if reason is not None:
                    bump(reason)
                    continue
                collected[nfc_member(prefix + rel)] = child

    walk(root_dir)
    return collected, excluded_counts


def load_download_records_safe(project_dir: Path) -> list[dict]:
    sources_path = project_dir / 'public' / 'music' / 'sources.json'
    if not sources_path.is_file():
        return []
    try:
        return vvv_project.download_records(project_dir)
    except Exception:
        data = read_json(sources_path)
        tracks = data.get('tracks') if isinstance(data, dict) else []
        return [t for t in tracks if isinstance(t, dict) and t.get('distribution') == 'download' and t.get('file')]


def collect_entry_sources(entry: dict, root: Path) -> tuple[dict[str, Path], dict[str, int], list[dict]]:
    """Collect clean source Paths for `entry`, plus exclusion stats and download metadata."""
    workspace = resolve_workspace(entry, root)
    if not workspace.is_dir():
        fail('SOURCE_MISSING', f"Workspace does not exist: {workspace}")
    project_dir = resolve_under(workspace, entry['projectDir'], 'projectDir')
    is_remotion = entry['engine'] == 'remotion'

    files, excluded = walk_clean_files(
        project_dir,
        extra_excludes=entry['extraExcludes'],
        strip_package_records=is_remotion,
        allow_out_reports=is_remotion,
    )

    downloads: list[dict] = []
    if is_remotion:
        inputs_path = project_dir / 'inputs.json'
        inputs = read_json(inputs_path) if inputs_path.is_file() else {}
        refs = set(vvv_package.strings(inputs.get('props', {})))
        for record in load_download_records_safe(project_dir):
            try:
                dl_rel = vvv_project.download_path(record)
            except Exception:
                continue
            member_path = 'public/' + dl_rel
            if files.pop(member_path, None) is not None:
                excluded['download-only'] = excluded.get('download-only', 0) + 1
            if dl_rel in refs or inputs.get('template') in record.get('templates', []):
                if isinstance(record.get('url'), str) and isinstance(record.get('sha256'), str):
                    downloads.append({
                        'path': member_path,
                        'url': record['url'],
                        'bytes': record.get('bytes', 0),
                        'sha256': record['sha256'],
                        'title': record.get('title'),
                        'author': record.get('author'),
                        'license': record.get('license'),
                        'source': record.get('source'),
                    })

    # Root docs: copy into docs/ when projectDir != ".", verify presence at root when projectDir == ".".
    for doc in entry['rootDocs']:
        doc_path = resolve_under(workspace, doc, 'rootDoc')
        if not doc_path.is_file():
            fail('SOURCE_MISSING', f"Declared rootDoc does not exist: {doc_path}")
        if entry['projectDir'] == '.':
            member = nfc_member(doc)
            if member not in files:
                fail('EXCLUDED_DOC', f"Declared rootDoc was excluded: {doc}")
        else:
            member = nfc_member('docs/' + doc)
            files[member] = doc_path

    # Extra workspace dirs: copy into workspace-extras/<dir>/.
    for extra in entry['extraDirs']:
        extra_path = resolve_under(workspace, extra, 'extraDir')
        if not extra_path.is_dir():
            fail('SOURCE_MISSING', f"Declared extraDir does not exist: {extra_path}")
        extra_files, extra_excl = walk_clean_files(
            extra_path,
            prefix=f'workspace-extras/{extra}/',
            extra_excludes=entry['extraExcludes'],
        )
        files.update(extra_files)
        for reason, count in extra_excl.items():
            excluded[reason] = excluded.get(reason, 0) + count

    return files, excluded, downloads


def compute_source_fingerprint(entry: dict, files: dict[str, Path]) -> str:
    digest = hashlib.sha256()
    digest.update(b'config\0')
    digest.update(dump_bytes(entry))
    for name in sorted(files, key=lambda p: p.encode('utf-8')):
        file_sha, file_size = file_digest_and_size(files[name])
        digest.update(name.encode('utf-8'))
        digest.update(b'\0')
        digest.update(str(file_size).encode('ascii'))
        digest.update(b'\0')
        digest.update(bytes.fromhex(file_sha))
    return digest.hexdigest()


LOCAL_ARCHIVE_NOTE = 'Local self-contained archive (owner-only, not for public redistribution).'


def is_strictly_forbidden_rule(rule: dict) -> bool:
    if rule.get('id') in FORBIDDEN_RULE_IDS:
        return True
    matches = rule.get('match') or []
    return any(isinstance(m, str) and ('mixkit-' in m or 'personal-' in m) for m in matches)


def build_license_rules(project_dir: Path) -> list[dict]:
    raw_rules: list[dict] = []
    project_rules_path = project_dir / 'package-licenses.json'
    if project_rules_path.is_file():
        data = read_json(project_rules_path)
        if isinstance(data.get('rules'), list):
            raw_rules.extend(data['rules'])
    default_rules = read_json(DEFAULT_KIT_LICENSES)['rules'] if DEFAULT_KIT_LICENSES.is_file() else []
    if not raw_rules:
        raw_rules.extend(default_rules)
    else:
        present_ids = {r.get('id') for r in raw_rules if isinstance(r, dict)}
        prepend = [r for r in default_rules if r.get('id') in FORBIDDEN_RULE_IDS and r.get('id') not in present_ids]
        raw_rules = prepend + raw_rules

    rules: list[dict] = []
    for item in raw_rules:
        if not isinstance(item, dict):
            continue
        rule = dict(item)
        if rule.get('redistribute') is False and not is_strictly_forbidden_rule(rule):
            rule['redistribute'] = 'owner'
            rule['kinds'] = ['project']
            existing_note = str(rule.get('note', '')).strip()
            rule['note'] = f'{existing_note} {LOCAL_ARCHIVE_NOTE}'.strip() if existing_note else LOCAL_ARCHIVE_NOTE
        rules.append(rule)

    existing_ids = {r.get('id') for r in rules}
    for local_rule in LOCAL_BUNDLE_RULES:
        if local_rule['id'] not in existing_ids:
            rules.append(local_rule)
    return rules


def prepare_remotion_archive(
    entry: dict,
    root: Path,
    source_files: dict[str, Path],
    downloads: list[dict],
) -> tuple[dict[str, Path | bytes], list[str]]:
    workspace = resolve_workspace(entry, root)
    project_dir = resolve_under(workspace, entry['projectDir'], 'projectDir')

    items: dict[str, Path | bytes] = dict(source_files)
    # Drop generated files that we replace with normalized versions.
    raw_vvv = read_json(project_dir / 'vvv.json') if (project_dir / 'vvv.json').is_file() else {}
    pkg_json = read_json(project_dir / 'package.json') if (project_dir / 'package.json').is_file() else {}
    existing_agents = (project_dir / 'AGENTS.md').read_bytes() if (project_dir / 'AGENTS.md').is_file() else None

    runtime_version = (
        (raw_vvv.get('runtime') or {}).get('version')
        or (raw_vvv.get('profile') or {}).get('version')
        or (pkg_json.get('dependencies') or {}).get('remotion')
    )
    manifest = {
        'vvvFormat': vvv_package.FORMAT,
        'kind': 'project',
        'id': entry['id'],
        'version': entry['version'],
        **{k: v for k, v in raw_vvv.items() if k not in ('vvvFormat', 'kind', 'id', 'version', 'profile', 'downloads', 'runtime')},
        'entry': entry.get('entry') or raw_vvv.get('entry') or 'src/index.tsx',
        'inputs': raw_vvv.get('inputs') or 'inputs.json',
        'assets': raw_vvv.get('assets') or 'assets.json',
        'runtime': {'engine': 'remotion', 'version': runtime_version},
        'downloads': downloads,
    }
    schema_errors = vvv_package.validate_manifest_schema(manifest)
    if schema_errors:
        fail('MANIFEST_SCHEMA', '; '.join(schema_errors[:8]))

    items['vvv.json'] = dump_bytes(manifest)
    items['mimetype'] = vvv_package.MIMETYPE.encode('ascii')
    agents_bytes = vvv_package.agents_text(
        manifest,
        'PROJECT.md' if 'PROJECT.md' in items else None,
        packaged=True,
    )
    if entry['rootDocs'] or entry['extraDirs']:
        extra_lines = ['', '## Template documentation', '']
        for doc in entry['rootDocs']:
            extra_lines.append(f'- `docs/{doc}`')
        for extra in entry['extraDirs']:
            extra_lines.append(f'- `workspace-extras/{extra}/`')
        extra_lines.append('')
        agents_bytes = agents_bytes.rstrip(b'\n') + b'\n' + '\n'.join(extra_lines).encode('utf-8')
    items['AGENTS.md'] = vvv_package.project_agents(existing_agents, agents_bytes)
    items.setdefault('CLAUDE.md', b'@AGENTS.md\n')

    # Assign licenses using streaming-safe rules; forbid download-only/personal audio.
    rules = build_license_rules(project_dir)
    mapping: dict[str, str] = {}
    problems: list[str] = []
    for member in sorted(items):
        if member in ('mimetype', 'integrity.json', 'licenses.json'):
            continue
        rule = vvv_package.license_for(member, rules, 'project')
        if rule is None:
            problems.append(f'{member}: no license rule')
        elif rule.get('redistribute') is False:
            problems.append(f'{member}: {rule["id"]} forbids redistribution')
        else:
            mapping[member] = rule['id']
    if problems:
        fail('PACK_LICENSE', '; '.join(problems[:12]))
    used_ids = sorted(set(mapping.values()))
    items['licenses.json'] = dump_bytes({
        'vvvFormat': vvv_package.FORMAT,
        'rules': [r for r in rules if r['id'] in used_ids],
        'files': mapping,
    })

    # Stream SHA-256 & byte size for integrity.json.
    integrity: dict[str, dict] = {}
    for member in sorted(items):
        if member in ('mimetype', 'integrity.json'):
            continue
        sha, size = item_digest_and_size(items[member])
        integrity[member] = {'bytes': size, 'sha256': sha}
    items['integrity.json'] = dump_bytes({
        'vvvFormat': vvv_package.FORMAT,
        'algorithm': 'sha256',
        'files': integrity,
    })

    order = ['mimetype', 'vvv.json'] + sorted(p for p in items if p not in ('mimetype', 'vvv.json'))
    return items, order


def prepare_generic_archive(
    entry: dict,
    source_files: dict[str, Path],
) -> tuple[dict[str, Path | bytes], list[str]]:
    items: dict[str, Path | bytes] = dict(source_files)
    meta = {
        'format': ARCHIVE_FORMAT,
        'id': entry['id'],
        'category': entry['category'],
        'engine': entry['engine'],
        'version': entry['version'],
        'entry': entry.get('entry'),
        'rootDocs': entry['rootDocs'],
        'fileCount': len(source_files),
    }
    items['ARCHIVE_META.json'] = dump_bytes(meta)
    integrity: dict[str, dict] = {}
    for member in sorted(items):
        if member == 'integrity.json':
            continue
        sha, size = item_digest_and_size(items[member])
        integrity[member] = {'bytes': size, 'sha256': sha}
    items['integrity.json'] = dump_bytes({
        'format': ARCHIVE_FORMAT,
        'algorithm': 'sha256',
        'files': integrity,
    })
    order = ['ARCHIVE_META.json'] + sorted(p for p in items if p != 'ARCHIVE_META.json')
    return items, order


def compress_type_for(member: str) -> int:
    if member == 'mimetype':
        return zipfile.ZIP_STORED
    suffix = PurePosixPath(member).suffix.lower()
    return zipfile.ZIP_STORED if suffix in STORED_SUFFIXES else zipfile.ZIP_DEFLATED


def write_streaming_zip(items: dict[str, Path | bytes], order: list[str], dest: Path) -> None:
    with zipfile.ZipFile(dest, 'w') as archive:
        for member in order:
            info = zipfile.ZipInfo(member, date_time=ZIP_TIME)
            info.external_attr = (stat.S_IFREG | 0o644) << 16
            info.create_system = 3
            ctype = compress_type_for(member)
            info.compress_type = ctype
            source = items[member]
            if isinstance(source, (bytes, bytearray)):
                archive.writestr(info, bytes(source), compresslevel=None if ctype == zipfile.ZIP_STORED else 6)
            else:
                with source.open('rb') as src_handle, archive.open(info, 'w') as dst_handle:
                    # ZipExtFile in 'w' mode uses info.compress_type; stream in 1 MB chunks.
                    while True:
                        chunk = src_handle.read(CHUNK_SIZE)
                        if not chunk:
                            break
                        dst_handle.write(chunk)


def find_host_paths(text: str) -> list[str]:
    hits: list[str] = []
    for line in text.splitlines():
        cleaned = HTTP_URL_RE.sub('', line)
        if HOST_ABS_PATH_RE.search(cleaned):
            hits.append(line.strip()[:140])
            if len(hits) >= 5:
                break
    return hits


def check_hygiene_and_contract(
    archive_path: Path,
    *,
    is_vvv: bool,
    entry: dict | None = None,
) -> list[dict]:
    checks: list[dict] = []

    def add(code: str, ok: bool, message: str) -> None:
        checks.append({'code': code, 'status': 'passed' if ok else 'failed', 'message': message})

    with zipfile.ZipFile(archive_path) as archive:
        names = [info.filename for info in archive.infolist()]
        name_set = set(names)

        # 1. Blacklist scan (allowing out/*.report.json for Remotion .vvv).
        bad_blacklisted = []
        for name in names:
            reason = exclusion_reason(name, allow_report=is_vvv)
            if reason is not None:
                bad_blacklisted.append(f'{name} ({reason})')
        add(
            'EXCLUSIONS',
            not bad_blacklisted,
            'No excluded directories, caches, local overrides, nested archives, or download-only audio.'
            if not bad_blacklisted else f'Forbidden entries present: {bad_blacklisted[:8]}',
        )

        # 2. Required runtime entries.
        if is_vvv:
            manifest = json.loads(archive.read('vvv.json').decode('utf-8'))
            entry_file = manifest.get('entry', 'src/index.tsx')
            required = ['package.json', 'package-lock.json', 'inputs.json', 'assets.json', entry_file, 'AGENTS.md']
            missing = [req for req in required if req not in name_set]
            add(
                'RUNTIME_FILES',
                not missing,
                'All required Remotion runtime files are present.'
                if not missing else f'Missing required runtime files: {missing}',
            )
            host_hits = []
            for target in ('inputs.json', 'package.json'):
                if target in name_set:
                    found = find_host_paths(archive.read(target).decode('utf-8', errors='replace'))
                    host_hits.extend(f'{target}: {h}' for h in found)
            add(
                'HOST_PATHS',
                not host_hits,
                'No hardcoded host absolute paths in inputs.json or package.json.'
                if not host_hits else f'Host absolute paths found: {host_hits[:5]}',
            )
        else:
            meta = json.loads(archive.read('ARCHIVE_META.json').decode('utf-8'))
            declared_entry = meta.get('entry')
            if declared_entry:
                add(
                    'RUNTIME_FILES',
                    declared_entry in name_set,
                    f'Entry file {declared_entry} is present.'
                    if declared_entry in name_set else f'Missing entry file: {declared_entry}',
                )

        # 3. Root docs presence when entry metadata is known.
        if entry is not None and entry.get('rootDocs'):
            expected_docs = [
                doc if entry['projectDir'] == '.' else f'docs/{doc}'
                for doc in entry['rootDocs']
            ]
            missing_docs = [doc for doc in expected_docs if doc not in name_set]
            add(
                'ROOT_DOCS',
                not missing_docs,
                f'All {len(expected_docs)} declared root docs are present.'
                if not missing_docs else f'Missing declared root docs: {missing_docs}',
            )

    return checks


def verify_generic_zip(path: Path) -> dict:
    checks: list[dict] = []

    def add(code: str, ok: bool, message: str) -> None:
        checks.append({'code': code, 'status': 'passed' if ok else 'failed', 'message': message})

    if not path.is_file() or path.is_symlink():
        fail('PACKAGE_MISSING', str(path))
    try:
        archive = zipfile.ZipFile(path)
    except (OSError, RuntimeError, NotImplementedError, zipfile.BadZipFile) as error:
        return {'status': 'failed', 'checks': [{'code': 'CONTAINER', 'status': 'failed', 'message': str(error)}]}

    with archive:
        infos = archive.infolist()
        names = [i.filename for i in infos]
        unsafe = []
        for info in infos:
            try:
                vvv_package.safe_member(info.filename)
            except vvv_package.PackageError as error:
                unsafe.append(str(error))
            mode = info.external_attr >> 16
            ftype = stat.S_IFMT(mode)
            if info.is_dir():
                unsafe.append(f'DIRECTORY: {info.filename}')
            elif ftype not in (0, stat.S_IFREG):
                unsafe.append(f'NON_REGULAR: {info.filename}')
            if stat.S_ISLNK(mode):
                unsafe.append(f'SYMLINK: {info.filename}')
            if info.flag_bits & 0x1:
                unsafe.append(f'ENCRYPTED: {info.filename}')
        folded = [n.casefold() for n in names]
        if len(set(folded)) != len(folded):
            unsafe.append('DUPLICATE: case-insensitive duplicate entry')
        regular = {i.filename for i in infos if not i.is_dir()}
        for name in sorted(regular):
            parts = name.split('/')
            for idx in range(1, len(parts)):
                prefix = '/'.join(parts[:idx])
                if prefix in regular:
                    unsafe.append(f'PREFIX_CONFLICT: {prefix} and {name}')
                    break
        add('PATHS', not unsafe, 'All entries are safe POSIX relative files.' if not unsafe else '; '.join(unsafe[:8]))
        if unsafe:
            return {'status': 'failed', 'checks': checks}

        meta = None
        try:
            meta = json.loads(archive.read('ARCHIVE_META.json').decode('utf-8'))
        except (KeyError, ValueError, UnicodeDecodeError, OSError, zipfile.BadZipFile, zlib.error, EOFError):
            meta = None
        meta_ok = isinstance(meta, dict) and meta.get('format') == ARCHIVE_FORMAT and isinstance(meta.get('id'), str)
        add('META', meta_ok, 'ARCHIVE_META.json is valid.' if meta_ok else 'ARCHIVE_META.json is missing or invalid.')

        integrity = None
        try:
            integrity = json.loads(archive.read('integrity.json').decode('utf-8'))
        except (KeyError, ValueError, UnicodeDecodeError, OSError, zipfile.BadZipFile, zlib.error, EOFError):
            integrity = None
        listed = integrity.get('files') if isinstance(integrity, dict) and isinstance(integrity.get('files'), dict) else None
        bad = []
        actual = set()
        if listed is not None:
            for info in infos:
                if info.filename == 'integrity.json':
                    continue
                actual.add(info.filename)
                try:
                    digest = hashlib.sha256()
                    size = 0
                    with archive.open(info) as handle:
                        while True:
                            chunk = handle.read(CHUNK_SIZE)
                            if not chunk:
                                break
                            digest.update(chunk)
                            size += len(chunk)
                    rec = listed.get(info.filename)
                    if not (isinstance(rec, dict) and rec.get('bytes') == size and rec.get('sha256') == digest.hexdigest()):
                        bad.append(info.filename)
                except (OSError, RuntimeError, zipfile.BadZipFile, zlib.error, EOFError):
                    bad.append(info.filename)
            missing = sorted(set(listed) - actual)
        else:
            missing = []
        int_ok = listed is not None and not bad and not missing
        add(
            'INTEGRITY',
            int_ok,
            'Every file matches integrity.json.' if int_ok else f'Bad: {bad[:8]}; missing: {missing[:8]}',
        )
        summary = {
            'kind': 'local-zip',
            'id': meta.get('id') if isinstance(meta, dict) else None,
            'version': meta.get('version') if isinstance(meta, dict) else None,
            'engine': meta.get('engine') if isinstance(meta, dict) else None,
            'files': len(actual),
            'bytes': path.stat().st_size,
        }
    failed = any(c['status'] == 'failed' for c in checks)
    return {'status': 'failed' if failed else 'passed', 'package': summary, 'checks': checks}


def verify_archive(path: Path, *, entry: dict | None = None) -> dict:
    if entry is not None:
        is_vvv = entry['engine'] == 'remotion'
    else:
        is_vvv = path.suffix.lower() == '.vvv'
        if not is_vvv and path.is_file():
            try:
                with zipfile.ZipFile(path) as zf:
                    is_vvv = 'mimetype' in zf.namelist() and 'vvv.json' in zf.namelist()
            except zipfile.BadZipFile:
                is_vvv = False

    report = vvv_package.verify_package(path) if is_vvv else verify_generic_zip(path)
    if report['status'] == 'passed':
        hygiene = check_hygiene_and_contract(path, is_vvv=is_vvv, entry=entry)
        report['checks'].extend(hygiene)
        if any(c['status'] == 'failed' for c in hygiene):
            report['status'] = 'failed'
    return report


def pack_entry(
    entry: dict,
    *,
    root: Path,
    output_dir: Path,
    manifest: dict,
    force: bool = False,
    dry_run: bool = False,
) -> dict:
    source_files, excluded, downloads = collect_entry_sources(entry, root)
    source_sha = compute_source_fingerprint(entry, source_files)
    filename = archive_filename(entry)
    dest = output_dir / filename
    prev = manifest.get('templates', {}).get(entry['id'])

    if (
        not force
        and not dry_run
        and isinstance(prev, dict)
        and prev.get('sourceSha256') == source_sha
        and prev.get('archive') == filename
        and dest.is_file()
        and prev.get('bytes') == dest.stat().st_size
    ):
        return {
            'id': entry['id'],
            'status': 'skipped',
            'reason': 'UP_TO_DATE',
            'archive': str(dest),
            'bytes': dest.stat().st_size,
        }

    total_bytes = sum(p.stat().st_size for p in source_files.values())
    if dry_run:
        return {
            'id': entry['id'],
            'status': 'dry-run',
            'archive': str(dest),
            'engine': entry['engine'],
            'sourceFiles': len(source_files),
            'unpackedBytes': total_bytes,
            'downloads': len(downloads),
            'excluded': excluded,
            'rootDocs': entry['rootDocs'],
        }

    output_dir.mkdir(parents=True, exist_ok=True)
    if entry['engine'] == 'remotion':
        items, order = prepare_remotion_archive(entry, root, source_files, downloads)
    else:
        items, order = prepare_generic_archive(entry, source_files)

    fd, tmp_name = tempfile.mkstemp(prefix=f'.{filename}.', suffix='.tmp', dir=output_dir)
    os.close(fd)
    tmp_path = Path(tmp_name)
    try:
        write_streaming_zip(items, order, tmp_path)
        report = verify_archive(tmp_path, entry=entry)
        if report['status'] != 'passed':
            failed = [f"{c['code']}: {c['message']}" for c in report['checks'] if c['status'] == 'failed']
            fail('VERIFY_FAILED', f"{entry['id']}: " + '; '.join(failed))
        archive_sha, archive_bytes = file_digest_and_size(tmp_path)
        os.replace(tmp_path, dest)
    finally:
        if tmp_path.exists():
            tmp_path.unlink()

    record = {
        'id': entry['id'],
        'category': entry['category'],
        'engine': entry['engine'],
        'version': entry['version'],
        'archive': filename,
        'sourceSha256': source_sha,
        'archiveSha256': archive_sha,
        'bytes': archive_bytes,
        'fileCount': len(items),
        'rootDocs': entry['rootDocs'],
        'downloads': len(downloads),
        'updatedAt': datetime.now(timezone.utc).isoformat(timespec='seconds'),
    }
    manifest.setdefault('templates', {})[entry['id']] = record
    return {
        'id': entry['id'],
        'status': 'packed',
        'archive': str(dest),
        'bytes': archive_bytes,
        'fileCount': len(items),
        'downloads': len(downloads),
        'excluded': excluded,
        'archiveSha256': archive_sha,
    }


def discover_unregistered(work_root: Path, entries: list[dict], root: Path) -> list[str]:
    if not work_root.is_dir():
        return []
    registered_workspaces = set()
    for entry in entries:
        registered_workspaces.add(resolve_workspace(entry, root).resolve())
    unregistered = []
    for cat in sorted(work_root.iterdir(), key=lambda p: p.name):
        if not cat.is_dir():
            continue
        for tpl in sorted(cat.iterdir(), key=lambda p: p.name):
            if not tpl.is_dir():
                continue
            if tpl.resolve() not in registered_workspaces:
                unregistered.append(f'{cat.name}/{tpl.name}')
    return unregistered


def compute_status(entries: list[dict], manifest: dict, *, root: Path, output_dir: Path, work_root: Path) -> dict:
    rows = []
    for entry in entries:
        filename = archive_filename(entry)
        dest = output_dir / filename
        prev = manifest.get('templates', {}).get(entry['id'])
        if not dest.is_file():
            state = 'MISSING'
            reason = 'Archive file not found'
        else:
            try:
                source_files, _, _ = collect_entry_sources(entry, root)
                source_sha = compute_source_fingerprint(entry, source_files)
                if (
                    isinstance(prev, dict)
                    and prev.get('sourceSha256') == source_sha
                    and prev.get('archive') == filename
                    and prev.get('bytes') == dest.stat().st_size
                ):
                    state = 'UP_TO_DATE'
                    reason = 'Matches manifest'
                else:
                    state = 'STALE'
                    reason = 'Source or config changed'
            except ArchiveError as error:
                state = 'ERROR'
                reason = str(error)
        rows.append({
            'id': entry['id'],
            'category': entry['category'],
            'engine': entry['engine'],
            'version': entry['version'],
            'archive': filename,
            'status': state,
            'bytes': dest.stat().st_size if dest.is_file() else None,
            'reason': reason,
        })
    unregistered = discover_unregistered(work_root, entries, root)
    return {'status': 'passed', 'templates': rows, 'unregistered': unregistered}


def register_entry(registry_path: Path, args) -> dict:
    entries = load_registry(registry_path)
    raw = {
        'id': args.reg_id,
        'category': args.category,
        'workspace': args.workspace,
        'projectDir': args.project_dir,
        'engine': args.engine,
        'version': args.version,
        'rootDocs': args.root_doc or [],
        'extraDirs': args.extra_dir or [],
        'extraExcludes': args.extra_exclude or [],
    }
    if args.entry:
        raw['entry'] = args.entry
    entry = normalize_entry(raw)
    updated = [e for e in entries if e['id'] != entry['id']]
    updated.append(entry)
    updated.sort(key=lambda e: (e['category'], e['id']))
    write_json(registry_path, {'version': REGISTRY_VERSION, 'templates': updated})
    return {'status': 'registered', 'registry': str(registry_path), 'entry': entry}


def main(argv=None) -> int:
    if hasattr(sys.stdout, 'reconfigure'):
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except (OSError, ValueError):
            pass

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT, help='Repository root.')
    parser.add_argument('--registry', type=Path, default=None, help='Path to registry.json.')
    parser.add_argument('--manifest', type=Path, default=None, help='Path to manifest.json.')
    parser.add_argument('--output-dir', type=Path, default=None, help='Archive output directory.')
    parser.add_argument('--work-root', type=Path, default=None, help='Local templates root for discovery.')

    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--status', action='store_true', help='Show archive status and unregistered workspaces.')
    mode.add_argument('--all', action='store_true', help='Pack all registered templates.')
    mode.add_argument('--id', action='append', dest='ids', help='Pack one or more registered template IDs.')
    mode.add_argument('--verify', type=Path, help='Verify a single .vvv or .zip archive.')
    mode.add_argument('--verify-all', action='store_true', help='Verify all registered template archives.')
    mode.add_argument('--register', action='store_true', help='Add or update a template in registry.json.')

    parser.add_argument('--force', action='store_true', help='Repack even if UP_TO_DATE.')
    parser.add_argument('--dry-run', action='store_true', help='Report files and sizes without writing archives.')

    # Registration options
    parser.add_argument('--reg-id', help='Template ID for --register.')
    parser.add_argument('--category', help='Category slug for --register.')
    parser.add_argument('--workspace', help='Workspace path relative to repo root for --register.')
    parser.add_argument('--project-dir', default='project', help='Project subdir relative to workspace (default: project).')
    parser.add_argument('--engine', default='remotion', choices=('remotion', 'python', 'generic'))
    parser.add_argument('--version', default='1.0.0', help='Semantic version for --register.')
    parser.add_argument('--entry', help='Entry file for non-Remotion templates.')
    parser.add_argument('--root-doc', action='append', help='Workspace root doc to preserve (repeatable).')
    parser.add_argument('--extra-dir', action='append', help='Workspace extra dir to include (repeatable).')
    parser.add_argument('--extra-exclude', action='append', help='Extra POSIX glob exclusion (repeatable).')

    args = parser.parse_args(argv)
    root = args.root.expanduser().resolve()
    output_dir = (args.output_dir or (root / 'assets' / 'templates')).expanduser().resolve()
    registry_path = (args.registry or (output_dir / 'registry.json')).expanduser().resolve()
    manifest_path = (args.manifest or (output_dir / 'manifest.json')).expanduser().resolve()
    work_root = (args.work_root or (root / '.work' / 'templates')).expanduser().resolve()

    try:
        if args.register:
            for req in ('reg_id', 'category', 'workspace'):
                if not getattr(args, req):
                    fail('INVALID_ARGUMENTS', f'--register requires --{req.replace("_", "-")}')
            result = register_entry(registry_path, args)
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0

        if args.verify:
            target = args.verify.expanduser().resolve()
            entries = load_registry(registry_path)
            matched = next((e for e in entries if archive_filename(e) == target.name), None)
            report = verify_archive(target, entry=matched)
            print(json.dumps(report, ensure_ascii=False, indent=2))
            return 0 if report['status'] == 'passed' else 1

        entries = load_registry(registry_path)
        manifest = load_manifest(manifest_path)

        if args.status:
            report = compute_status(entries, manifest, root=root, output_dir=output_dir, work_root=work_root)
            print(json.dumps(report, ensure_ascii=False, indent=2))
            return 0

        if args.verify_all:
            results = []
            any_fail = False
            for entry in entries:
                path = output_dir / archive_filename(entry)
                if not path.is_file():
                    results.append({'id': entry['id'], 'status': 'failed', 'error': f'MISSING: {path.name}'})
                    any_fail = True
                    continue
                report = verify_archive(path, entry=entry)
                failed = [c for c in report['checks'] if c['status'] == 'failed']
                results.append({
                    'id': entry['id'],
                    'archive': path.name,
                    'status': report['status'],
                    'bytes': path.stat().st_size,
                    **({'failed': failed} if failed else {}),
                })
                if report['status'] != 'passed':
                    any_fail = True
            print(json.dumps({'status': 'failed' if any_fail else 'passed', 'results': results}, ensure_ascii=False, indent=2))
            return 1 if any_fail else 0

        if args.all:
            targets = entries
        else:
            by_id = {e['id']: e for e in entries}
            unknown = [tid for tid in args.ids if tid not in by_id]
            if unknown:
                fail('UNKNOWN_TEMPLATE', f'Not in registry.json: {unknown}')
            targets = [by_id[tid] for tid in args.ids]

        results = []
        for entry in targets:
            res = pack_entry(entry, root=root, output_dir=output_dir, manifest=manifest, force=args.force, dry_run=args.dry_run)
            results.append(res)
            if res['status'] == 'packed' and not args.dry_run:
                manifest['version'] = MANIFEST_VERSION
                write_json(manifest_path, manifest)
        print(json.dumps({'status': 'passed', 'results': results}, ensure_ascii=False, indent=2))
        return 0
    except (ArchiveError, vvv_package.PackageError, OSError, ValueError, KeyError) as error:
        print(json.dumps({'status': 'failed', 'error': str(error)}, ensure_ascii=False, indent=2))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
