"""Turns a spoken command into text with Whisper on Groq (needs key and internet)."""
DEFAULT_MODEL = "whisper-large-v3-turbo"
HINTS = {"ur": "یہ شامل کرو، نکالو، کل کتنے ہیں، کتنے نوٹ ہیں، بل بارہ سو",
         "en": "Add this, remove, what is my total, how many notes, bill 1200"}


def transcribe(audio, lang, api_key, model=DEFAULT_MODEL, client=None, name="command.wav"):
    if client is None:
        from groq import Groq
        client = Groq(api_key=api_key, timeout=20, max_retries=1)
    result = client.audio.transcriptions.create(
        file=(name, audio), model=model, language=lang, prompt=HINTS[lang], temperature=0)
    return result.text.strip()
