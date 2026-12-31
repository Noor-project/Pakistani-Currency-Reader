"""Keyboard keys and screen reader support for the whole page.

Alt + key presses a button from anywhere, so nobody has to search for it.
"""
import streamlit as st

HTML = '<p role="status" aria-live="assertive"></p>'
CSS = "p {position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); margin: 0;}"

JS = """
const listeners = new WeakMap();
const TARGETS = {
  KeyA: ".st-key-add button", KeyZ: ".st-key-remove button", KeyT: ".st-key-hear_total button",
  KeyR: ".st-key-repeat button", KeyH: ".st-key-help button",
  KeyP: "[data-testid=stCameraInputButton]", KeyM: "[data-testid=stAudioInput] button",
};

export default function ({ parentElement, data }) {
  document.documentElement.lang = data.lang;
  const name = (query, label) => document.querySelectorAll(query).forEach((e) => {
    if (e.getAttribute("aria-label") !== label) e.setAttribute("aria-label", label);
  });
  const names = () => {
    document.querySelectorAll("[data-testid=stCameraInputButton]").forEach((e) => {
      const taken = !!document.querySelector("[data-testid=stCameraInput] img");
      const label = taken ? data.retake : data.take;
      if (e.getAttribute("aria-label") !== label) e.setAttribute("aria-label", label);
    });
    const mic = document.querySelector("[data-testid=stAudioInput] button");
    if (mic && mic.getAttribute("aria-label") !== data.mic) mic.setAttribute("aria-label", data.mic);
    name("audio", data.player);
  };

  // Read by the screen reader only when the app itself could not speak.
  const line = parentElement.querySelector("p");
  line.lang = data.lang;
  if (line.dataset.count !== String(data.count)) {
    line.dataset.count = data.count;
    line.textContent = data.announce;
  }

  const old = listeners.get(parentElement);
  if (old) old();
  names();
  const timer = setInterval(names, 700);
  const press = (event) => {
    if (!event.altKey || event.ctrlKey || event.metaKey || event.repeat) return;
    const button = TARGETS[event.code] && document.querySelector(TARGETS[event.code]);
    if (!button) return;
    event.preventDefault();
    button.click();
  };
  document.addEventListener("keydown", press, true);
  const stop = () => {
    clearInterval(timer);
    document.removeEventListener("keydown", press, true);
    listeners.delete(parentElement);
  };
  listeners.set(parentElement, stop);
  return stop;
}
"""

_component = st.components.v2.component("page_keys", html=HTML, css=CSS, js=JS)


def page_keys(labels, lang, announce, count):
    names = {k: labels[k] for k in ("take", "retake", "mic", "player")}
    _component(data=names | {"lang": lang, "announce": announce, "count": count}, key="page_keys")
