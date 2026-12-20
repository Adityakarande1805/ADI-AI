# ADI AI · Windows voice assistant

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
