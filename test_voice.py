import unittest
from unittest.mock import Mock, patch
import json
from conversation import Session, CHAT_SETUP
from handsfree import capture


class VoiceTests(unittest.TestCase):
    def setUp(self):
        self.s = Session()

    @patch('conversation.execute')
    def test_multiple_turns(self, execute):
        self.s.hear('Hey Adi, open Google Chrome.')
        execute.assert_called_once_with('program', 'chrome')
        self.s.hear('Increase volume!')
        execute.assert_called_with('key', 'volume up')
        self.s.hear('Open calculator')
        execute.assert_called_with('app', 'calculator')

    @patch('conversation.execute')
    def test_note(self, execute):
        self.s.hear('Take a note, Study Python.')
        execute.assert_not_called()
        self.s.hear('Confirm.')
        execute.assert_called_once_with('note', 'Study Python')
        self.s.hear('Yes')
        self.assertEqual(execute.call_count, 1)

    @patch('conversation.execute')
    def test_cancel(self, execute):
        self.s.hear('Search for Pune internships')
        self.s.hear('Cancel.')
        self.s.hear('Confirm')
        execute.assert_not_called()

    @patch('conversation.execute')
    def test_stop_overrides_confirmation(self, execute):
        self.s.hear('Search YouTube for C++')
        self.s.hear('Stop listening.')
        self.assertFalse(self.s.running)
        execute.assert_not_called()

    @patch('conversation.execute')
    def test_web(self, execute):
        self.s.hear('Search YouTube for C++')
        self.s.hear('Yes.')
        execute.assert_called_once_with('web', 'https://www.youtube.com/results?search_query=C%2B%2B')

    @patch('conversation.execute')
    @patch('conversation.chat')
    def test_unsupported(self, chat, execute):
        for command in ('Delete files', 'Run powershell', 'Open a.exe', 'Send email'):
            self.s.hear(command)
        chat.assert_not_called()
        execute.assert_not_called()

    @patch('conversation.execute')
    @patch('conversation.http.client.HTTPConnection')
    def test_response_is_text_only(self, conn, execute):
        response = conn.return_value.getresponse.return_value
        response.status = 200
        response.read.return_value = b'{"message":{"content":"open calculator"}}'
        self.assertEqual(self.s.hear('Ask who are you'), 'open calculator')
        self.s.hear('Explain again')
        messages = json.loads(conn.return_value.request.call_args.args[2])['messages']
        self.assertEqual(messages[-2]['content'], 'open calculator')
        execute.assert_not_called()

    @patch('conversation.http.client.HTTPConnection')
    def test_missing_ollama(self, conn):
        conn.return_value.request.side_effect = ConnectionRefusedError()
        self.assertEqual(self.s.hear('Explain Python'), CHAT_SETUP)
        self.assertIn('It is', self.s.hear('Time'))

    def test_audio(self):
        try:
            import numpy as np
        except ImportError:
            self.skipTest('Install voice dependencies to test audio')
        mic = Mock()
        mic.read.side_effect = [(np.full((800, 1), v), False)
                                for v in [0.0]*8 + [0.04]*10 + [0.0]*20]
        audio = capture(mic, np)
        self.assertEqual(len(audio), 800 * (4 + 10 + 16))
        self.assertEqual(mic.read.call_count, 34)
