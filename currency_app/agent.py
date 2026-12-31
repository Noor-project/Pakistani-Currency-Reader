"""Understands a typed request and picks one tool.

The language model (Groq) only chooses WHICH tool to run. The amount and the
reply come from our own code. Without a key or internet, keyword rules are used.
"""
import re

import messages

DEFAULT_MODEL = "openai/gpt-oss-120b"

DESCRIPTIONS = {
    "classify_note": "Say the value of the note in the current photo.",
    "add_note": "Add the note in the current photo to the running total.",
    "remove_last_note": "Undo: remove the most recently added note from the total.",
    "reset_total": "Set the running total back to zero.",
    "get_total": "Say the running total, and what is short or due back if there is a bill.",
    "count_notes": "Say how many notes were added, of all values or of one value.",
    "set_bill": "The user states a bill or price to pay. Another part of the app reads the amount.",
    "clear_bill": "Remove the bill only, keeping the total.",
}

SYSTEM = (
    "You control a Pakistani banknote reader for blind users. The user may write or speak in "
    "English, Urdu or Roman Urdu. Call exactly one tool that matches the request. "
    "If no tool matches, reply with the single word NONE and call no tool."
)

_BILL = r"(\bbill\b|\bبل\b)"
_DROP = r"(\b(clear|remove|delete|cancel|hata\w*|khatam)\b|ہٹا|ختم)"

# Checked in this order.
RULES = [
    ("clear_bill", rf"{_BILL}.*{_DROP}|{_DROP}.*{_BILL}"),
    ("set_bill", _BILL),
    ("reset_total", r"\b(reset|clear|start over|zero|sifar)\b|صفر"),
    ("count_notes", r"\b(how many|ginti|kitn[ey] note)\b|کتنے نوٹ|گنتی"),
    ("remove_last_note", r"\b(remove|undo|delete|subtract|minus|nikal\w*|hata\w*)\b|نکال|ہٹا"),
    ("add_note", r"\b(add|plus|include|jama|shamil)\b|شامل|جمع"),
    ("get_total", r"\b(total|sum|kul|paise|how much (do i have|money)|change|baqi|wapas)\b"
                  r"|\bکل\b|ٹوٹل|پیسے|رقم|واپس|باقی"),
    ("classify_note", r"\b(what|which|value|read|note|kitn\w*|kya|kaun\w*)\b|نوٹ|کتن"),
]


def choose_by_rules(text):
    for name, pattern in RULES:
        if re.search(pattern, text.lower()):
            return name
    return None


def choose_by_llm(text, api_key, model=DEFAULT_MODEL, client=None):
    if client is None:
        from groq import Groq
        client = Groq(api_key=api_key, timeout=10, max_retries=1)
    reply = client.chat.completions.create(
        model=model,
        temperature=0,
        messages=[{"role": "system", "content": SYSTEM}, {"role": "user", "content": text}],
        tools=[{"type": "function", "function": {
            "name": name, "description": description,
            "parameters": {"type": "object", "properties": {}}}}
            for name, description in DESCRIPTIONS.items()],
        tool_choice="auto",
    )
    calls = reply.choices[0].message.tool_calls
    name = calls[0].function.name if calls else None
    return name if name in DESCRIPTIONS else None


def run(text, tools, api_key=None, model=DEFAULT_MODEL, client=None):
    """Returns ((English, Urdu), how, tool). how is 'llm' (tool calling) or 'rules'."""
    tools.text = text
    how = "rules"
    if api_key or client:
        try:
            name, how = choose_by_llm(text, api_key, model, client), "llm"
        except Exception:   # no internet, bad key, limit reached: keep working
            name = choose_by_rules(text)
    else:
        name = choose_by_rules(text)
    if name is None:
        return messages.not_understood(), how, None
    return tools.run(name), how, name
