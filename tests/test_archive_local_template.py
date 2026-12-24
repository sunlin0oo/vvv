"""Offline tests for scripts/archive-local-template.py."""
from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'scripts' / 'archive-local-template.py'
VVV_SCRIPTS = ROOT / 'skills' / 'vvv' / 'scripts'
sys.path.insert(0, str(VVV_SCRIPTS))

import vvv_package  # noqa: E402


def load_archiver():
    spec = importlib.util.spec_from_file_location('archive_local_template', SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def make_remotion_workspace(root: Path, tid: str = 'sample-tpl', category: str = 'demo-cat') -> Path:
    ws = root / '.work' / 'templates' / category / tid
    proj = ws / 'project'
    (proj / 'src').mkdir(parents=True)
    (proj / 'catalog').mkdir(parents=True)
    (proj / 'public' / 'clips').mkdir(parents=True)
    (proj / 'public' / 'private').mkdir(parents=True)
    (proj / 'public' / 'music').mkdir(parents=True)
    (proj / 'public' / 'sfx').mkdir(parents=True)
    (proj / 'out').mkdir(parents=True)

    # Mandatory excluded directories and files
    for d in ('node_modules/pkg', 'build', 'build-watermark-free', 'backup-v1', '.remotion', '.venv', '.voice_cache', 'scratch', 'private-fonts'):
        target = proj / d
        target.mkdir(parents=True, exist_ok=True)
        (target / 'junk.txt').write_text('junk', encoding='utf-8')
    (proj / 'out' / 'render.mp4').write_bytes(b'rendered-video')
    (proj / 'out' / 'sample.report.json').write_text('{"ok": true}\n', encoding='utf-8')
    (proj / 'inputs.local.json').write_text('{"secret": true}\n', encoding='utf-8')
    (proj / 'birthday-real.7z').write_bytes(b'nested-7z')
    (proj / 'old.vvv').write_bytes(b'nested-vvv')
    (proj / '.env').write_text('TOKEN=secret\n', encoding='utf-8')
    (proj / '.env.local').write_text('TOKEN=secret2\n', encoding='utf-8')
    (proj / 'public' / 'music' / 'mixkit-song.mp3').write_bytes(b'song')
    (proj / 'public' / 'sfx' / 'mixkit-hit.wav').write_bytes(b'hit')
    (proj / 'public' / 'music' / 'personal-track.mp3').write_bytes(b'personal')

    # Real runtime files & local bundle media
    (proj / 'src' / 'index.tsx').write_text('export const ok = true;\n', encoding='utf-8')
    (proj / 'package.json').write_text(json.dumps({'name': tid, 'dependencies': {'remotion': '4.0.534'}}) + '\n', encoding='utf-8')
    (proj / 'package-lock.json').write_text('{"lockfileVersion": 3}\n', encoding='utf-8')
    (proj / 'assets.json').write_text('{"version": "0.1", "items": []}\n', encoding='utf-8')
    (proj / 'inputs.json').write_text(
        json.dumps({'template': tid, 'props': {'music': {'src': 'music/mixkit-song.mp3'}, 'clip': 'clips/base.mp4'}}) + '\n',
        encoding='utf-8',
    )
    (proj / 'vvv.json').write_text(
        json.dumps({
            'vvvFormat': '1.0',
            'kind': 'project',
            'id': tid,
            'version': '1.2.3',
            'entry': 'src/index.tsx',
            'inputs': 'inputs.json',
            'assets': 'assets.json',
            'runtime': {'engine': 'remotion', 'version': '4.0.534'},
        }) + '\n',
        encoding='utf-8',
    )
    (proj / 'public' / 'music' / 'sources.json').write_text(
        json.dumps({
            'version': '0.1',
            'tracks': [{
                'file': 'mixkit-song.mp3',
                'distribution': 'download',
                'url': 'https://example.invalid/mixkit-song.mp3',
                'bytes': 4,
                'sha256': hashlib.sha256(b'song').hexdigest(),
                'title': 'Song',
                'license': 'Mixkit',
            }],
        }) + '\n',
        encoding='utf-8',
    )
    (proj / 'public' / 'clips' / 'base.mp4').write_bytes(b'fake-mp4-stream-data' * 10)
    (proj / 'public' / 'private' / 'plate.mp4').write_bytes(b'private-plate-data' * 10)
    shutil.copyfile(ROOT / 'kits' / 'remotion' / 'package-licenses.json', proj / 'package-licenses.json')

    # Workspace root docs
    (ws / 'README.md').write_text('# Sample Template\n', encoding='utf-8')
    (ws / '模板使用清单.md').write_text('# 使用清单\n', encoding='utf-8')
    return ws


class ArchiveLocalTemplateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.output_dir = self.root / 'assets' / 'templates'
        self.registry = self.output_dir / 'registry.json'
        self.manifest = self.output_dir / 'manifest.json'
        self.work_root = self.root / '.work' / 'templates'
        self.archiver = load_archiver()

    def run_cli(self, *extra: str) -> tuple[int, dict]:
        import io
        from contextlib import redirect_stdout

        buf = io.StringIO()
        argv = [
            '--root', str(self.root),
            '--registry', str(self.registry),
            '--manifest', str(self.manifest),
            '--output-dir', str(self.output_dir),
            '--work-root', str(self.work_root),
            *extra,
        ]
        with redirect_stdout(buf):
            code = self.archiver.main(argv)
        return code, json.loads(buf.getvalue())

    def test_remotion_bundle_roundtrip_exclusions_compression_and_incremental(self):
        make_remotion_workspace(self.root, 'sample-tpl', 'birthday-banquet')
        code, reg = self.run_cli(
            '--register',
            '--reg-id', 'sample-tpl',
            '--category', 'birthday-banquet',
            '--workspace', '.work/templates/birthday-banquet/sample-tpl',
            '--project-dir', 'project',
            '--engine', 'remotion',
            '--version', '1.2.3',
            '--root-doc', 'README.md',
            '--root-doc', '模板使用清单.md',
        )
        self.assertEqual(code, 0, reg)

        # First pack
        code, packed = self.run_cli('--all')
        self.assertEqual(code, 0, packed)
        self.assertEqual(packed['results'][0]['status'], 'packed')
        archive_path = self.output_dir / 'sample-tpl.vvv'
        self.assertTrue(archive_path.is_file())

        # Verify via vvv_package and archiver --verify-all
        verify_vvv = vvv_package.verify_package(archive_path)
        self.assertEqual(verify_vvv['status'], 'passed', verify_vvv)
        code, verify_all = self.run_cli('--verify-all')
        self.assertEqual(code, 0, verify_all)

        # Check contents, exclusions, compression types, downloads
        with zipfile.ZipFile(archive_path) as zf:
            names = set(zf.namelist())
            for forbidden in (
                'node_modules/pkg/junk.txt',
                'build/junk.txt',
                'build-watermark-free/junk.txt',
                'backup-v1/junk.txt',
                '.remotion/junk.txt',
                '.venv/junk.txt',
                '.voice_cache/junk.txt',
                'scratch/junk.txt',
                'private-fonts/junk.txt',
                'out/render.mp4',
                'inputs.local.json',
                'birthday-real.7z',
                'old.vvv',
                '.env',
                '.env.local',
                'public/music/mixkit-song.mp3',
                'public/sfx/mixkit-hit.wav',
                'public/music/personal-track.mp3',
            ):
                self.assertNotIn(forbidden, names, f'{forbidden} must be excluded')

            for required in (
                'mimetype',
                'vvv.json',
                'integrity.json',
                'licenses.json',
                'AGENTS.md',
                'out/sample.report.json',
                'public/clips/base.mp4',
                'public/private/plate.mp4',
                'docs/README.md',
                'docs/模板使用清单.md',
            ):
                self.assertIn(required, names, f'{required} must be included')

            vvv_meta = json.loads(zf.read('vvv.json').decode('utf-8'))
            self.assertEqual(vvv_meta['kind'], 'project')
            self.assertEqual([d['path'] for d in vvv_meta['downloads']], ['public/music/mixkit-song.mp3'])

            self.assertEqual(zf.getinfo('mimetype').compress_type, zipfile.ZIP_STORED)
            self.assertEqual(zf.getinfo('public/clips/base.mp4').compress_type, zipfile.ZIP_STORED)
            self.assertEqual(zf.getinfo('inputs.json').compress_type, zipfile.ZIP_DEFLATED)
            self.assertEqual(zf.getinfo('docs/模板使用清单.md').compress_type, zipfile.ZIP_DEFLATED)

            agents_txt = zf.read('AGENTS.md').decode('utf-8')
            self.assertIn('docs/模板使用清单.md', agents_txt)

        # Unpack succeeds cleanly
        unpacked = vvv_package.unpack(archive_path, self.root / 'unpacked-tpl')
        self.assertEqual(unpacked['status'], 'unpacked')
        self.assertTrue((self.root / 'unpacked-tpl' / 'docs' / '模板使用清单.md').is_file())

        # Incremental status & skip
        code, st = self.run_cli('--status')
        self.assertEqual(code, 0, st)
        self.assertEqual(st['templates'][0]['status'], 'UP_TO_DATE')

        code, skipped = self.run_cli('--all')
        self.assertEqual(code, 0, skipped)
        self.assertEqual(skipped['results'][0]['status'], 'skipped')

        # Edit a source file -> STALE -> repacked
        (self.root / '.work' / 'templates' / 'birthday-banquet' / 'sample-tpl' / 'project' / 'src' / 'index.tsx').write_text(
            'export const ok = 2;\n',
            encoding='utf-8',
        )
        code, st2 = self.run_cli('--status')
        self.assertEqual(code, 0, st2)
        self.assertEqual(st2['templates'][0]['status'], 'STALE')

        code, repacked = self.run_cli('--all')
        self.assertEqual(code, 0, repacked)
        self.assertEqual(repacked['results'][0]['status'], 'packed')

    def test_non_remotion_zip_roundtrip_and_tamper_detection(self):
        ws = self.work_root / 'dance-motion' / 'mini-dance'
        ws.mkdir(parents=True)
        (ws / 'render.py').write_text('print("ok")\n', encoding='utf-8')
        (ws / 'motion.json').write_text('{"frames": 10}\n', encoding='utf-8')
        (ws / 'README.md').write_text('# Mini Dance\n', encoding='utf-8')
        (ws / 'demo.mp4').write_bytes(b'video-bytes' * 10)
        (ws / '.venv').mkdir()
        (ws / '.venv' / 'x.py').write_text('x', encoding='utf-8')
        (ws / 'tmp.7z').write_bytes(b'7z')

        self.run_cli(
            '--register',
            '--reg-id', 'mini-dance',
            '--category', 'dance-motion',
            '--workspace', '.work/templates/dance-motion/mini-dance',
            '--project-dir', '.',
            '--engine', 'python',
            '--version', '1.0.0',
            '--entry', 'render.py',
            '--root-doc', 'README.md',
        )
        code, packed = self.run_cli('--id', 'mini-dance')
        self.assertEqual(code, 0, packed)
        zip_path = self.output_dir / 'mini-dance.zip'
        self.assertTrue(zip_path.is_file())

        code, verified = self.run_cli('--verify', str(zip_path))
        self.assertEqual(code, 0, verified)
        with zipfile.ZipFile(zip_path) as zf:
            names = set(zf.namelist())
            self.assertIn('ARCHIVE_META.json', names)
            self.assertIn('integrity.json', names)
            self.assertIn('README.md', names)
            self.assertNotIn('docs/README.md', names)
            self.assertNotIn('.venv/x.py', names)
            self.assertNotIn('tmp.7z', names)
            self.assertEqual(zf.getinfo('demo.mp4').compress_type, zipfile.ZIP_STORED)

        # Tamper a member -> verify fails
        tampered = self.root / 'tampered.zip'
        with zipfile.ZipFile(zip_path) as src, zipfile.ZipFile(tampered, 'w') as dst:
            for info in src.infolist():
                data = src.read(info.filename)
                if info.filename == 'render.py':
                    data = data + b'# tamper\n'
                dst.writestr(info, data)
        code, bad = self.run_cli('--verify', str(tampered))
        self.assertNotEqual(code, 0)
        self.assertEqual(bad['status'], 'failed')
        self.assertEqual({c['code']: c['status'] for c in bad['checks']}['INTEGRITY'], 'failed')

    def test_custom_private_rule_remaps_to_owner_while_mixkit_stays_forbidden(self):
        ws = make_remotion_workspace(self.root, 'private-tpl', 'graduation-banquet')
        lic_path = ws / 'project' / 'package-licenses.json'
        lic_data = json.loads(lic_path.read_text(encoding='utf-8'))
        lic_data['rules'].insert(0, {
            'id': 'private-screen',
            'match': ['public/private/**'],
            'license': 'UNLICENSED',
            'source': 'Owner-provided media · private use only',
            'redistribute': False,
        })
        lic_path.write_text(json.dumps(lic_data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

        self.run_cli(
            '--register',
            '--reg-id', 'private-tpl',
            '--category', 'graduation-banquet',
            '--workspace', '.work/templates/graduation-banquet/private-tpl',
            '--project-dir', 'project',
            '--engine', 'remotion',
            '--version', '1.0.0',
        )
        code, packed = self.run_cli('--id', 'private-tpl')
        self.assertEqual(code, 0, packed)
        archive_path = self.output_dir / 'private-tpl.vvv'
        report = vvv_package.verify_package(archive_path)
        self.assertEqual(report['status'], 'passed', report)

        with zipfile.ZipFile(archive_path) as zf:
            names = set(zf.namelist())
            self.assertIn('public/private/plate.mp4', names)
            self.assertNotIn('public/music/mixkit-song.mp3', names)
            self.assertNotIn('public/music/personal-track.mp3', names)
            licenses = json.loads(zf.read('licenses.json').decode('utf-8'))
            by_id = {r['id']: r for r in licenses['rules']}
            self.assertEqual(licenses['files']['public/private/plate.mp4'], 'private-screen')
            self.assertEqual(by_id['private-screen']['redistribute'], 'owner')
            self.assertEqual(by_id['private-screen']['kinds'], ['project'])
            self.assertEqual(by_id['private-screen']['license'], 'UNLICENSED')

            # Confirm strictly forbidden rules remain redistribute: false in built ruleset
            built_rules = self.archiver.build_license_rules(ws / 'project')
            built_by_id = {r['id']: r for r in built_rules}
            self.assertIs(built_by_id['mixkit-download-only']['redistribute'], False)
            self.assertIs(built_by_id['personal-songs']['redistribute'], False)

    def test_unregistered_discovery_symlink_rejection_and_host_path_detection(self):
        # Unregistered directory shows up in --status
        unreg = self.work_root / 'birthday-banquet' / 'wip-template'
        unreg.mkdir(parents=True)
        code, st = self.run_cli('--status')
        self.assertEqual(code, 0, st)
        self.assertEqual(st['unregistered'], ['birthday-banquet/wip-template'])

        # Host absolute path in inputs.json fails hygiene gate on pack
        ws = make_remotion_workspace(self.root, 'bad-path', 'demo-cat')
        (ws / 'project' / 'inputs.json').write_text(
            json.dumps({'template': 'bad-path', 'props': {'video': r'D:\secret\clip.mp4'}}) + '\n',
            encoding='utf-8',
        )
        self.run_cli(
            '--register',
            '--reg-id', 'bad-path',
            '--category', 'demo-cat',
            '--workspace', '.work/templates/demo-cat/bad-path',
            '--project-dir', 'project',
            '--engine', 'remotion',
            '--version', '1.0.0',
        )
        code, fail_res = self.run_cli('--id', 'bad-path')
        self.assertNotEqual(code, 0)
        self.assertIn('HOST_PATHS', fail_res['error'])
        self.assertFalse((self.output_dir / 'bad-path.vvv').exists())

        # Symlink inside project is rejected
        ws2 = make_remotion_workspace(self.root, 'sym-tpl', 'demo-cat')
        outside = self.root / 'outside.txt'
        outside.write_text('outside', encoding='utf-8')
        try:
            (ws2 / 'project' / 'src' / 'link.txt').symlink_to(outside)
        except OSError:
            self.skipTest('Symlinks are not permitted in this environment.')
        self.run_cli(
            '--register',
            '--reg-id', 'sym-tpl',
            '--category', 'demo-cat',
            '--workspace', '.work/templates/demo-cat/sym-tpl',
            '--project-dir', 'project',
            '--engine', 'remotion',
            '--version', '1.0.0',
        )
        code, sym_res = self.run_cli('--id', 'sym-tpl')
        self.assertNotEqual(code, 0)
        self.assertIn('PACK_SYMLINK', sym_res['error'])


if __name__ == '__main__':
    unittest.main()
