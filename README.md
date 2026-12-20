# ADI AI · Windows voice assistant

**v0.3 · Hands-free mode by Aditya Karande**

1. [Download the ZIP](https://github.com/Adityakarande1805/ADI-AI/archive/refs/heads/main.zip) and **Extract All** on Windows 10/11 x64. Install [Python 3.12 or 3.11 x64](https://www.python.org/downloads/windows/) with its launcher.
2. For conversational answers, double-click **EnableChat.cmd** once. It offers to install Ollama using WinGet and downloads Qwen 2.5 1.5B. If setup fails, open [Ollama](https://ollama.com/download/windows) and retry. Voice commands work independently.
3. Double-click **Voice.cmd**. Confirm setup. First use creates a .voice Python environment, installs packages and downloads Whisper base.en. Internet is needed for setup. Keep the console open.
4. Wait for **MIC ON**, speak one English command and pause. Wait until the spoken reply ends before the next command. No Enter key or wake word required. Say **Stop listening** or close the console to exit.

| Try saying | What happens |
| --- | --- |
| Open Chrome / Open VS Code / Open Edge | Launches an app installed in a standard location |
| Open Notepad / Open Calculator / Open Downloads / Open Settings | Opens a Windows app or folder |
| Volume up / Volume down / Toggle mute | Changes system audio |
| Play pause / Next track / Previous track | Sends a media key to the active player |
| Search YouTube for Python tutorials | Confirm or cancel by voice |
| Search for internships in Pune | Confirm a Google search by voice |
| Take a note, revise SQL at six | Say confirm to append to ADI-notes.txt in your home folder |
| Explain overfitting / Give me an example | Optional local chat with follow-up questions |
| Clear conversation | Clears chat context |

### Privacy and limits

The microphone listens to anyone nearby while MIC ON is displayed, even if minimized. It closes during transcription and replies. Four empty input windows end a session. Recognition errors can trigger supported actions. No audio files are saved. Transcripts appear in the console. Local chat uses Ollama on localhost and recent chat history. Model output is spoken only and cannot execute actions. Confirmed searches go to the selected search provider. The app cannot control arbitrary screens, delete files, send messages or enter passwords.

### Checks

Try two commands without typing, cancel a note, ask a follow-up and say Stop listening. Check microphone release. If input fails, check your Windows default mic and desktop microphone permission. Capture uses 16 kHz mono. Increase input gain for quiet speech. First model loading can take several minutes. Run tests with python -m unittest -v.

## Alternative · Review before running

Version 0.2 is a Windows desktop prototype by Aditya Karande. Python handles commands locally. Windows System.Speech provides English dictation and spoken replies. No API key, Python packages or model downloads required. This release matches a fixed list of commands. It uses speech recognition and fixed actions without an LLM.

## Start on Windows 10 or 11

1. Install Python 3.11 or 3.12 from python.org with Tcl/Tk and the Python launcher.
2. Extract the entire ZIP. Double-click Start.cmd or open a terminal in the extracted folder and run `py -3 adi.py`.
3. Select **What time is it?** and press Enter to test typed commands.
4. Select **Listen once**, say **Open Calculator**, then review the transcript. Press Enter to run or Escape to clear it. Wait for speech to finish before the next command.

| Try saying | Expected result |
| --- | --- |
| Open Calculator, Open Notepad, Open Paint, Open File Explorer | Launch one app per request |
| Open Downloads, Open Documents, Open Desktop | Open a standard folder under your user directory |
| What time is it? / What day is it? | Read the local clock or date |
| Open GitHub, Open Google, Open YouTube | Show the destination for confirmation |
| Search for Python internships in Pune | Ask before sending a query to Google through your default browser |

## Optional “Hey ADI” mode

Select **Hey ADI (60s)** to enable the microphone for one request. Say **Hey ADI** by itself. Wait for the Windows chime, then say **Open Calculator**. Review the text and press Enter to run. If your Windows sound scheme is silent, use **Listen once** instead.

The app starts with the microphone off. While armed, it listens locally for the phrase for about a minute, even when minimized. After a match it waits up to six seconds for speech to start. **Stop**, **Esc** or closing the window ends the session. The assistant never rearms itself. A voice match does not verify who spoke.

To check this on Windows, try unrelated speech first, then the wake phrase and command. Check that nothing launches before Enter. Try Stop while waiting and confirm the microphone turns off. Test a second session to verify it can restart.

## Voice setup and checks

Use Windows PowerShell 5.1 and an installed English speech recognizer. Check Windows language options for English speech components, microphone permissions for desktop apps and the default input device. Voice works locally when these components are available. If voice fails, run `powershell.exe -NoProfile -File .\speech.ps1 listen` in the project folder to see the error. If script execution is restricted, use typed input and turn off Speak replies. Respect your device policy.

Test with the internet disconnected for the clock and Calculator. Reconnect and cancel a web search to confirm no browser opens. Try an unsupported command such as “delete files” and verify it is rejected. Redirected OneDrive folders may be unavailable. App launch requests do not check whether a window appeared.

## Development

Run `py -3 -m unittest -v` to test routing and mocked launches. The interface lives in adi.py, the allowlist and actions in commands.py and Windows audio in speech.ps1. Session text stays in memory. ADI does not save audio. Browser history may retain approved searches.

Next steps include benchmarking recognition on different accents and adding optional multilingual transcription. Track command accuracy, latency and rejected commands before adding more actions.
