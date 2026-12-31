"""Automatic camera: takes a photo by itself when the view is steady and has changed."""
import streamlit as st

HTML = """
<video autoplay playsinline muted></video>
<p role="status"></p>
"""

CSS = """
video {width: 100%; aspect-ratio: 4 / 3; object-fit: cover; background: #0E211C;
  border-radius: 6px; display: block; box-sizing: border-box; border: 6px solid #EAF0ED;}
video.still {border-color: #1E4C94;}
video.done {border-color: #12312A;}
p {margin: .6rem 0 0; font: 700 1.15rem/1.5 Atkinson, sans-serif; color: #0E211C;}
p.urdu {font-family: Nastaliq, serif; direction: rtl; line-height: 2.1;}
"""

JS = """
const cameras = new WeakMap();
const EVERY = 200, STEADY_CHECKS = 5, MOVING = 6, CHANGED = 14, DARK = 35;
const PATIENCE = 4000, AGAIN = 9000;   // ms before the first spoken hint, and between hints

const difference = (a, b) => {
  let sum = 0;
  for (let i = 0; i < a.length; i++) sum += Math.abs(a[i] - b[i]);
  return sum / a.length;
};

export default function ({ parentElement, data, setStateValue }) {
  const old = cameras.get(parentElement);
  if (old) { old.update(data, setStateValue); return old.stop; }

  const video = parentElement.querySelector("video");
  const line = parentElement.querySelector("p");
  const small = document.createElement("canvas");
  small.width = 48; small.height = 36;
  const pen = small.getContext("2d", { willReadFrequently: true });
  let text = data, send = setStateValue, status = "auto_start";
  let stream = null, timer = null, stopped = false;
  let previous = null, captured = null, steady = 0;

  const show = (name) => {
    status = name;
    if (line.textContent !== text[name]) line.textContent = text[name];
    line.className = text.urdu ? "urdu" : "";
    video.className = name === "auto_still" ? "still" : name === "auto_done" ? "done" : "";
  };

  // Spoken guidance for people who cannot see the picture. Silent while an answer is playing.
  const player = new Audio();
  let since = Date.now(), waiting = "", hinted = 0;
  const guide = (name) => {
    if (name !== waiting) { waiting = name; since = Date.now(); }
    const now = Date.now();
    const answer = [...document.querySelectorAll("audio")].some((a) => !a.paused);
    if (answer) { hinted = now; return; }
    if (!text.clips[name] || now - since < PATIENCE || now - hinted < AGAIN) return;
    hinted = now;
    player.src = "data:audio/mp3;base64," + text.clips[name];
    player.play().catch(() => {});
  };

  const look = () => {
    pen.drawImage(video, 0, 0, 48, 36);
    const p = pen.getImageData(0, 0, 48, 36).data;
    const grey = new Float32Array(48 * 36);
    for (let i = 0; i < grey.length; i++)
      grey[i] = 0.3 * p[4 * i] + 0.59 * p[4 * i + 1] + 0.11 * p[4 * i + 2];
    return grey;
  };

  const check = () => {
    if (!video.videoWidth) return;
    const now = look();
    steady = previous && difference(now, previous) < MOVING ? steady + 1 : 0;
    previous = now;
    if (now.reduce((a, b) => a + b, 0) / now.length < DARK) {
      steady = 0; show("auto_dark"); guide("auto_dark"); return;
    }
    const fresh = !captured || difference(now, captured) > CHANGED;
    if (!fresh) { if (status === "auto_dark") show("auto_wait"); guide("auto_wait"); return; }
    if (steady < STEADY_CHECKS) { show("auto_still"); guide("auto_still"); return; }
    player.pause(); hinted = Date.now();
    captured = now;
    const big = document.createElement("canvas");
    const scale = Math.min(1, 960 / video.videoWidth);
    big.width = Math.round(video.videoWidth * scale);
    big.height = Math.round(video.videoHeight * scale);
    big.getContext("2d").drawImage(video, 0, 0, big.width, big.height);
    if (navigator.vibrate) navigator.vibrate(80);
    send("photo", big.toDataURL("image/jpeg", 0.88).split(",")[1]);
    show("auto_done");
  };

  const stop = () => {
    stopped = true;
    clearInterval(timer);
    player.pause();
    if (stream) stream.getTracks().forEach((t) => t.stop());
    cameras.delete(parentElement);
  };

  const update = (newText, newSend) => { text = newText; send = newSend; show(status); };
  cameras.set(parentElement, { update, stop });
  show("auto_start");
  (async () => {
    try {
      const opened = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: "environment", width: { ideal: 1280 } }, audio: false });
      if (stopped) { opened.getTracks().forEach((t) => t.stop()); return; }
      stream = opened;
      video.srcObject = stream;
      timer = setInterval(check, EVERY);
    } catch (error) { show("auto_error"); }
  })();
  return stop;
}
"""

_component = st.components.v2.component("auto_camera", html=HTML, css=CSS, js=JS)


def auto_camera(labels, urdu, clips):
    """Shows the camera. clips: spoken hints as base64 MP3, by name. Returns the latest photo as base64 JPEG, or None."""
    data = {k: v for k, v in labels.items() if k.startswith("auto_")} | {
        "urdu": urdu, "clips": clips}
    return _component(data=data, key="auto_camera", on_photo_change=lambda: None).photo
