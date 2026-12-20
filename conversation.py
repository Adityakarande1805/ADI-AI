"""Voice session. Only the deterministic router can request an action."""
import ctypes
import http.client
import json
import os
from pathlib import Path
import re
import subprocess
from urllib.parse import quote_plus

from commands import plan, run

KEYS = {'volume up': 0xAF, 'volume down': 0xAE, 'toggle mute': 0xAD,
        'play pause': 0xB3, 'next track': 0xB0, 'previous track': 0xB1}
HELP = ('Try open Chrome, open downloads, volume up, pause music, '
        'search for internships, take a note, or ask a question. Say stop listening to finish.')
CHAT_SETUP = 'Local chat is unavailable. Run EnableChat.cmd and start Ollama.'


def chat(history, question):
    messages = [{'role': 'system', 'content': 'You are ADI, a spoken Q&A assistant. '
                 'Reply in two short sentences. You cannot perform actions or see the screen.'},
                *history[-8:], {'role': 'user', 'content': question}]
    conn = http.client.HTTPConnection('127.0.0.1', 11434, timeout=45)
    try:
        body = json.dumps({'model': 'qwen2.5:1.5b', 'messages': messages,
                           'stream': False, 'options': {'num_predict': 120}})
        conn.request('POST', '/api/chat', body, {'Content-Type': 'application/json'})
        response = conn.getresponse()
        if response.status != 200:
            return CHAT_SETUP
        answer = json.loads(response.read())['message']['content'].strip()
        if not answer:
            return CHAT_SETUP
        history[:] = [*history[-6:], messages[-1], {'role': 'assistant', 'content': answer}]
        return answer
    except (OSError, ValueError, KeyError, TypeError, AttributeError, http.client.HTTPException):
        return CHAT_SETUP
    finally:
        conn.close()


def execute(kind, value):
    if kind == 'key':
        key = KEYS[value]
        for _ in range(3 if value.startswith('volume') else 1):
            ctypes.windll.user32.keybd_event(key, 0, 0, 0)
            ctypes.windll.user32.keybd_event(key, 0, 2, 0)
        return 'Media command sent.'
    if kind == 'program':
        relative = {'chrome': 'Google/Chrome/Application/chrome.exe',
                    'vs code': 'Microsoft VS Code/Code.exe',
                    'edge': 'Microsoft/Edge/Application/msedge.exe'}[value]
        for root in ('ProgramFiles', 'ProgramFiles(x86)', 'LOCALAPPDATA'):
            if not os.getenv(root):
                continue
            base = Path(os.environ[root])
            if value == 'vs code' and root == 'LOCALAPPDATA':
                base = base / 'Programs'
            target = base / relative
            if target.is_file():
                subprocess.Popen([str(target)])
                return 'Opening ' + value
        return 'Could not find ' + value + ' in a standard install folder.'
    if kind == 'note':
        with (Path.home() / 'ADI-notes.txt').open('a', encoding='utf-8') as out:
            out.write(value + '\n')
        return 'Saved to ADI notes in your home folder.'
    if kind == 'settings':
        os.startfile('ms-settings:')
        return 'Opening settings.'
    return run(kind, value)


class Session:
    def __init__(self):
        self.pending = None
        self.history = []
        self.running = True

    def hear(self, text):
        raw = ' '.join(text.split()).strip(' .?!,')
        raw = re.sub(r'^(?:hey (?:adi|addy|eddie)[, ]+)?(?:please )?', '', raw, flags=re.I)
        p = raw.casefold()
        pending, self.pending = self.pending, None
        if p in ('stop listening', 'exit assistant', 'goodbye', 'stop'):
            self.running = False
            return 'Microphone off. Goodbye.'
        if pending:
            if p in ('yes', 'confirm', 'yes please'):
                return execute(*pending)
            return 'Cancelled.'
        if p in ('cancel', 'no', 'yes', 'confirm'):
            return 'No pending request.'
        if p in ('hello', 'hi', 'help', 'what can you do'):
            return HELP
        if p == 'clear conversation':
            self.history.clear()
            return 'Conversation cleared.'
        if p.startswith('ask '):
            return chat(self.history, raw[4:])
        match = re.fullmatch(r'(?:take a note|make a note|note down)[:, ]+(.+)', raw, re.I)
        if match:
            self.pending = ('note', match[1])
            return 'Save note, ' + match[1] + '? Say confirm or cancel.'
        match = re.fullmatch(r'(?:search youtube for|search on youtube for) (.+)', raw, re.I)
        if match:
            self.pending = ('web', 'https://www.youtube.com/results?search_query=' + quote_plus(match[1]))
            return 'Search YouTube for ' + match[1] + '? Say confirm or cancel.'
        p = re.sub(r'^(?:launch|start|open up) ', 'open ', p)
        p = {'open google chrome': 'open chrome', 'open visual studio code': 'open vs code',
             'open v s code': 'open vs code', 'open my downloads': 'open downloads',
             'increase volume': 'volume up', 'decrease volume': 'volume down',
             'pause music': 'play pause', 'resume music': 'play pause',
             'open you tube': 'open youtube', 'open note pad': 'open notepad'}.get(p, p)
        if p in KEYS:
            return execute('key', p)
        if p in ('open chrome', 'open vs code', 'open edge'):
            return execute('program', p[5:])
        if p == 'open settings':
            return execute('settings', '')
        kind, value = plan(p)
        if kind == 'web' and p.startswith('search for '):
            self.pending = (kind, value)
            return 'Search Google for ' + p[11:] + '? Say confirm or cancel.'
        if kind != 'unknown':
            return execute(kind, value)
        if re.match(r'^(open|delete|remove|send|install|run|shutdown|shut down|restart|close|format|pay|transfer|execute)\b', p):
            return 'That action is unavailable. Say help for examples.'
        return chat(self.history, raw)
