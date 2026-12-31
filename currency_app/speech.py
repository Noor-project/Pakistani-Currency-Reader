"""Text to audio with gTTS (needs internet), and saved audio for offline use.

Fixed sentences are saved in the voice folder. The app does this by itself the
first time it runs with internet. To do it by hand: python speech.py
"""
import hashlib
from io import BytesIO
from pathlib import Path

import messages

FOLDER = Path(__file__).parent / "voice"


def path_for(text, lang, folder=FOLDER):
    return Path(folder) / f"{lang}-{hashlib.sha256(text.encode()).hexdigest()[:16]}.mp3"


def from_google(text, lang):
    from gtts import gTTS
    audio = BytesIO()
    gTTS(text=text, lang=lang, timeout=10).write_to_fp(audio)
    return audio.getvalue()


def speak(text, lang="ur"):
    saved = path_for(text, lang)
    return saved.read_bytes() if saved.exists() else from_google(text, lang)


def save_offline(folder=FOLDER, make=from_google):
    """Saves every fixed sentence. Returns how many are still missing."""
    todo = [(text, lang) for pair in messages.fixed() for text, lang in zip(pair, ("en", "ur"))]
    todo = [(t, l) for t, l in todo if not path_for(t, l, folder).exists()]
    Path(folder).mkdir(exist_ok=True)
    for done, (text, lang) in enumerate(todo):
        try:
            audio = make(text, lang)
        except Exception:   # no internet: try again next time
            return len(todo) - done
        target = path_for(text, lang, folder)
        part = target.with_suffix(".part")
        part.write_bytes(audio)
        part.replace(target)
    return 0


if __name__ == "__main__":
    missing = save_offline()
    print("Offline voice is ready." if not missing else
          f"{missing} sentences are missing. Check the internet and run this again.")
