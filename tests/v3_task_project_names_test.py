"""Task scope keys and approval-only startup reminders, using synthetic vaults."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'template/.claude/scripts'))
import serobeyinn_v3_bridge as bridge
import serobeyinn_v3_hook as hook
from serobeyinn_v3_sync import SyncEngine
from serobeyinn_v3_workspaces import create_workspace


class TaskProjectNamesTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.vault = Path(tmp.name) / 'vault'
        self.vault.mkdir()
        self.state = Path(tmp.name) / 'state'
        self.engine = SyncEngine(self.vault, self.state)
        create_workspace(self.vault, 'atlas', name='Atlas Project', kind='software')

    def task(self, ident, **fields):
        metadata = dict(id=ident, title=ident, status='waiting', owner='ben', project='atlas')
        metadata.update(fields)
        return self.engine.task_create(f'tasks/{ident}.md', 'Synthetic task body.', metadata)

    def test_create_and_update_use_registered_scope_key(self):
        created = self.task('first', project='  ATLAS PROJECT  ')
        self.assertEqual(created['project'], 'atlas')
        updated = self.engine.update_task('first', 1, {'project': 'Atlas'})
        self.assertEqual(updated['project'], 'atlas')
        self.assertEqual(updated['owner'], 'ben')
        self.assertEqual(updated['status'], 'waiting')
        self.assertEqual(updated['text'], created['text'])
        records, _ = self.engine.store._eligible('internal', 'atlas')
        self.assertEqual([record['id'] for record in records], ['first'])

    def test_path_inputs_never_create_or_modify_a_task(self):
        for index, value in enumerate(('/Users/example/Atlas', r'C:\Projects\Atlas', 'Projects/Atlas')):
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, 'not a folder path'):
                    self.task(f'bad-{index}', project=value)
                self.assertFalse((self.vault / f'tasks/bad-{index}.md').exists())
        self.task('unchanged')
        before = (self.vault / 'tasks/unchanged.md').read_bytes()
        with self.assertRaises(ValueError):
            self.engine.update_task('unchanged', 1, {'project': '/elsewhere/Atlas'})
        self.assertEqual((self.vault / 'tasks/unchanged.md').read_bytes(), before)

    def test_ambiguous_display_name_requires_id(self):
        create_workspace(self.vault, 'other', name='Atlas Project')
        with self.assertRaisesRegex(ValueError, 'ambiguous'):
            self.task('ambiguous', project='Atlas Project')
        self.assertEqual(self.task('explicit', project='atlas')['project'], 'atlas')

    def test_unregistered_names_and_empty_project_remain_compatible(self):
        self.assertEqual(self.task('legacy', project='Legacy')['project'], 'Legacy')
        self.assertEqual(self.task('unscoped', project='')['project'], '')

    def test_sync_preserves_legacy_paths_until_explicit_task_update(self):
        target = self.vault / 'tasks/old.md'
        target.parent.mkdir()
        metadata = dict(id='old', title='Old', kind='task', revision=1,
                        status='waiting', owner='ben', project='/old/Atlas')
        target.write_text('---\n' + json.dumps(metadata) + '\n---\nKeep this body.\n', encoding='utf-8')
        before = target.read_bytes()
        self.engine.sync()
        self.assertEqual(target.read_bytes(), before)
        record = self.engine.update_task('old', 1, {'project': 'Atlas Project'})
        self.assertEqual(record['project'], 'atlas')
        self.assertEqual(record['text'].strip(), 'Keep this body.')

    def test_hook_reminds_for_both_owners_without_authorizing_work(self):
        self.task('PERSON_TASK', owner='ben')
        self.task('AGENT_TASK', owner='ajan')
        self.task('CLOSED_TASK', status='done')
        self.task('OTHER_PROJECT', project='elsewhere')
        self.task('PRIVATE_TASK', visibility='private')
        notice = hook._open_tasks_notice(self.engine.store, active_project='atlas', strict_scope=True)
        self.assertIn('PERSON_TASK', notice)
        self.assertIn('AGENT_TASK', notice)
        for hidden in ('CLOSED_TASK', 'OTHER_PROJECT', 'PRIVATE_TASK'):
            self.assertNotIn(hidden, notice)
        self.assertIn('onay gelmeden baslama', notice)
        self.assertEqual(hook._open_tasks_notice(self.engine.store, active_project='missing'), '')

    def test_bridge_includes_undated_future_and_blocked_tasks_for_both_owners(self):
        self.task('UNDATED_PERSON', owner='ben')
        self.task('UNDATED_AGENT', owner='ajan')
        self.task('FUTURE_TASK', due_at='2099-01-01')
        self.task('BLOCKED_TASK', status='blocked')
        self.task('FOREIGN_ID', project_id='other-origin')
        self.task('DONE_TASK', status='done')
        self.task('PRIVATE_TASK', visibility='private')
        notice = bridge.project_context(self.vault, self.state, 'local-origin', 'atlas')
        for shown in ('UNDATED_PERSON', 'UNDATED_AGENT', 'FUTURE_TASK', 'BLOCKED_TASK'):
            self.assertIn(shown, notice)
        for hidden in ('FOREIGN_ID', 'DONE_TASK', 'PRIVATE_TASK'):
            self.assertNotIn(hidden, notice)
        self.assertIn('onay gelmeden baslama', notice)
        small = bridge.project_context(self.vault, self.state, 'local-origin', 'atlas', budget=300)
        self.assertLessEqual(len(small), 300)
        if '- ' in small:
            self.assertIn('onay gelmeden baslama', small)


if __name__ == '__main__':
    unittest.main()
