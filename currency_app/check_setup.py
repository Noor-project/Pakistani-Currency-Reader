"""Proves on a real computer that every outside part works.

    python check_setup.py                    model, voice, AI agent, speech to text
    python check_setup.py path/to/photos     also tests photos sorted in folders
                                             named 10, 20, 50, 100, 500, 1000, 5000, not_a_note
"""
import os
import sys
import time
import tomllib
from pathlib import Path

from PIL import Image

import agent
import listen
import speech
from classifier import NOT_A_NOTE, VALUES, OnnxModel, read, real_model_exists

HERE = Path(__file__).parent
REQUESTS = [("add this", "add_note"), ("what is my total?", "get_total"),
            ("isko jama kar do", "add_note"), ("mere paas kitne paise hain", "get_total"),
            ("بل بارہ سو روپے ہے", "set_bill"), ("put the last one back in my pocket, I counted it by mistake", "remove_last_note")]
failed = 0


def show(ok, name, detail=""):
    global failed
    failed += ok is False
    print(f"{'PASS' if ok else 'FAIL' if ok is False else 'SKIP'}  {name}  {detail}")


def groq_key():
    file = HERE / ".streamlit" / "secrets.toml"
    saved = tomllib.loads(file.read_text(encoding="utf-8")) if file.exists() else {}
    return os.environ.get("GROQ_API_KEY") or saved.get("GROQ_API_KEY")


def check_model():
    if not real_model_exists():
        show(None, "Real model", "model.onnx and config.json are not in the model folder")
        return None
    try:
        model = OnnxModel()
        scene = Image.effect_noise((640, 480), 90).convert("RGB")
        answers = {"green": Image.new("RGB", (640, 480), "green"), "white": Image.new("RGB", (640, 480), "white"),
                   "random dots": scene}
        for name, image in answers.items():
            p = read(model, image)
            show(not p.is_sure, f"{name} picture is refused", f"value {p.value}, {p.confidence:.0%}")
        return model
    except Exception as error:
        show(False, "Real model", repr(error))


def check_voice():
    missing = speech.save_offline()
    show(missing == 0, "Offline voice files", f"{missing} missing" if missing else "all saved")
    try:
        audio = speech.from_google("آپ کے کل 1650 روپے ہیں۔", "ur")
        file = HERE / "voice-test.mp3"
        file.write_bytes(audio)
        show(True, "Urdu voice", f"now listen to {file.name}")
        return audio
    except Exception as error:
        show(False, "Urdu voice", repr(error))


def check_agent(key, audio):
    if not key:
        show(None, "AI agent and speech to text", "no Groq key in .streamlit/secrets.toml")
        return
    for text, expected in REQUESTS:
        try:
            tool = agent.choose_by_llm(text, key, os.environ.get("GROQ_MODEL", agent.DEFAULT_MODEL))
            show(tool == expected, f"Tool calling: {text}", f"called {tool}")
        except Exception as error:
            show(False, f"Tool calling: {text}", repr(error))
    if audio:
        try:
            show(bool(heard := listen.transcribe(audio, "ur", key, name="test.mp3")), "Speech to text", f"heard: {heard}")
        except Exception as error:
            show(False, "Speech to text", repr(error))


def check_photos(model, folder):
    right = unsure = wrong = 0
    seconds = []
    for label in [*map(str, VALUES), *NOT_A_NOTE]:
        for file in sorted((Path(folder) / label).glob("*")):
            if file.suffix.lower() not in (".jpg", ".jpeg", ".png", ".webp"):
                continue
            start = time.perf_counter()
            p = read(model, Image.open(file))
            seconds.append(time.perf_counter() - start)
            spoken = str(p.value) if p.is_sure else None
            if spoken is None:
                right += label in NOT_A_NOTE
                unsure += label not in NOT_A_NOTE
            elif spoken == label:
                right += 1
            else:
                wrong += 1
                print(f"      WRONG VALUE: {file} is {label}, app says {spoken} ({p.confidence:.0%})")
    n = right + unsure + wrong
    if not n:
        show(False, "Photo test", "no photos found")
        return
    print(f"      {n} photos: {right} right, {unsure} asked for a retake, {wrong} wrong value "
          f"({wrong / n:.1%}), {1000 * sum(seconds) / n:.0f} ms each")
    show(wrong == 0, "Photo test", "no wrong value spoken" if wrong == 0 else "see the list above")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    model = check_model()
    check_agent(groq_key(), check_voice())
    if len(sys.argv) > 1 and model:
        check_photos(model, sys.argv[1])
    print("\nAll checks that ran have passed." if not failed else f"\n{failed} checks failed.")
    sys.exit(bool(failed))
