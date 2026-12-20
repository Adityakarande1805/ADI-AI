"""Test desktop audio controls without opening a window or microphone."""
import unittest
from unittest.mock import Mock, patch

from adi import Assistant


@patch('adi.speech')
class AudioTests(unittest.TestCase):
    def setUp(self):
        self.ui = Assistant.__new__(Assistant)
        self.ui.busy = False
        self.ui.job = None
        self.ui.root = Mock()
        self.ui.entry = Mock()
        self.ui.status = Mock()

    def test_wake_only_fills_input(self, speech):
        job = speech.return_value
        job.poll.return_value = job.returncode = 0
        job.communicate.return_value = ('Open calculator\n', None)
        with patch('adi.run') as run:
            self.ui.listen('wake')
            speech.assert_called_once_with('wake', '')
            run.assert_not_called()
        self.ui.entry.insert.assert_called_with(0, 'Open calculator')
        self.assertFalse(self.ui.busy)

    def test_stop_ignores_stale_callback(self, speech):
        job = speech.return_value
        job.poll.return_value = None
        self.ui.listen('wake')
        callback = self.ui.root.after.call_args.args[1]
        self.ui.listen()
        speech.assert_called_once()
        self.ui.stop()
        job.kill.assert_called_once()
        self.ui.job = Mock()
        self.ui.busy = True
        callback()
        self.assertTrue(self.ui.busy)

    def test_missing_voice_support(self, speech):
        speech.side_effect = OSError
        self.ui.listen()
        self.assertFalse(self.ui.busy)
        self.assertIsNone(self.ui.job)

    def test_timeout(self, speech):
        speech.return_value.poll.return_value = None
        with patch('adi.monotonic', side_effect=[0, 81]):
            self.ui.listen('wake')
        speech.return_value.kill.assert_called_once()
        self.assertFalse(self.ui.busy)
