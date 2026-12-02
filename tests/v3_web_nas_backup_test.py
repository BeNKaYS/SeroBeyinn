"""NAS SSH + rsync --link-dest backup tests for the optional local web view."""
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / 'template/.claude/scripts'
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import serobeyinn_v3_web as web  # noqa: E402
import serobeyinn_v3_web_ui as ui  # noqa: E402
from v3_package_helpers import clean_environ  # noqa: E402

CLI = web.load_cli()


class NasBackupUnitTest(unittest.TestCase):
    def setUp(self):
        env = clean_environ()
        env.start()
        self.addCleanup(env.stop)
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.tmp = Path(temp.name)
        self.vault = self.tmp / 'vault'
        self.state = self.tmp / 'state'
        (self.vault / 'notes').mkdir(parents=True)
        (self.vault / 'notes' / 'merhaba.md').write_text('# Merhaba\n', encoding='utf-8')
        self.key = self.tmp / 'nas_ed25519'
        self.key.write_text('FAKE-KEY', encoding='utf-8')
        self.core = web.Core(self.vault, self.state, CLI)
        self.core.run('sync')

    def test_validate_config_accepts_valid_and_rejects_injection(self):
        cfg = web._nas_validate_config({
            'host': '192.168.1.126',
            'port': 22,
            'kullanici': 'benkays',
            'hedef_yol': '/Volume1/SeroBeyinn/',
            'anahtar_yolu': str(self.key),
            'saklama': 30,
        })
        self.assertEqual(cfg['hedef_yol'], '/Volume1/SeroBeyinn')
        self.assertEqual(cfg['port'], 22)

        bad_cases = [
            {'host': '192.168.1.1; rm -rf /'},
            {'host': '-oProxyCommand=evil'},
            {'port': 0},
            {'port': 70000},
            {'kullanici': 'root;id'},
            {'kullanici': '-bad'},
            {'hedef_yol': 'relative/path'},
            {'hedef_yol': '/'},
            {'hedef_yol': '/Volume1/../etc'},
            {'hedef_yol': '/Volume1/$(id)'},
            {'anahtar_yolu': '-oProxyCommand=x'},
            {'anahtar_yolu': '~/.ssh/key;id'},
            {'saklama': -1},
            {'saklama': 500},
        ]
        for bad in bad_cases:
            with self.subTest(bad=bad):
                with self.assertRaises(web.WebError) as ctx:
                    web._nas_validate_config(bad)
                self.assertEqual(ctx.exception.status, 400)

    def test_save_config_persists_with_0600_outside_vault(self):
        status = self.core.backup_save_config({
            'host': '192.168.1.126',
            'port': 2222,
            'kullanici': 'benkays',
            'hedef_yol': '/Volume1/SeroBeyinn',
            'anahtar_yolu': str(self.key),
            'saklama': 14,
        })
        self.assertEqual(status['ayarlar']['port'], 2222)
        self.assertEqual(status['ayarlar']['saklama'], 14)
        self.assertTrue(status['anahtar_var'])
        cfg_file = self.state / 'web' / 'nas-backup.json'
        self.assertTrue(cfg_file.is_file())
        self.assertFalse((self.vault / 'nas-backup.json').exists())
        if os.name != 'nt':
            mode = stat.S_IMODE(cfg_file.stat().st_mode)
            self.assertEqual(mode, 0o600)

    def test_backup_test_parses_probe_and_caches_snapshots(self):
        self.core.backup_save_config({'anahtar_yolu': str(self.key)})
        probe_out = (
            'RSYNC=/usr/bin/rsync\n'
            'WRITE=OK\n'
            'LATEST=2026-12-01_21-00-00\n'
            'SNAP=2026-12-01_21-00-00\n'
            'SNAP=2026-11-30_21-00-00\n'
            'SNAP=not-a-snapshot\n'
            'DISK=4000000000:1500000000\n'
        )
        fake = subprocess.CompletedProcess(args=['ssh'], returncode=0, stdout=probe_out, stderr='')
        with patch.object(web.shutil, 'which', side_effect=lambda name: f'/usr/bin/{name}'), \
             patch.object(web, '_nas_find_local_rsync', return_value='/usr/bin/rsync'), \
             patch.object(web.subprocess, 'run', return_value=fake) as mocked:
            res = self.core.backup_test()
        self.assertEqual(res['durum'], 'tamam')
        self.assertEqual(res['latest'], '2026-12-01_21-00-00')
        self.assertEqual(res['snapshotlar'], ['2026-12-01_21-00-00', '2026-11-30_21-00-00'])
        self.assertEqual(res['disk'], {'toplam_kb': 4000000000, 'bos_kb': 1500000000})
        self.assertEqual(mocked.call_args.kwargs.get('stdin'), subprocess.DEVNULL)
        cached = self.core.backup_status()
        self.assertEqual(cached['snapshotlar'], ['2026-12-01_21-00-00', '2026-11-30_21-00-00'])

    def test_backup_start_runs_link_dest_atomic_finalize_and_prunes(self):
        self.core.backup_save_config({'anahtar_yolu': str(self.key), 'saklama': 2})
        calls = []

        def fake_run(cmd, **kwargs):
            calls.append(cmd)
            exe = Path(cmd[0]).name
            if exe == 'rsync':
                stats = (
                    'Number of files: 42\n'
                    'Number of regular files transferred: 5\n'
                    'Total file size: 120,000 bytes\n'
                    'Total transferred file size: 8,192 bytes\n'
                )
                return subprocess.CompletedProcess(cmd, 0, stats, '')
            remote = cmd[-1]
            if 'WRITE=OK' in remote:
                out = (
                    'RSYNC=/usr/bin/rsync\nWRITE=OK\n'
                    'LATEST=2026-12-01_20-00-00\n'
                    'SNAP=2026-12-01_20-00-00\n'
                    'SNAP=2026-11-30_20-00-00\n'
                    'DISK=1000000:500000\n'
                )
                return subprocess.CompletedProcess(cmd, 0, out, '')
            if 'ln -sfn' in remote:
                out = (
                    'SNAP=2026-12-01_20-00-00\n'
                    'SNAP=2026-11-30_20-00-00\n'
                    'DISK=1000000:499990\n'
                )
                return subprocess.CompletedProcess(cmd, 0, out, '')
            return subprocess.CompletedProcess(cmd, 0, '', '')

        with patch.object(web.shutil, 'which', side_effect=lambda name: f'/usr/bin/{name}'), \
             patch.object(web, '_nas_find_local_rsync', return_value='/usr/bin/rsync'), \
             patch.object(web.subprocess, 'run', side_effect=fake_run):
            started = self.core.backup_start()
            self.assertEqual(started['durum'], 'baslatildi')
            self.core._backup_thread.join(timeout=10)

        rsync_calls = [c for c in calls if Path(c[0]).name == 'rsync']
        self.assertEqual(len(rsync_calls), 1)
        rsync_cmd = rsync_calls[0]
        self.assertIn('--link-dest=/Volume1/SeroBeyinn/snapshots/2026-12-01_20-00-00', rsync_cmd)
        self.assertIn('--exclude=.serobeyinn-note-write/', rsync_cmd)
        self.assertIn('--exclude=**/.serobeyinn-compact.lock', rsync_cmd)
        # Retention pruned oldest snapshot (2026-11-30_20-00-00)
        prune_calls = [c[-1] for c in calls if Path(c[0]).name == 'ssh' and 'rm -rf' in c[-1]]
        self.assertEqual(len(prune_calls), 1)
        self.assertIn('2026-11-30_20-00-00', prune_calls[0])

        status = self.core.backup_status()
        self.assertFalse(status['islem']['calisiyor'])
        self.assertEqual(status['son_yedek']['durum'], 'basarili')
        self.assertEqual(status['son_yedek']['aktarilan_dosya'], 5)
        self.assertEqual(status['son_yedek']['aktarilan_bayt'], 8192)
        self.assertEqual(status['son_yedek']['temizlenen'], 1)
        self.assertEqual(len(status['gecmis']), 1)

    def test_backup_failure_cleans_up_in_progress_and_records_error(self):
        self.core.backup_save_config({'anahtar_yolu': str(self.key)})
        calls = []

        def fake_run(cmd, **kwargs):
            calls.append(cmd)
            exe = Path(cmd[0]).name
            if exe == 'rsync':
                return subprocess.CompletedProcess(cmd, 12, '', 'rsync: connection unexpectedly closed')
            remote = cmd[-1]
            if 'WRITE=OK' in remote:
                return subprocess.CompletedProcess(cmd, 0, 'RSYNC=/usr/bin/rsync\nWRITE=OK\nLATEST=\n', '')
            return subprocess.CompletedProcess(cmd, 0, '', '')

        with patch.object(web.shutil, 'which', side_effect=lambda name: f'/usr/bin/{name}'), \
             patch.object(web, '_nas_find_local_rsync', return_value='/usr/bin/rsync'), \
             patch.object(web.subprocess, 'run', side_effect=fake_run):
            self.core.backup_start()
            self.core._backup_thread.join(timeout=10)

        cleanup_calls = [c[-1] for c in calls if Path(c[0]).name == 'ssh' and '.in-progress-' in c[-1] and 'rm -rf' in c[-1]]
        self.assertEqual(len(cleanup_calls), 1)
        status = self.core.backup_status()
        self.assertFalse(status['islem']['calisiyor'])
        self.assertEqual(status['son_yedek']['durum'], 'hata')
        self.assertIn('connection unexpectedly closed', status['son_yedek']['hata'])

    def test_concurrent_backup_is_rejected_with_409(self):
        self.core.backup_save_config({'anahtar_yolu': str(self.key)})
        with self.core._backup_lock:
            self.core._backup_job['calisiyor'] = True
        with patch.object(web.shutil, 'which', side_effect=lambda name: f'/usr/bin/{name}'), \
             patch.object(web, '_nas_find_local_rsync', return_value='/usr/bin/rsync'):
            with self.assertRaises(web.WebError) as ctx:
                self.core.backup_start()
            self.assertEqual(ctx.exception.status, 409)
            with self.assertRaises(web.WebError) as ctx2:
                self.core.backup_save_config({'port': 22})
            self.assertEqual(ctx2.exception.status, 409)

    def test_ui_exposes_yedek_tab_and_endpoints(self):
        page = ui.index_page('csrf-token', False)
        self.assertIn('id="gorunum-yedek"', page)
        self.assertIn('href="#yedek"', page)
        self.assertIn('/api/yedek/baslat', ui.APP_JS)
        self.assertIn('/api/yedek/test', ui.APP_JS)
        self.assertIn('/api/yedek/ayarlar', ui.APP_JS)


if __name__ == '__main__':
    unittest.main()
