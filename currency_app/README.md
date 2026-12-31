# Pakistani Currency Reader: app

Reads a banknote photo, speaks its value in Urdu or English and keeps a running total.
It does not detect counterfeit notes.

## Run (Windows, VS Code terminal)

```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m streamlit run app.py
```

Needs Python 3.11 or newer. Speech needs internet.

Allow the camera and microphone when the browser asks. From a phone, the camera and
microphone work only over HTTPS (for example after deploying the app), not over a plain http address.

## What it can do

| Feature | How |
|---|---|
| Read a note | Camera, Automatic or Upload |
| Automatic camera | Hold a note still for about a second and the photo is taken by itself |
| Running total | Add, Remove last, Clear (asks twice) |
| Bill and change | Type or say "bill 1200". The app says what is short or due back |
| Count notes | "how many notes", "500 ke kitne note hain" |
| Voice commands | Press the microphone, speak, press again (needs a Groq key) |
| Urdu or English | Switch at the top. It changes the page and the voice |
| Keyboard control | Alt + A add, T total, Z remove last, R repeat, M speak, P take photo, H help. Works from anywhere on the page |
| Audio guidance | In Automatic, the app says when it is too dark, when to hold still and when it sees no note |
| Blank pictures | A plain or dark picture is refused before the model runs |
| Offline voice | Note values and fixed sentences are spoken without internet |

## Groq key (needed for voice commands and the AI agent)

Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and paste a Groq key.
Without a key, typed requests still work through keyword rules, and voice commands are off.
Recorded commands are sent to Groq to be turned into text. Note photos stay on the computer.

## Check that everything really works

```
.venv\Scripts\python check_setup.py
.venv\Scripts\python check_setup.py path\to\test\photos
```

It prints PASS, FAIL or SKIP for the real model, the Urdu voice (then listen to `voice-test.mp3`),
tool calling with the live AI agent, and speech to text. With a folder of photos sorted into
10, 20, 50, 100, 500, 1000, 5000 and not_a_note, it also reports wrong values, retakes and time per photo.

After each request the page shows whether the AI agent called the tool or keyword rules chose it.

## Offline voice

The first run with internet saves 42 short audio files in `voice/`. To do it by hand:

```
.venv\Scripts\python speech.py
```

Upload the `voice` folder to GitHub too. Sentences with changing amounts, such as totals,
still need internet to be spoken. They are always written on the screen.

## Files

| File | Job |
|---|---|
| app.py | The page |
| classifier.py | Runs the trained model (or a fake one if it is missing) |
| autocam.py | Automatic camera with spoken guidance |
| keys.py | Keyboard keys and screen reader support |
| check_setup.py | Checks the model, voice and AI agent on your computer |
| wallet.py | Notes, total and bill |
| amounts.py | Reads an amount from the user's words |
| tools.py | Actions shared by the buttons and the agent |
| agent.py | Picks a tool from a typed request |
| look.py | Colours, styles and the banknote panel |
| messages.py | English and Urdu sentences and labels |
| speech.py | Urdu and English voice (gTTS), and offline audio |
| listen.py | Spoken command to text (Whisper on Groq) |
| static/ | Fonts, stored locally (open licences included) |
| model/ | The trained model and its settings |

## Tests

```
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m pytest
```
