"""ADI AI desktop client. All UI changes run on the Tk event loop."""
import os
from pathlib import Path
import subprocess
from time import monotonic
import tkinter as tk
from tkinter import messagebox
from commands import plan, run

BG, PANEL, INK, MUTED, MINT = '#09111f', '#142237', '#eef5ff', '#a6b9d4', '#64efd3'


def speech(mode, reply=''):
    powershell = Path(os.environ['SystemRoot']) / 'System32/WindowsPowerShell/v1.0/powershell.exe'
    return subprocess.Popen(
        [str(powershell), '-NoProfile', '-NonInteractive', '-File',
         str(Path(__file__).with_name('speech.ps1').resolve()), mode],
        env=dict(os.environ, ADI_REPLY=reply), stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
        encoding='utf-8', errors='replace',
        creationflags=subprocess.CREATE_NO_WINDOW)


class Assistant:
    def __init__(self, root):
        self.root = root
        self.job = None
        self.busy = False
        root.title('ADI AI  /  Desktop assistant')
        root.configure(bg=BG, padx=30, pady=24)
        root.minsize(650, 555)
        self.label('A D I   /   A I                                    DESKTOP     02', MINT, 11)
        self.label('What can I do for you?', INK, 24)
        self.status = self.label('Ready  •  Microphone off', MUTED, 11)
        self.entry = tk.Entry(root, font=('Segoe UI', 15), bg=PANEL, fg=INK,
                              insertbackground=MINT, relief='flat')
        self.entry.pack(fill='x', ipady=13, pady=12)
        self.entry.bind('<Return>', lambda _: self.submit())
        self.entry.focus_set()
        row = tk.Frame(root, bg=BG)
        row.pack(fill='x')
        self.button(row, 'Listen once', self.listen, MINT)
        self.button(row, 'Hey ADI (60s)', lambda: self.listen('wake'))
        self.button(row, 'Stop', self.stop)
        self.button(row, 'Run command', self.submit)
        self.voice = tk.BooleanVar(value=True)
        tk.Checkbutton(row, text='Speak replies', variable=self.voice, bg=BG,
                       fg=INK, selectcolor=PANEL, activebackground=BG,
                       activeforeground=MINT).pack(side='right')
        self.label('TRY A COMMAND   /   select to fill', MUTED, 10)
        examples = tk.Frame(root, bg=BG)
        examples.pack(fill='x', pady=6)
        for sample in ['Open calculator', 'What time is it?', 'Search for ML internships']:
            self.button(examples, sample, lambda s=sample: self.fill(s))
        self.label('SESSION   /   cleared on exit', MUTED, 10)
        self.log = tk.Text(root, height=7, width=58, wrap='word', bg=PANEL,
                           fg=INK, relief='flat', font=('Segoe UI', 11),
                           padx=14, pady=12, state='disabled')
        self.log.pack(fill='both', expand=True, pady=6)
        self.log.tag_config('adi', foreground=MINT)
        self.write('Voice input appears above for review. Press Enter to run.', 'adi')
        root.bind('<Escape>', lambda _: self.stop())
        root.protocol('WM_DELETE_WINDOW', self.close)

    def label(self, text, color, size):
        widget = tk.Label(self.root, text=text, bg=BG, fg=color, font=('Segoe UI', size))
        widget.pack(anchor='w', pady=(9, 2))
        return widget

    def button(self, row, text, command, color=PANEL):
        tk.Button(row, text=text, command=command, relief='flat', cursor='hand2',
                  bg=color, fg=BG if color == MINT else INK, padx=10, pady=7,
                  font=('Segoe UI', 10)).pack(side='left', padx=(0, 8))

    def write(self, text, tag='user'):
        self.log.configure(state='normal')
        self.log.insert('end', ('ADI    ' if tag == 'adi' else 'YOU   ') + text + '\n', tag)
        self.log.see('end')
        self.log.configure(state='disabled')

    def fill(self, text):
        if not self.busy:
            self.entry.delete(0, 'end')
            self.entry.insert(0, text)
            self.entry.focus_set()

    def stop(self):
        job, self.job = self.job, None
        if job is not None:
            if job.poll() is None:
                job.kill()
            job.communicate()
        self.busy = False
        self.entry.configure(state='normal')
        self.fill('')
        self.status.configure(text='Ready  •  Microphone off')

    def close(self):
        self.stop()
        self.root.destroy()

    def audio(self, mode, reply=''):
        if self.busy:
            return
        try:
            job = speech(mode, reply)
        except (OSError, KeyError):
            self.status.configure(text='Voice unavailable. See README for setup.')
            return
        self.job = job
        self.busy = True
        self.entry.configure(state='disabled')
        status = {'wake': 'Mic on  •  Say “Hey ADI”, wait for the chime, then speak  •  Esc stops',
                  'listen': 'Listening…  •  Esc stops', 'speak': 'Speaking…'}
        self.status.configure(text=status[mode])
        deadline = monotonic() + (80 if mode == 'wake' else 16)

        def poll():
            if self.job is not job:
                return
            if job.poll() is None:
                if monotonic() >= deadline:
                    self.stop()
                    self.status.configure(text='Audio timed out  •  Microphone off')
                else:
                    self.root.after(80, poll)
                return
            self.job = None
            transcript = job.communicate()[0].strip()
            self.busy = False
            self.entry.configure(state='normal')
            self.status.configure(text='Ready  •  Microphone off')
            if job.returncode:
                self.status.configure(text='Voice unavailable. See README for setup. Typing still works.')
            elif mode != 'speak':
                self.fill(transcript)
                self.status.configure(text='Review and press Enter  •  Esc clears' if transcript
                                      else 'No command heard  •  Microphone off')
        poll()

    def listen(self, mode='listen'):
        if not self.busy:
            self.fill('')
            self.audio(mode)

    def submit(self):
        text = self.entry.get().strip()
        if self.busy or not text:
            return
        action, value = plan(text)
        if action == 'web' and not messagebox.askyesno('Open in browser?', value):
            return
        self.write(text)
        self.fill('')
        try:
            answer = run(action, value)
        except (OSError, KeyError):
            answer = 'Could not open that item. Check your Windows installation.'
        self.write(answer, 'adi')
        if self.voice.get():
            self.audio('speak', answer)


if __name__ == '__main__':
    window = tk.Tk()
    Assistant(window)
    window.mainloop()
