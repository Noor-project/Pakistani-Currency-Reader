"""Every sentence the app says, as (English, Urdu), and the labels on the page."""

URDU_VALUES = {10: "دس", 20: "بیس", 50: "پچاس", 100: "سو",
               500: "پانچ سو", 1000: "ایک ہزار", 5000: "پانچ ہزار"}

LABELS = {
    "en": {
        "title": "Pakistani Currency Reader", "camera": "Camera", "auto": "Automatic",
        "upload": "Upload", "photo": "Photo of the note", "add": "Add to total",
        "add_value": "Add Rs {} to total", "repeat": "Say it again", "total": "Your total",
        "remove": "Remove last", "clear": "Clear total", "clear_again": "Press again to clear",
        "empty": "Notes you add will appear here.", "bill": "Bill to pay",
        "bill_set": "Set bill", "bill_clear": "Remove bill", "speak": "Say what you want",
        "speak_help": "Press the microphone, speak, then press it again to stop.",
        "type": "Or type it", "examples": "add this, what is my total?, bill 1200",
        "send": "Send", "heard": "Heard",
        "no_key": "Voice commands need a Groq key. See README. Typing works without it.",
        "no_voice": "This sentence needs internet to be spoken. Check the connection, then "
                    "press Say it again.",
        "bad_photo": "This photo could not be read. Try another one.",
        "help_empty": "Take or upload a photo with the whole note in the picture.",
        "help_retake": "Take another photo. Use good light, flatten the note and keep all of "
                       "it in the picture.",
        "sure": "sure",
        "auto_start": "Starting the camera", "auto_wait": "Hold a note still in front of the camera",
        "auto_still": "Hold still", "auto_done": "Photo taken. Show the next note",
        "auto_error": "The camera could not start. Allow camera access, or choose Camera or Upload.",
        "hear_total": "Hear total",
        "keys_title": "Keyboard keys",
        "agent_llm": "AI agent called the tool",
        "agent_rules": "Keyword rules chose (AI agent is off)",
        "take": "Take photo",
        "retake": "Clear this photo",
        "mic": "Start or stop recording",
        "player": "Spoken answer",
        "auto_dark": "It is too dark. Turn on a light",
    },
    "ur": {
        "title": "پاکستانی کرنسی ریڈر", "camera": "کیمرہ", "auto": "خودکار",
        "upload": "اپ لوڈ", "photo": "نوٹ کی تصویر", "add": "کل میں شامل کریں",
        "add_value": "{} روپے شامل کریں", "repeat": "دوبارہ سنائیں", "total": "آپ کی کل رقم",
        "remove": "آخری نوٹ نکالیں", "clear": "کل صفر کریں", "clear_again": "صفر کے لیے پھر دبائیں",
        "empty": "شامل کیے ہوئے نوٹ یہاں نظر آئیں گے۔", "bill": "بل کی رقم",
        "bill_set": "بل لکھیں", "bill_clear": "بل ہٹائیں", "speak": "بول کر بتائیں",
        "speak_help": "مائیک دبائیں، بولیں، پھر روکنے کے لیے دوبارہ دبائیں۔",
        "type": "یا لکھ کر بتائیں", "examples": "یہ شامل کرو، کل کتنے ہیں؟، بل 1200",
        "send": "بھیجیں", "heard": "سنا گیا",
        "no_key": "بول کر حکم دینے کے لیے Groq key چاہیے۔ README دیکھیں۔ لکھنا اس کے بغیر بھی چلتا ہے۔",
        "no_voice": "یہ جملہ بولنے کے لیے انٹرنیٹ چاہیے۔ کنکشن دیکھیں، پھر دوبارہ سنائیں دبائیں۔",
        "bad_photo": "یہ تصویر نہیں پڑھی جا سکی۔ دوسری تصویر آزمائیں۔",
        "help_empty": "ایسی تصویر لیں یا اپ لوڈ کریں جس میں پورا نوٹ نظر آئے۔",
        "help_retake": "دوبارہ تصویر لیں۔ روشنی اچھی ہو، نوٹ سیدھا ہو اور پورا نظر آئے۔",
        "sure": "یقین",
        "auto_start": "کیمرہ شروع ہو رہا ہے", "auto_wait": "نوٹ کو کیمرے کے سامنے ساکن رکھیں",
        "auto_still": "ہلائیں نہیں", "auto_done": "تصویر لے لی گئی۔ اگلا نوٹ دکھائیں",
        "auto_error": "کیمرہ شروع نہیں ہوا۔ کیمرے کی اجازت دیں، یا کیمرہ یا اپ لوڈ چنیں۔",
        "hear_total": "کل سنائیں",
        "keys_title": "کی بورڈ کے بٹن",
        "agent_llm": "AI agent نے یہ tool چلایا",
        "agent_rules": "الفاظ کے اصول سے چنا گیا (AI agent بند ہے)",
        "take": "تصویر لیں",
        "retake": "یہ تصویر ہٹائیں",
        "mic": "ریکارڈنگ شروع یا بند کریں",
        "player": "بولا ہوا جواب",
        "auto_dark": "روشنی کم ہے۔ لائٹ جلائیں",
    },
}


def note(value):
    return f"This is a Rs {value} note.", f"یہ {URDU_VALUES[value]} روپے کا نوٹ ہے۔"


def unsure():
    return ("I am not sure. Please take another photo in good light, with the whole note visible.",
            "مجھے یقین نہیں ہے۔ براہ کرم اچھی روشنی میں پورے نوٹ کی دوبارہ تصویر لیں۔")


def not_a_note():
    return ("I cannot see a note. Please take another photo.",
            "مجھے نوٹ نظر نہیں آیا۔ براہ کرم دوبارہ تصویر لیں۔")


def no_photo():
    return "Please take a photo of a note first.", "براہ کرم پہلے نوٹ کی تصویر لیں۔"


def bill_status(bill, amount):
    """Extra sentence about the bill, empty if there is no bill."""
    if bill is None:
        return "", ""
    if amount < bill:
        return (f" The bill is Rs {bill}. You need Rs {bill - amount} more.",
                f" بل {bill} روپے ہے۔ ابھی {bill - amount} روپے کم ہیں۔")
    if amount > bill:
        return (f" The bill is Rs {bill}. You should get Rs {amount - bill} back.",
                f" بل {bill} روپے ہے۔ آپ کو {amount - bill} روپے واپس ملنے چاہییں۔")
    return (f" The bill is Rs {bill}. You have exactly enough.",
            f" بل {bill} روپے ہے۔ رقم بالکل پوری ہے۔")


def _with_bill(english, urdu, wallet):
    extra = bill_status(wallet.bill, wallet.total)
    return english + extra[0], urdu + extra[1]


def total(wallet):
    return _with_bill(f"Your total is Rs {wallet.total}.",
                      f"آپ کے کل {wallet.total} روپے ہیں۔", wallet)


def added(value, wallet):
    return _with_bill(f"Added Rs {value}. Your total is Rs {wallet.total}.",
                      f"{URDU_VALUES[value]} روپے شامل کر دیے۔ آپ کے کل {wallet.total} روپے ہیں۔", wallet)


def already_added(wallet):
    return (f"This photo is already added. Your total is Rs {wallet.total}.",
            f"یہ تصویر پہلے ہی شامل ہے۔ آپ کے کل {wallet.total} روپے ہیں۔")


def removed(value, wallet):
    return _with_bill(f"Removed Rs {value}. Your total is Rs {wallet.total}.",
                      f"{URDU_VALUES[value]} روپے نکال دیے۔ آپ کے کل {wallet.total} روپے ہیں۔", wallet)


def nothing_to_remove():
    return "There is nothing to remove. Your total is Rs 0.", "نکالنے کے لیے کچھ نہیں ہے۔ آپ کے کل صفر روپے ہیں۔"


def reset():
    return "The total is now zero.", "کل رقم اب صفر ہے۔"


def confirm_clear(amount):
    return (f"Your total is Rs {amount}. To clear it, press or say clear again.",
            f"آپ کے کل {amount} روپے ہیں۔ صفر کرنے کے لیے دوبارہ دبائیں یا بولیں۔")


def bill_cleared():
    return "The bill is removed.", "بل ہٹا دیا گیا۔"


def ask_bill():
    return "Please say the bill amount, for example: bill 1200.", "براہ کرم بل کی رقم بتائیں، جیسے: بل بارہ سو۔"


def counted(counts, value=None):
    """How many notes: all of them, or only one value."""
    if value is not None:
        n = counts.get(value, 0)
        return (f"You have {n} Rs {value} {'note' if n == 1 else 'notes'}.",
                f"آپ کے پاس {URDU_VALUES[value]} روپے کے {n} نوٹ ہیں۔")
    if not counts:
        return "You have not added any notes.", "ابھی کوئی نوٹ شامل نہیں ہے۔"
    n = sum(counts.values())
    english = ", ".join(f"{c} of Rs {v}" for v, c in counts.items())
    urdu = "، ".join(f"{URDU_VALUES[v]} کے {c}" for v, c in counts.items())
    return (f"You have {n} {'note' if n == 1 else 'notes'}: {english}.",
            f"آپ کے پاس {n} نوٹ ہیں: {urdu}۔")


def not_heard():
    return "I could not hear that. Please try again.", "آواز سمجھ نہیں آئی۔ براہ کرم دوبارہ بولیں۔"


def not_understood():
    return ("You can say: add this, remove, how many notes, bill 1200, or what is my total.",
            "آپ کہہ سکتے ہیں: شامل کرو، نکالو، کتنے نوٹ ہیں، بل بارہ سو، یا کل کتنے ہیں۔")


KEYS = [("A", "add"), ("Z", "remove"), ("T", "hear_total"), ("R", "repeat"), ("M", "mic"),
        ("P", "take"), ("H", "keys_title")]


def help_text():
    return ("Hold a note still in front of the camera. I will tell you its value. Hold the Alt key "
            "and press A to add the note, T to hear your total, Z to remove the last note, "
            "R to hear the answer again, M to speak a command, P to take a photo, or H for this help.",
            "نوٹ کو کیمرے کے سامنے ساکن رکھیں۔ میں اس کی قیمت بتاؤں گا۔ Alt کے ساتھ A دبائیں تو نوٹ "
            "شامل ہو گا، T سے کل رقم سنیں، Z سے آخری نوٹ نکالیں، R سے جواب دوبارہ سنیں، M سے بول کر "
            "حکم دیں، P سے تصویر لیں، اور H سے یہ مدد دوبارہ سنیں۔")


GUIDES = ["auto_wait", "auto_still", "auto_dark"]


def guide(name):
    return LABELS["en"][name] + ".", LABELS["ur"][name] + "۔"


def fixed():
    """Sentences that never change, saved as audio so they work without internet."""
    return [note(v) for v in URDU_VALUES] + [
        unsure(), not_a_note(), no_photo(), nothing_to_remove(), reset(), bill_cleared(),
        ask_bill(), counted({}), not_heard(), not_understood(),
        help_text()] + [guide(name) for name in GUIDES]
