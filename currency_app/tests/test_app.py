import json
from types import SimpleNamespace as NS

import numpy as np
import pytest
from PIL import Image

import agent
import messages
from classifier import VALUES, OnnxModel, Prediction
from amounts import parse_amount
from tools import Tools
from wallet import Wallet


def sure(value=100):
    return Prediction(value, 0.95, 0.8)


def test_total_add_remove_reset():
    w = Wallet()
    assert "total is Rs 100." in Tools(w, sure(100), "a").run("add_note")[0]
    assert "total is Rs 600." in Tools(w, sure(500), "b").run("add_note")[0]
    assert "already added" in Tools(w, sure(500), "b").run("add_note")[0]
    assert w.total == 600
    assert Tools(w).run("remove_last_note")[0] == "Removed Rs 500. Your total is Rs 100."
    Tools(w).run("reset_total")
    assert w.total == 100                      # first request only asks
    Tools(w).run("get_total")
    Tools(w).run("reset_total")
    assert w.total == 100                      # another action cancels the first request
    Tools(w).run("reset_total")
    assert w.total == 0
    assert Tools(w).run("remove_last_note") == messages.nothing_to_remove()


@pytest.mark.parametrize("bill,ending", [
    (1200, "You need Rs 700 more."), (500, "You have exactly enough."), (450, "You should get Rs 50 back.")])
def test_bill(bill, ending):
    w = Wallet()
    Tools(w, sure(500), "a").run("add_note")
    assert agent.run(f"bill {bill}", Tools(w))[0][0].endswith(ending)
    agent.run("remove the bill", Tools(w))
    assert w.bill is None and w.total == 500


def test_count():
    w = Wallet()
    for i, v in enumerate([500, 100, 500]):
        w.add(i, v)
    ask = lambda text: agent.run(text, Tools(w))[0][0]
    assert ask("how many notes") == "You have 3 notes: 2 of Rs 500, 1 of Rs 100."
    assert ask("how many 500 notes do I have") == "You have 2 Rs 500 notes."
    assert ask("پانچ سو کے کتنے نوٹ ہیں") == "You have 2 Rs 500 notes."


@pytest.mark.parametrize("text,amount", [
    ("bill 1200", 1200), ("bill is 1,250 rupees", 1250), ("بل ۱۲۰۰ ہے", 1200),
    ("بل بارہ سو پچاس روپے", 1250), ("ایک ہزار دو سو", 1200), ("ساڑھے پانچ سو", 550),
    ("ڈیڑھ ہزار", 1500), ("ڈھائی سو", 250), ("سوا سو", 125), ("پونے دو سو", 175),
    ("do hazar", 2000), ("bill 5 hazar 200", 5200), ("bill 1200 kar do", 1200),
    ("one thousand two hundred and fifty five", 1255), ("twenty five", 25),
    ("پانچ ہزار تین سو بیس", 5320), ("ek lakh", 100000),
    ("bill", None), ("how much do I have", None), ("500 or 1000", None), ("12.50", None),
    ("0", None), ("99999999", None), ("یہ شامل کر دو", None), ("5 6", None),
])
def test_amounts(text, amount):
    assert parse_amount(text) == amount


@pytest.mark.parametrize("prediction,expected", [
    (None, messages.no_photo()),
    (Prediction(None, 0.99, 0.8), messages.not_a_note()),
    (Prediction(100, 0.79, 0.8), messages.unsure()),
])
def test_unsure_is_never_added(prediction, expected):
    w = Wallet()
    assert Tools(w, prediction, "a").add_note() == expected
    assert w.total == 0


@pytest.mark.parametrize("text,tool", [
    ("add this", "add_note"), ("what is my total?", "get_total"),
    ("remove it", "remove_last_note"), ("reset", "reset_total"),
    ("which note is this", "classify_note"), ("isko jama karo", "add_note"),
    ("mere kul kitne hain", "get_total"), ("یہ شامل کرو", "add_note"),
    ("hello", None), ("bill 1200 ka hai", "set_bill"), ("bill hata do", "clear_bill"),
    ("clear the bill", "clear_bill"), ("بل بارہ سو", "set_bill"), ("kitne note hain", "count_notes"),
    ("yeh kitne ka note hai", "classify_note"), ("مجھے کتنے پیسے واپس ملیں گے", "get_total"),
])
def test_rules(text, tool):
    assert agent.choose_by_rules(text) == tool


def fake_groq(name=None, error=None):
    def create(**_):
        if error:
            raise error
        calls = [NS(function=NS(name=name))] if name else None
        return NS(choices=[NS(message=NS(tool_calls=calls))])
    return NS(chat=NS(completions=NS(create=create)))


def test_llm_picks_tool_and_failure_falls_back():
    w = Wallet()
    tools = Tools(w, sure(), "a")
    assert agent.run("count it", tools, client=fake_groq("add_note")) == (
        ("Added Rs 100. Your total is Rs 100.", messages.added(100, w)[1]), "llm", "add_note")
    assert agent.run("total", tools, client=fake_groq(error=OSError())) == (messages.total(w), "rules", "get_total")
    assert agent.run("x", tools, client=fake_groq("made_up"))[0] == messages.not_understood()


def test_every_value_has_urdu():
    assert all(messages.note(v) for v in VALUES)


@pytest.mark.parametrize("layout", ["NCHW", "NHWC"])
def test_real_model_file(tmp_path, layout):
    """A tiny ONNX model whose scores always favour the 6th label (1000)."""
    import onnx
    from onnx import TensorProto as T, helper as h, numpy_helper as nh
    shape = [1, 3, 224, 224] if layout == "NCHW" else [1, 224, 224, 3]
    scores = np.array([[0, 0, 0, 0, 0, 9, 0, 0]], np.float32)
    graph = h.make_graph(
        [h.make_node("ReduceMean", ["x"], ["m"], keepdims=0),
         h.make_node("Mul", ["m", "zero"], ["z"]), h.make_node("Add", ["s", "z"], ["y"])],
        "g", [h.make_tensor_value_info("x", T.FLOAT, shape)],
        [h.make_tensor_value_info("y", T.FLOAT, [1, 8])],
        [nh.from_array(scores, "s"), nh.from_array(np.float32(0), "zero")])
    onnx.save(h.make_model(graph, opset_imports=[h.make_opsetid("", 18)], ir_version=10),
              tmp_path / "model.onnx")
    (tmp_path / "config.json").write_text(json.dumps({
        "labels": ["10", "20", "50", "100", "500", "1000", "5000", "other"], "threshold": 0.8,
        "image_size": 224, "layout": layout, "pixels": "imagenet", "output": "logits"}))
    p = OnnxModel(tmp_path).predict(Image.new("RGBA", (640, 300)))
    assert p.value == 1000 and p.is_sure


def test_note_colours_are_readable():
    """White text on every note colour meets WCAG AA (4.5 to 1)."""
    import look
    for colour in look.COLOURS.values():
        rgb = [int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        r, g, b = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
        assert 1.05 / (0.2126 * r + 0.7152 * g + 0.0722 * b + 0.05) >= 4.5


def test_both_languages_have_the_same_labels():
    assert messages.LABELS["en"].keys() == messages.LABELS["ur"].keys()


def test_offline_voice(tmp_path):
    import speech
    calls = []

    def make(text, lang):
        calls.append(text)
        if len(calls) == 3:
            raise OSError("no internet")
        return b"mp3"

    total = 2 * len(messages.fixed())
    assert speech.save_offline(tmp_path, make) == total - 2   # stops, keeps what it has
    assert speech.save_offline(tmp_path, make) == 0           # continues later
    assert len(list(tmp_path.glob("*.mp3"))) == total


@pytest.mark.parametrize("colour", ["green", "white", "black", (120, 118, 110)])
def test_plain_picture_is_not_a_note(colour):
    from classifier import FakeModel, read
    p = read(FakeModel(100, 0.99), Image.new("RGB", (640, 480), colour))
    assert not p.is_note
    assert Tools(Wallet(), p, "a").run("classify_note") == messages.not_a_note()


def test_tool_calling_over_http():
    """Real Groq client against a small local server: checks what is sent and received."""
    import threading
    from http.server import BaseHTTPRequestHandler, HTTPServer
    from groq import Groq
    sent = {}

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            sent.update(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
            body = json.dumps({"id": "1", "object": "chat.completion", "created": 1, "model": "m", "choices": [{
                "index": 0, "finish_reason": "tool_calls", "message": {"role": "assistant", "content": None,
                    "tool_calls": [{"id": "c", "type": "function",
                                    "function": {"name": "add_note", "arguments": "{}"}}]}}]}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *_):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    import httpx
    client = Groq(api_key="x", base_url=f"http://127.0.0.1:{server.server_port}",
                  http_client=httpx.Client(trust_env=False))
    w = Wallet()
    # No keyword matches this sentence, so only tool calling can answer it.
    reply, how, tool = agent.run("put it with the others", Tools(w, sure(), "a"), client=client)
    server.shutdown()
    assert (how, tool, w.total) == ("llm", "add_note", 100)
    assert {t["function"]["name"] for t in sent["tools"]} == set(agent.DESCRIPTIONS)
    assert all(t["function"]["parameters"]["properties"] == {} for t in sent["tools"])


def test_real_model_in_the_app():
    import classifier
    if not classifier.real_model_exists():
        pytest.skip("no trained model")
    model = OnnxModel()
    assert [l for l in model.labels if l.isdigit()] == [str(v) for v in VALUES]
    assert model.session.run(None, {model.input_name: model.prepare(Image.new("RGB", (640, 480)))})[0].shape == (1, 8)
    assert not classifier.read(model, Image.new("RGB", (640, 480), "green")).is_note
