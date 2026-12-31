"""How the app looks: colours, styles and the banknote-shaped answer panel."""
from base64 import b64encode
from math import cos, pi, sin

from messages import KEYS, URDU_VALUES, bill_status

# Close to the main colour of each real note, dark enough for white text.
# Colour helps people with low vision, but the value is always written and spoken too.
COLOURS = {10: "#3B7337", 20: "#A8480F", 50: "#6B3F8C", 100: "#B0243A",
           500: "#0F5C4A", 1000: "#1E4C94", 5000: "#7F5A00"}

CSS = """
<style>
.block-container {max-width: 1120px; padding-top: 2rem; padding-bottom: 3rem;}
h1 {font-size: 1.9rem !important; font-weight: 700 !important; letter-spacing: -.02em; padding: 0 !important;}
[data-testid="stHeading"]:has(h1) {margin-bottom: .75rem;}
[data-testid="stButtonGroup"] button {min-height: 3rem;}
[data-testid="stButtonGroup"] button:is([aria-checked="true"], [data-selected="true"], [kind$="Active"], [data-testid$="Active"]) {
  background: #12312A !important; color: #fff !important;}
h2 {font-size: 1.25rem !important; font-weight: 700 !important; padding: 0 0 .6rem !important;}

/* Large targets and a focus ring that is easy to see */
.stButton button, .stFormSubmitButton button {min-height: 3.5rem; border-width: 2px;}
.stButton button p, .stFormSubmitButton button p {font-weight: 700; font-size: 1.05rem;}
.st-key-add button {min-height: 4.5rem;}
.st-key-add button p {font-size: 1.35rem; font-family: Bricolage, sans-serif;}
.stTextInput input {min-height: 3.4rem; font-size: 1.05rem;}
.stTextInput div[data-baseweb="input"] {height: auto;}
[data-testid="stCameraInputButton"] {min-height: 4.5rem; font-size: 1.3rem; font-weight: 700;
  background: #12312A; color: #fff;}
[data-testid="stCameraInputButton"]:hover {background: #0E211C; color: #fff;}
[data-testid="stCameraInputButton"]:disabled {background: #EAF0ED; color: #40554E;}
button:focus-visible, input:focus-visible, summary:focus-visible, [role="radio"]:focus-visible {
  outline: 4px solid #1E4C94 !important; outline-offset: 3px !important;}

.urdu {font-family: Nastaliq, serif; direction: rtl; line-height: 2.1;}

/* The answer: a panel with the proportions of a banknote */
.note {position: relative; overflow: hidden; box-sizing: border-box; min-height: 17rem;
  border-radius: 6px; padding: 1.5rem 1.75rem; display: flex; flex-direction: column;
  justify-content: space-between; color: #fff; container-type: inline-size;}
.note.sure::before {content: ""; position: absolute; right: -5rem; top: calc(50% - 12rem);
  width: 24rem; height: 24rem; background: url("ROSETTE") center / contain no-repeat; opacity: .2;}
.note > div {position: relative;}
.note .amount {font-family: Bricolage, sans-serif; font-weight: 800; line-height: .95;
  letter-spacing: -.045em; font-size: clamp(5rem, 31cqw, 10rem);}
.note .words {display: flex; justify-content: space-between; align-items: flex-end; gap: 1rem;}
.note .words .urdu {font-size: 2rem; font-weight: 700; line-height: 1.9;}
.note .rs {font-size: 1.4rem; font-weight: 700;}
.note.blank {color: #0E211C; background: #EAF0ED; justify-content: center; gap: .75rem;}
.note.retake {color: #0E211C; background: #fff; border: 6px solid #0E211C; justify-content: center; gap: .75rem;}
.note .headline {font-family: Bricolage, sans-serif; font-weight: 700; font-size: 2.1rem;
  line-height: 1.1; letter-spacing: -.02em;}
.note .urdu.line {font-size: 1.4rem;}
.note .help {font-size: 1.1rem; line-height: 1.45; max-width: 26rem;}

.reply {border-left: 6px solid #12312A; padding: .25rem 0 .25rem 1rem;}
.reply p {margin: 0; font-family: Bricolage, sans-serif; font-size: 1.15rem; font-weight: 700;}
.reply p.urdu {font-family: Nastaliq, serif; font-size: 1.25rem; font-weight: 400;}

.total {font-family: Bricolage, sans-serif; font-weight: 800; font-size: 3.25rem;
  line-height: 1; letter-spacing: -.03em;}
.notes {display: flex; flex-wrap: wrap; gap: .4rem; list-style: none; margin: .9rem 0 0 !important; padding: 0 !important;}
.notes li {margin: 0 !important; font-family: Bricolage, sans-serif; color: #fff; font-weight: 700; border-radius: 3px; padding: .45rem .8rem; font-size: 1.05rem;}
.keys {display: flex; flex-wrap: wrap; gap: .5rem 1.6rem; list-style: none; margin: 0 !important; padding: 0 !important;}
.keys li {margin: 0 !important; font-size: 1rem;}
kbd {font: 700 .95rem Atkinson, sans-serif; background: #EAF0ED; color: #0E211C; border: 1px solid #5C726B; border-radius: 4px; padding: .15rem .45rem; margin-right: .35rem;}
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] * {color: #0E211C !important; opacity: 1 !important;}
[data-testid="stCaptionContainer"] code {background: #EAF0ED !important;}
.quiet.bill {font-weight: 700;}
.quiet {margin: .6rem 0 0; font-size: 1.05rem;}
.st-key-bill_box input {min-height: 3.4rem;}
[data-testid="stAudioInput"] {width: 100%;}
@media (max-width: 640px) {
  .note {min-height: 14rem; padding: 1.1rem 1.25rem;}
  .note .words .urdu {font-size: 1.6rem;}
}
@media (prefers-reduced-motion: no-preference) {
  .note.sure::before {animation: settle .7s ease-out;}
  @keyframes settle {from {transform: rotate(-40deg); opacity: 0;}}
}
</style>
"""


def rosette():
    """An engraved-style rosette drawn from a formula, not copied from a real note."""
    rings = []
    for size, wave, petals in ((62, 34, 12), (40, 22, 9), (20, 14, 7)):
        for turn in range(5):
            points = []
            for i in range(241):
                t = 2 * pi * i / 240
                r = size + wave * sin(petals * t + turn * 2 * pi / 5)
                points.append(f"{100 + r * cos(t):.1f},{100 + r * sin(t):.1f}")
            rings.append(f'<polygon points="{" ".join(points)}"/>')
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" fill="none" '
           f'stroke="#fff" stroke-width=".7">{"".join(rings)}</svg>')
    return "data:image/svg+xml;base64," + b64encode(svg.encode()).decode()


CSS = CSS.replace("ROSETTE", rosette())


def answer_panel(prediction, labels):
    if prediction is None:
        return ('<div class="note blank"><div class="headline">Show me a note</div>'
                '<div class="urdu line" lang="ur">مجھے نوٹ دکھائیں</div>'
                f'<div class="help">{labels["help_empty"]}</div></div>')
    if not prediction.is_sure:
        if prediction.is_note:
            title, urdu = "I am not sure", "مجھے یقین نہیں ہے"
        else:
            title, urdu = "I cannot see a note", "مجھے نوٹ نظر نہیں آیا"
        return (f'<div class="note retake"><div class="headline">{title}</div>'
                f'<div class="urdu line" lang="ur">{urdu}</div>'
                f'<div class="help">{labels["help_retake"]}</div></div>')
    value = prediction.value
    return (f'<div class="note sure" style="background:{COLOURS[value]}">'
            f'<div class="rs">Rupees</div><div class="amount">{value}</div>'
            f'<div class="words"><span>{prediction.confidence:.0%} {labels["sure"]}</span>'
            f'<span class="urdu" lang="ur">{URDU_VALUES[value]} روپے</span></div></div>')


def reply_line(reply):
    english, urdu = reply
    return (f'<div class="reply"><p>{english}</p>'
            f'<p class="urdu" lang="ur">{urdu}</p></div>')


def total_view(wallet, labels, urdu_page):
    html = f'<div class="total">Rs {wallet.total:,}</div>'
    if wallet.bill is not None:
        english, urdu = bill_status(wallet.bill, wallet.total)
        html += (f'<p class="quiet urdu" lang="ur">{urdu}</p>' if urdu_page
                 else f'<p class="quiet bill">{english}</p>')
    if not wallet.notes:
        return html + f'<p class="quiet">{labels["empty"]}</p>'
    items = "".join(f'<li style="background:{COLOURS[v]}">{v}</li>' for _, v in wallet.notes)
    return html + f'<ul class="notes" aria-label="Notes added">{items}</ul>'


def key_list(labels):
    items = "".join(f'<li><kbd>Alt + {key}</kbd> <span>{labels[name]}</span></li>' for key, name in KEYS)
    return f'<ul class="keys">{items}</ul>'


# Added when the page is in Urdu.
URDU_CSS = """
<style>
h1, h2, .stButton button p, .stFormSubmitButton button p, [data-testid="stButtonGroup"] button p,
[data-testid="stButtonGroup"] button span, label p, .note .help, .quiet, [data-testid="stCaptionContainer"] p,
[data-testid="stAlertContainer"] p {font-family: Nastaliq, serif !important; letter-spacing: 0 !important;
  line-height: 2.1 !important;}
h1, h2, .note .help, .quiet, [data-testid="stCaptionContainer"] p, [data-testid="stAlertContainer"] p {
  direction: rtl; text-align: right;}
.note .help {max-width: none;}
.note .headline {display: none;}
.keys {direction: rtl;}
.keys span {font-family: Nastaliq, serif; line-height: 2.1;}
kbd {direction: ltr; display: inline-block; margin: 0 0 0 .35rem;}
.note .urdu.line {font-size: 2rem; font-weight: 700;}
.total {text-align: right;}
.notes {justify-content: flex-end;}
label[data-testid="stWidgetLabel"] {width: 100%; justify-content: flex-end;}
.stTextInput div[data-baseweb], .stTextInput div:has(> input) {height: auto !important; min-height: 4rem;}
.stTextInput input {direction: rtl; font-family: Nastaliq, serif; min-height: 4rem; line-height: 2;}
</style>
"""
