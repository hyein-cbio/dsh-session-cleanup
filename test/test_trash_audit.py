"""Synthetic directories only. Never run a system Trash provider."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import trash_audit as audit


class TrashAuditTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.trash = self.root / 'Trash'
        self.target = self.root / 'session'
        self.trash.mkdir()
        self.target.mkdir()
        self.dest = self.trash / 'session 2'
        self.before = audit.snapshot([self.target])

    def status(self):
        return audit.receipt(self.before, [self.trash])[0]

    def test_collision_suffix_and_second_root(self):
        self.target.rename(self.dest)
        self.assertEqual(audit.receipt(self.before, [self.root / 'absent', self.trash])[0], 'PASS')

    def test_recreated_source(self):
        self.target.rename(self.dest)
        self.target.mkdir()
        self.assertEqual(self.status(), 'FAIL')

    def test_impostor(self):
        self.target.rename(self.root / 'elsewhere')
        (self.trash / self.target.name).mkdir()
        self.assertEqual(self.status(), 'FAIL')

    def test_partial_move(self):
        other = self.root / 'other'
        other.mkdir()
        self.before = audit.snapshot([self.target, other])
        other.rename(self.root / 'missing')
        self.target.rename(self.dest)
        self.assertEqual(self.status(), 'FAIL')

    def test_symlink_entry(self):
        outside = self.target.rename(self.root / 'elsewhere')
        self.dest.symlink_to(outside)
        self.assertEqual(self.status(), 'FAIL')
        with self.assertRaises(ValueError):
            audit.snapshot([self.dest])

    def test_symlink_root(self):
        self.target.rename(self.dest)
        link = self.root / 'link'
        link.symlink_to(self.trash)
        self.assertEqual(audit.receipt(self.before, [link])[0], 'FAIL')

    def test_empty_and_duplicate(self):
        for paths in ([], [self.target, self.target]):
            with self.assertRaises(ValueError):
                audit.snapshot(paths)
        self.assertEqual(audit.receipt({}, [self.trash])[0], 'FAIL')

    def test_unreadable_is_not_failure_or_success(self):
        self.target.rename(self.dest)
        with patch.object(Path, 'iterdir', side_effect=PermissionError('privacy')):
            self.assertEqual(self.status(), 'BLOCKED')

    def test_personal_home_refused(self):
        with patch.dict(os.environ, {'DSH_COMPAT_DISPOSABLE_VM': 'YES', 'HOME': str(self.root),
                                    'DSH_COMPAT_VM_TRASH': str(self.root / '.Trash')}):
            with self.assertRaises(SystemExit):
                audit.vm_roots(str(self.root), self.root)

    def observer(self, script, deny=False):
        workspace = self.root / 'workspace.json'
        workspace.write_text(json.dumps({'tables': {'workspaces': {'w': {
            'path': str(self.root), 'sessionIds': ['new']}}}}))
        trace = self.root / 'events'
        empty = self.root / 'empty'
        empty.mkdir()
        env = {**os.environ, 'PATH': str(empty), 'DSH_SESSION_TRASH_DIR': str(self.trash),
               'DSH_COMPAT_CWD': str(self.root), 'DSH_COMPAT_DELETE_WORKSPACE': str(workspace),
               'DSH_COMPAT_DELETE_TRACE': str(trace), 'DSH_COMPAT_INJECT_DENIAL': '1' if deny else '0',
               'DSH_COMPAT_DELETE_TARGETS': json.dumps([str(self.target)]),
               'DSH_COMPAT_QUIT_TARGETS': str(self.root / 'quit.json')}
        result = subprocess.run([shutil.which('node'), '--require', str(ROOT / 'scripts/observe-session-delete.cjs'),
                                 '--input-type=module', '-e', script, str(self.target), str(self.trash)],
                                env=env, capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr)
        return [json.loads(line) for line in trace.read_text().splitlines()]

    def test_deny_real_plugin_providers_and_fallback(self):
        events = self.observer(f'''
            import {{trashPath}} from {json.dumps((ROOT / 'lib/src/trash.js').as_uri())};
            const result = await trashPath(process.argv[1]);
            if (result.ok) throw Error('unexpected move');
        ''', deny=True)
        self.assertTrue(self.target.is_dir())
        self.assertTrue(all(e['exists'] for e in events))
        self.assertIn('osascript', {e['operation'] for e in events})
        self.assertEqual(events[-1]['operation'], 'renameSync')
        self.assertEqual([e['event'] for e in events], ['before-delete', 'after-delete'] * (len(events) // 2))

    def test_quit_armed_after_switch_in_same_process(self):
        events = self.observer('''
            import {mkdirSync, renameSync, writeFileSync} from 'node:fs';
            const [old, trash] = process.argv.slice(1);
            renameSync(old, trash + '/old');
            const adopted = old + '-new';
            mkdirSync(adopted);
            writeFileSync(process.env.DSH_COMPAT_QUIT_TARGETS, JSON.stringify([adopted]));
            renameSync(adopted, trash + '/new');
        ''')
        self.assertEqual([e['target'] for e in events], [str(self.target)] * 2 + [str(self.target) + '-new'] * 2)
        self.assertEqual([e['exists'] for e in events], [True, False] * 2)
        self.assertEqual(self.status(), 'PASS')
