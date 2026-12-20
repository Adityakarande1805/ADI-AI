"""Foreground Windows voice loop. Microphone closes before transcription or speech."""
from collections import deque
from conversation import Session


def capture(stream, np):
    before = deque(maxlen=6)
    frames = []
    quiet = hits = 0
    for _ in range(600):  # 30 seconds maximum per input window
        block, _ = stream.read(800)
        block = block[:, 0].copy()
        loud = np.sqrt(np.mean(block ** 2)) >= 0.008
        if not frames:
            before.append(block)
            hits = hits + 1 if loud else 0
            if hits >= 2:
                frames.extend(before)
        else:
            frames.append(block)
            quiet = 0 if loud else quiet + 1
            if quiet >= 16 or len(frames) >= 300:
                break
    return np.concatenate(frames) if frames else None


def main():
    import numpy as np
    import sounddevice as sd
    from faster_whisper import WhisperModel
    from win32com.client import Dispatch

    print('ADI AI  /  Hands-free mode     Ctrl+C exits')
    print('Loading Whisper base.en. The first launch downloads the speech model.')
    model = WhisperModel('base.en', device='cpu', compute_type='int8')
    speaker = Dispatch('SAPI.SpVoice')
    session = Session()

    def say(answer):
        print('ADI >', answer)
        speaker.Speak(answer, 16)  # Plain text only, never SAPI XML.

    say('Ready. Say help for commands, or stop listening to exit.')
    idle = 0
    while session.running:
        with sd.InputStream(samplerate=16000, channels=1, dtype='float32') as stream:
            print('MIC ON  /  Listening ...')
            audio = capture(stream, np)
        print('MIC OFF')
        text = ''
        if audio is not None:
            segments, _ = model.transcribe(audio, language='en', beam_size=3,
                                           condition_on_previous_text=False, vad_filter=True)
            text = ' '.join(s.text.strip() for s in segments
                            if s.no_speech_prob < 0.55 and s.avg_logprob > -1).strip()
        if not text:
            session.pending = None
            idle += 1
            if idle >= 4:
                say('Ending this idle session.')
                return
            continue
        idle = 0
        print('YOU >', text)
        try:
            answer = session.hear(text)
        except OSError as error:
            print('Action failed:', error)
            answer = 'Windows could not complete that request.'
        say(answer)


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('Session ended.')
