# SPDX-FileCopyrightText: 2026 aulait91
# SPDX-License-Identifier: MIT

"""Exercise scheduling and recovery against simulated USB and provider state only."""
import runpy
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

module = runpy.run_path(str(Path(__file__).with_name('galaxybook-cover-ime.py')))
Watcher = module['CoverWatcher']
g = Watcher.check.__globals__
check_readiness = module['readiness']


class CoverTests(unittest.TestCase):
    def setUp(self):
        self.pending = {}
        self.serial = 0
        self.addCleanup(patch.stopall)
        patch.object(Path, 'is_file', return_value=True).start()
        patch.object(g['GLib'], 'timeout_add', side_effect=self.queue).start()
        patch.object(g['GLib'], 'source_remove', side_effect=self.pending.pop).start()
        self.cover = Mock(return_value={'/mock/cover'})
        self.select = Mock(return_value=True)
        self.ready = Mock(return_value=None)
        patch.dict(g, cover_paths=self.cover, select_provider=self.select, readiness=self.ready).start()
        self.watch = Watcher(None, None)

    def queue(self, delay, callback):
        self.serial += 1
        self.pending[self.serial] = callback
        return self.serial

    def tick(self):
        self.assertEqual(len(self.pending), 1)
        callback = self.pending.pop(self.watch.timer)
        callback()

    def test_duplicate_and_reversed_events(self):
        self.watch.schedule()
        self.watch.schedule()
        self.cover.return_value = set()
        self.tick()
        self.select.assert_called_once_with(g['TABLET'])
        self.assertFalse(self.pending)

    def test_new_state_cancels_old_retry(self):
        self.ready.side_effect = ['missing', None]
        self.watch.schedule()
        self.tick()
        self.cover.return_value = set()
        self.watch.schedule()
        self.tick()
        self.assertEqual([c.args[0] for c in self.select.call_args_list], [g['FCITX'], g['TABLET']])
        self.assertFalse(self.pending)

    def test_delayed_registration(self):
        self.ready.side_effect = ['starting', 'starting', None]
        self.watch.schedule()
        for _ in range(3):
            self.tick()
        self.assertFalse(self.pending)

    def test_missing_process_has_bounded_checks(self):
        self.ready.return_value = 'fcitx-process-missing'
        self.watch.schedule()
        with patch('builtins.print') as log:
            for _ in range(len(g['RETRY_DELAYS']) + 1):
                self.tick()
            log.assert_called_once()
        self.assertFalse(self.pending)

    def test_suspend_cancels_resume_resamples(self):
        self.watch.schedule()
        args = (None,) * 5
        self.watch.sleep_changed(*args, g['GLib'].Variant('(b)', (True,)), None)
        self.assertFalse(self.pending)
        self.cover.return_value = set()
        self.watch.sleep_changed(*args, g['GLib'].Variant('(b)', (False,)), None)
        self.tick()
        self.select.assert_called_once_with(g['TABLET'])

    def test_custom_provider_not_probed(self):
        self.select.return_value = False
        self.watch.schedule()
        self.tick()
        self.ready.assert_not_called()
        self.assertFalse(self.pending)


    def test_owner_event_checks_without_waiting(self):
        self.ready.side_effect = ['no-owner', None]
        self.watch.schedule()
        self.tick()
        self.watch.owner_changed(*((None,) * 5), g['GLib'].Variant('(sss)', (g['FCITX_BUS'], '', ':1.5')), None)
        self.tick()
        self.assertFalse(self.pending)
        self.assertEqual(self.ready.call_count, 2)

    def test_known_usb_removal_without_product(self):
        self.watch.usb_event(SimpleNamespace(action='remove', device_path='/mock/other', properties={}))
        self.assertFalse(self.pending)
        self.watch.usb_event(SimpleNamespace(action='remove', device_path='/mock/cover', properties={}))
        self.cover.return_value = set()
        self.tick()
        self.select.assert_called_once_with(g['TABLET'])

    def test_fcitx_group_with_and_without_hangul(self):
        with patch.dict(g, REQUIRE_HANGUL=True, owner_pid=Mock(side_effect=[901, 902, 901, 902]), child_of=Mock(return_value=True),
                        fcitx_group=Mock(side_effect=[('Default',), ('us', [('hangul', '')]),
                                                     ('Default',), ('us', [('keyboard-us', '')])])):
            self.assertIsNone(check_readiness(None, g['FCITX']))
            self.assertEqual(check_readiness(None, g['FCITX']), 'hangul-missing-from-current-group')

    def test_tablet_checks_actual_executable(self):
        with patch.dict(g, owner_pid=Mock(return_value=901), child_of=Mock(return_value=True),
                        running=Mock(return_value=[902]), KEYBOARD_BIN=Path('/expected/binary')):
            with patch.object(Path, 'samefile', return_value=False):
                self.assertEqual(check_readiness(None, g['TABLET']), 'unexpected-keyboard-executable')
            with patch.object(Path, 'samefile', return_value=True):
                self.assertIsNone(check_readiness(None, g['TABLET']))


if __name__ == '__main__':
    unittest.main()
