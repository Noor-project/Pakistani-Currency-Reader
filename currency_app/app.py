"""Pakistani Currency Reader. Run with: streamlit run app.py"""
import base64
import hashlib
import os
import threading
from io import BytesIO

import streamlit as st
from PIL import Image

import agent
import listen
import look
import messages
from autocam import auto_camera
from classifier import FakeModel, OnnxModel, read, real_model_exists
from keys import page_keys
from speech import save_offline, speak
from tools import Tools
from wallet import Wallet

st.set_page_config(page_title="Pakistani Currency Reader", page_icon="💵", layout="wide")
st.html(look.CSS)
state = st.session_state
state.setdefault("wallet", Wallet())
state.setdefault("photo_id", None)
state.setdefault("prediction", None)
state.setdefault("reply", None)


@st.cache_resource
def load_real_model():
    return OnnxModel()


@st.cache_resource
def prepare_offline_voice():
    """Saves the fixed sentences once, in the background."""
    threading.Thread(target=save_offline, daemon=True).start()


@st.cache_data(show_spinner=False, max_entries=200)
def audio_for(text, lang):
    return speak(text, lang)


@st.cache_data(show_spinner=False, ttl=60)
def guide_clips(lang):
    """Spoken hints for the automatic camera. Missing ones are simply not spoken."""
    clips = {}
    for name in messages.GUIDES:
        try:
            audio = speak(messages.guide(name)[1 if lang == "ur" else 0], lang)
            clips[name] = base64.b64encode(audio).decode()
        except Exception:
            break
    return clips


def secret(name, default=None):
    if os.environ.get(name):
        return os.environ[name]
    try:
        return st.secrets.get(name, default)
    except Exception:   # no secrets.toml file
        return default


def say(reply):
    state.chosen = None
    state.reply = reply
    state.play = True
    state.count = state.get("count", 0) + 1


def current_tools(text=""):
    return Tools(state.wallet, state.prediction, state.photo_id, text)


def press(action, text=""):
    say(current_tools(text).run(action))


def ask(text):
    """One typed or spoken request."""
    reply, how, tool = agent.run(text, current_tools(), secret("GROQ_API_KEY"),
                         secret("GROQ_MODEL", agent.DEFAULT_MODEL))
    say(reply)
    state.chosen = (how, tool)


def send():
    if state.request.strip():
        state.heard = None
        ask(state.request)


def hear():
    if not state.voice:
        return
    try:
        state.heard = listen.transcribe(state.voice.getvalue(), lang, secret("GROQ_API_KEY"),
                                        secret("GROQ_VOICE_MODEL", listen.DEFAULT_MODEL))
    except Exception:   # no internet, bad key, limit reached
        state.heard = None
    if state.heard:
        ask(state.heard)
    else:
        say(messages.not_heard())


def set_bill():
    if state.bill_input:
        press("set_bill", str(state.bill_input))


def clear_bill():
    state.bill_input = None
    press("clear_bill")


def repeat():
    say(state.reply or current_tools().classify_note())


def read_photo(data, automatic=False):
    """Runs the model once per photo."""
    photo_id = hashlib.sha256(data).hexdigest()
    # Also re-read when the fake model's settings change.
    seen = (photo_id, model.value, model.confidence) if model.is_fake else photo_id
    if state.get("seen") == seen:
        return
    state.seen = seen
    try:
        prediction = read(model, Image.open(BytesIO(data)))
    except Exception as error:
        state.photo_id = state.prediction = state.reply = None
        st.error(f"{labels['bad_photo']} ({error})")
        return
    if automatic and not prediction.is_note and state.prediction and state.prediction.is_note:
        return   # the user is only putting the last note away, so keep it ready to add
    state.photo_id, state.prediction = photo_id, prediction
    press("classify_note")


prepare_offline_voice()

# ---------- model ----------
FAKE_VALUES = [100, 10, 20, 50, 500, 1000, 5000, "Not a note"]
if real_model_exists():
    model = load_real_model()
else:
    state.setdefault("fake_value", 100)
    state.setdefault("fake_sure", 95)
    fake = state.fake_value
    model = FakeModel(None if fake == "Not a note" else fake, state.fake_sure / 100)

# ---------- page ----------
state.setdefault("lang", "ur")
lang = state.lang or "ur"
urdu = lang == "ur"
labels = messages.LABELS[lang]
if urdu:
    st.html(look.URDU_CSS)

title, switch = st.columns([3, 1], vertical_alignment="center")
title.title(labels["title"])
switch.segmented_control("Language / زبان", ["ur", "en"], key="lang", required=True,
                         format_func={"ur": "اردو", "en": "English"}.get,
                         label_visibility="collapsed", width="stretch")
left, right = st.columns(2, gap="large")

with left:
    source = st.segmented_control(labels["photo"], ["camera", "auto", "upload"], default="camera" if model.is_fake else "auto",
                                  required=True, key="source", format_func=labels.get,
                                  label_visibility="collapsed", width="stretch")
    if state.get("last_source") != source:   # start clean in the new mode
        state.last_source = source
        state.photo_id = state.prediction = state.seen = state.reply = None

    if source == "auto":
        photo = auto_camera(labels, urdu, guide_clips(lang))
        if photo:
            read_photo(base64.b64decode(photo), automatic=True)
    else:
        if source == "camera":
            photo = st.camera_input(labels["photo"], label_visibility="collapsed")
        else:
            photo = st.file_uploader(labels["photo"], type=["jpg", "jpeg", "png", "webp"])
        if photo is None:
            state.photo_id = state.prediction = state.seen = None
        else:
            read_photo(photo.getvalue())
            if source == "upload" and state.prediction:
                st.image(photo.getvalue(), width="stretch")

with right:
    st.html(look.answer_panel(state.prediction, labels))

    ready = state.prediction is not None and state.prediction.is_sure
    add_label = labels["add"]
    if ready:
        value = state.prediction.value
        add_label = labels["add_value"].format(messages.URDU_VALUES[value] if urdu else value)
    st.button(add_label, key="add", on_click=press, args=("add_note",), width="stretch",
              type="primary" if ready else "secondary")
    again, hear_total = st.columns(2)
    again.button(labels["repeat"], key="repeat", on_click=repeat, width="stretch")
    hear_total.button(labels["hear_total"], key="hear_total", on_click=press, args=("get_total",),
                      width="stretch")
    silent = False

    if state.reply:
        # The panel already shows the note itself, so do not write it twice.
        if state.reply != current_tools().classify_note():
            st.html(look.reply_line(state.reply))
        try:
            # The browser will not replay identical audio, so each reply gets a unique
            # ending (ignored by the player). Two Rs 100 notes are then both spoken.
            audio = audio_for(state.reply[1 if urdu else 0], lang)
            audio += f"reply{state.get('count', 0)}".encode()
            st.audio(audio, format="audio/mp3", autoplay=state.get("play", False))
        except Exception:
            silent = True
            st.info(labels["no_voice"])
        state.play = False
        if state.get("chosen") and state.chosen[1]:
            how, tool = state.chosen
            st.caption(f"{labels['agent_llm' if how == 'llm' else 'agent_rules']}: `{tool}`")

st.space("small")
left, right = st.columns(2, gap="large")

with left:
    st.header(labels["total"])
    st.html(look.total_view(state.wallet, labels, urdu))
    remove, clear = st.columns(2)
    remove.button(labels["remove"], key="remove", on_click=press, args=("remove_last_note",),
                  width="stretch")
    clear.button(labels["clear_again" if state.wallet.confirming else "clear"], key="clear",
                 on_click=press, args=("reset_total",), width="stretch")

    with st.container(key="bill_box"):
        st.number_input(labels["bill"], min_value=1, max_value=1_000_000, value=None, step=10,
                        key="bill_input", placeholder="1200")
        set_button, clear_button = st.columns(2)
        set_button.button(labels["bill_set"], key="bill_set", on_click=set_bill, width="stretch")
        clear_button.button(labels["bill_clear"], key="bill_clear", on_click=clear_bill,
                            width="stretch")

with right:
    st.header(labels["speak"])
    if secret("GROQ_API_KEY"):
        st.audio_input(labels["speak_help"], key="voice", on_change=hear)
        if state.get("heard"):
            st.caption(f"{labels['heard']}: {state.heard}")
    else:
        st.info(labels["no_key"])
    with st.form("ask", clear_on_submit=True, border=False):
        st.text_input(labels["type"], key="request", placeholder=labels["examples"])
        st.form_submit_button(labels["send"], on_click=send, width="stretch")

with st.container(key="keys_box"):
    st.button(labels["keys_title"], key="help", on_click=lambda: say(messages.help_text()))
    st.html(look.key_list(labels))
page_keys(labels, lang, state.reply[1 if urdu else 0] if state.reply and silent else "",
          state.get("count", 0))

if model.is_fake:
    with st.expander("Demo mode: a fake model is answering"):
        st.write("Choose what it should say. This box disappears once the real model is "
                 "in the model folder.")
        st.selectbox("Value", FAKE_VALUES, key="fake_value")
        st.slider("Confidence %", 0, 100, key="fake_sure")
