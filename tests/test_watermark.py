"""Offline checks for the independently distributed video repair skill."""
import ast
import json
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / 'skills/video-watermark-removal'
SCRIPT = SKILL / 'scripts/pipeline_template.py'

try:
    import cv2
    import numpy as np
except ImportError:
    cv2 = np = None


class SkillTests(unittest.TestCase):
    def test_installed_copy_is_backed_up_and_verified(self):
        sync = runpy.run_path(str(ROOT / 'scripts/sync-watermark-skill.py'))['sync']
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / SKILL.name
            backups = Path(tmp) / 'backups'
            dest.mkdir()
            (dest / 'SKILL.md').write_bytes(b'previous')
            (dest / 'notes.txt').write_bytes(b'local')
            self.assertFalse(sync(dest, backups, apply=False))
            self.assertFalse(backups.exists())
            self.assertTrue(sync(dest, backups, apply=True))
            self.assertEqual(next(backups.glob('*/SKILL.md')).read_bytes(), b'previous')
            self.assertEqual((dest / 'notes.txt').read_bytes(), b'local')
            self.assertTrue(sync(dest, backups, apply=False))
            self.assertEqual((dest / 'SKILL.md').read_bytes(), (SKILL / 'SKILL.md').read_bytes())
            self.assertFalse((dest / 'scripts/__pycache__').exists())
            with self.assertRaises(ValueError):
                sync(SKILL, backups, apply=True)

    def test_routes_and_local_links(self):
        for folder, terms in [(SKILL, ('white leaks', 'ProPainter', 'pipeline_template.py')),
                              (ROOT / 'skills/vvv', ('upscal', 'BT.709', 'cadence'))]:
            entry = (folder / 'SKILL.md').read_text(encoding='utf-8')
            self.assertIn('description: Use when', entry)
            for term in terms:
                self.assertIn(term, entry)
        docs = list(SKILL.rglob('*.md'))
        for path in docs:
            body = path.read_text(encoding='utf-8')
            for link in re.findall(r'\]\(([^)]+)\)', body):
                if link.startswith('https://'):
                    continue
                target = (path.parent / link.split('#')[0]).resolve()
                self.assertIn(SKILL.resolve(), target.parents)
                self.assertTrue(target.is_file(), link)
            self.assertNotRegex(body, r'Guardrail B|roi_sub|sw_core|orig_est_G|MaxChk|bias_refs')

    def test_referenced_helpers_exist(self):
        tree = ast.parse(SCRIPT.read_text(encoding='utf-8'))
        functions = {node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)}
        docs = '\n'.join(p.read_text(encoding='utf-8') for p in SKILL.rglob('*.md'))
        for name in ('process_frame', 'watermark_visibility', 'extract_white_glyph_strokes',
                     'scan_repair', 'compute_excess_temporal_flicker', 'compute_edge_seam_break',
                     'open_ffmpeg_h264_pipe'):
            self.assertIn(name, functions)
            self.assertIn(name, docs)


@unittest.skipUnless(cv2 is not None, 'Optional OpenCV and NumPy required for CPU repair tests')
class RepairTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.module = runpy.run_path(str(SCRIPT))

    def processor(self, template=None):
        mask = np.full((4, 4), 255, np.uint8)
        data = [] if template is None else [template]
        with patch.object(cv2, 'imread', return_value=mask), \
                patch.object(np, 'load', side_effect=data + [np.array([[12, 12]])]):
            return self.module['WatermarkProcessor']('mask', 'path',
                                                     wm_template_hp_path='hp' if data else None)

    def test_visibility_requires_evidence_and_preserves_foreground(self):
        frame = np.full((32, 32, 3), 96, np.uint8)
        proc = self.processor()
        self.assertIsNone(proc.wm_corr_at(frame, 12, 12))
        for proc in (proc, self.processor(np.eye(4) - 0.25)):
            self.assertEqual(proc.watermark_visibility(frame, 12, 12), 'uncertain')
            with self.assertRaisesRegex(ValueError, 'uncertain'):
                proc.process_frame(frame, 0)
            self.assertIs(proc.process_frame(frame, 0, visibility='occluded'), frame)
            marked = frame.copy()
            marked[12:16, 12:16] = 230
            protected = np.zeros(frame.shape[:2], bool)
            protected[12, 12] = True
            out = proc.process_frame(marked, 0, visibility='visible', protected=protected)
            np.testing.assert_array_equal(out[protected], marked[protected])
            self.assertLess(out[14, 14, 1], 150)
            self.assertEqual(marked[14, 14, 1], 230)

    def test_white_top_hat_ignores_large_step(self):
        image = np.zeros((40, 40, 3), np.uint8)
        image[:, 20:] = 255
        extract = self.module['WatermarkProcessor'].extract_white_glyph_strokes
        self.assertFalse(extract(image, 0, 0, 40, 40, dilate_px=0).any())
        image[8:13, 8] = 230
        self.assertTrue(extract(image, 0, 0, 40, 40, dilate_px=0)[10, 8])

    def test_signed_deltas_and_separate_reference(self):
        scan = self.module['scan_repair']
        original = np.array([[90, 60, 50, 50]], np.uint8)
        repaired = np.array([[85, 150, 95, 70]], np.uint8)
        bg = np.array([[True, True, False, False]])
        leaks, missing = scan(original, repaired, bg, rise=25)
        self.assertEqual(leaks.tolist(), [[False, True, False, False]])
        self.assertIsNone(missing)
        reference = np.full_like(original, 120)
        _, missing = scan(original, repaired, bg, rise=25, foreground=~bg,
                          reference=reference, loss=28)
        self.assertEqual(missing.tolist(), [[False, False, False, True]])
        with self.assertRaises(ValueError):
            scan(original, repaired, bg, rise=25, foreground=bg, reference=reference, loss=28)

    def test_export_refuses_unknown_timing_color_or_existing_output(self):
        pipe = self.module['open_ffmpeg_h264_pipe']
        with tempfile.TemporaryDirectory() as tmp, patch.object(subprocess, 'Popen') as start:
            source = Path(tmp) / 'source.mp4'
            source.write_bytes(b'original')
            for timing, color in [('vfr', 'bt709-sdr'), ('cfr', 'hlg'), ('unknown', 'unknown')]:
                with self.assertRaises(ValueError):
                    pipe(64, 64, 25, source, Path(tmp) / 'new.mp4', frame_count=25,
                         timing=timing, color=color)
            with self.assertRaises(FileExistsError):
                pipe(64, 64, 25, source, source, frame_count=25, timing='cfr', color='bt709-sdr')
            start.assert_not_called()

    @unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'), 'FFmpeg tools required')
    def test_encoded_frames_color_and_audio(self):
        filters = subprocess.check_output(['ffmpeg', '-hide_banner', '-filters'], text=True)
        if 'zscale' not in filters or 'sine ' not in filters:
            self.skipTest('Full FFmpeg build with zscale and lavfi required')
        with tempfile.TemporaryDirectory() as tmp:
            for index, seconds in enumerate((None, 0.4, 1, 1.5)):
                with self.subTest(audio_seconds=seconds):
                    source = Path(tmp) / f'fixture-{index}.mp4'
                    dest = Path(tmp) / f'result-{index}.mp4'
                    args = ['ffmpeg', '-v', 'error', '-n', '-f', 'lavfi', '-i', 'color=s=64x64:r=25:d=1']
                    if seconds:
                        args.extend(['-f', 'lavfi', '-i', f'sine=duration={seconds}', '-c:a', 'aac'])
                    subprocess.run(args + ['-c:v', 'libx264', str(source)], check=True, timeout=30)
                    proc = self.module['open_ffmpeg_h264_pipe'](
                        64, 64, 25, source, dest, frame_count=25, timing='cfr', color='bt709-sdr')
                    proc.communicate(bytes([7, 14, 185]) * 64 * 64 * 25, timeout=30)
                    self.assertEqual(proc.returncode, 0)
                    streams = json.loads(subprocess.check_output([
                        'ffprobe', '-v', 'error', '-count_frames', '-show_streams', '-of', 'json',
                        str(dest)], timeout=30))['streams']
                    video = streams[0]
                    self.assertEqual(int(video['nb_read_frames']), 25)
                    self.assertAlmostEqual(float(video['duration']), 1, places=3)
                    self.assertEqual(video['color_range'], 'tv')
                    for field in ('color_primaries', 'color_transfer', 'color_space'):
                        self.assertEqual(video[field], 'bt709')
                    self.assertEqual(len(streams), 2 if seconds else 1)
                    if seconds:
                        self.assertAlmostEqual(float(streams[1]['duration']), min(seconds, 1), delta=0.05)
