"""
Pause Typer — types your speech directly into whatever app is focused,
turning pauses into literal blank spaces instead of periods or filler noise.

SETUP (run once, in Command Prompt):
    pip install SpeechRecognition pyaudio keyboard

    If "pip install pyaudio" fails on Windows, try:
        pip install pipwin
        pipwin install pyaudio

USAGE:
    1. Run this script (right-click > Run as administrator, so the global
       hotkey works even when other apps are focused):
           python pause_typer.py
    2. Click into whatever app you want text typed into (Word, WhatsApp Web,
       ChatGPT, Notepad, anywhere with a text cursor).
    3. Press F9 to start listening. Speak normally.
    4. Press F9 again to stop.

    While listening, the script types each recognized phrase into the
    focused window. If you pause for longer than the threshold before your
    next phrase, it types extra literal spaces first — so hesitation shows
    up as blank space in the text, not as a period or a timestamp.

    Filler sounds (um, uh, hmm, mm, eh) are typed in [brackets] so you can
    spot them afterward, since a plain text field can't show italics.

NOTES / LIMITATIONS:
    - Needs an internet connection: this uses Google's free speech
      recognition endpoint through the SpeechRecognition library.
    - Free tier is rate-limited; for very long sessions, you may see
      occasional recognition errors that this script will just skip past.
    - This types into whatever window currently has keyboard focus, so
      don't switch windows while it's running unless that's what you want.
"""

import re
import time
import threading

import speech_recognition as sr
import keyboard


# ---- Tunables ----------------------------------------------------------
HOTKEY = "F9"
PAUSE_THRESHOLD_MS = 700      # pauses shorter than this are ignored
MS_PER_EXTRA_SPACE = 200      # how many ms of extra silence = 1 more space
MAX_EXTRA_SPACES = 20         # cap so one very long pause doesn't flood the field
PHRASE_TIME_LIMIT = 8         # max seconds per recognized phrase chunk

FILLER_RE = re.compile(r"\b(um+|uh+|hm+|mm+|erm+|ah+|eh+)\b", re.IGNORECASE)
PUNCT_RE = re.compile(r"[.,!?]+(\s|$)")


def clean_chunk(raw_text: str) -> str:
    """Strip auto-inserted punctuation; collapse repeated whitespace."""
    text = PUNCT_RE.sub(" ", raw_text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def mark_fillers(text: str) -> str:
    """Wrap filler sounds in [brackets] so they're visible in plain text."""
    return FILLER_RE.sub(lambda m: f"[{m.group(0)}]", text)


class PauseTyper:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.mic = sr.Microphone()
        self.listening = False
        self.last_speech_end = None
        self._stop_background = None

        with self.mic as source:
            print("Calibrating for ambient noise... stay quiet for a moment.")
            self.recognizer.adjust_for_ambient_noise(source, duration=1)
        print("Ready. Press", HOTKEY, "to start/stop listening.")

    def _type_gap_if_needed(self, now_ms):
        if self.last_speech_end is None:
            return
        silence_ms = now_ms - self.last_speech_end
        if silence_ms <= PAUSE_THRESHOLD_MS:
            return
        extra_ms = silence_ms - PAUSE_THRESHOLD_MS
        space_count = min(int(extra_ms // MS_PER_EXTRA_SPACE) + 1, MAX_EXTRA_SPACES)
        keyboard.write(" " * space_count)

    def _on_audio(self, recognizer, audio):
        now_ms = time.time() * 1000
        try:
            raw_text = recognizer.recognize_google(audio)
        except sr.UnknownValueError:
            return  # couldn't understand that chunk, skip it silently
        except sr.RequestError as e:
            print("Recognition service error:", e)
            return

        clean = clean_chunk(raw_text)
        if not clean:
            return

        marked = mark_fillers(clean)

        self._type_gap_if_needed(now_ms)
        keyboard.write((" " if self.last_speech_end is not None else "") + marked)
        self.last_speech_end = time.time() * 1000

    def start(self):
        if self.listening:
            return
        self.listening = True
        self.last_speech_end = None
        print("Listening... speak now. Press", HOTKEY, "again to stop.")
        self._stop_background = self.recognizer.listen_in_background(
            self.mic, self._on_audio, phrase_time_limit=PHRASE_TIME_LIMIT
        )

    def stop(self):
        if not self.listening:
            return
        self.listening = False
        if self._stop_background:
            self._stop_background(wait_for_stop=False)
        print("Stopped.")

    def toggle(self):
        if self.listening:
            self.stop()
        else:
            self.start()


def main():
    typer = PauseTyper()
    keyboard.add_hotkey(HOTKEY, typer.toggle)
    print("Press Ctrl+C in this window to quit entirely.")
    try:
        keyboard.wait()  # block forever, hotkey handles everything
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
