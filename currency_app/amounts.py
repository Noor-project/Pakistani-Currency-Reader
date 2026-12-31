"""Reads an amount from the user's own words, so the language model never handles money.

Understands digits (1200, 1,200, ۱۲۰۰), Urdu words, common Roman Urdu and English.
Returns None when unsure, and the app then asks again.
"""
import re

URDU = """ایک دو تین چار پانچ چھ سات آٹھ نو دس گیارہ بارہ تیرہ چودہ پندرہ سولہ سترہ اٹھارہ انیس
بیس اکیس بائیس تئیس چوبیس پچیس چھبیس ستائیس اٹھائیس انتیس تیس اکتیس بتیس تینتیس چونتیس پینتیس چھتیس
سینتیس اڑتیس انتالیس چالیس اکتالیس بیالیس تینتالیس چوالیس پینتالیس چھیالیس سینتالیس اڑتالیس انچاس
پچاس اکاون باون ترپن چون پچپن چھپن ستاون اٹھاون انسٹھ ساٹھ اکسٹھ باسٹھ تریسٹھ چونسٹھ پینسٹھ چھیاسٹھ
سڑسٹھ اڑسٹھ انہتر ستر اکہتر بہتر تہتر چوہتر پچہتر چھہتر ستتر اٹھہتر اناسی اسی اکیاسی بیاسی تراسی
چوراسی پچاسی چھیاسی ستاسی اٹھاسی نواسی نوے اکیانوے بانوے ترانوے چورانوے پچانوے چھیانوے ستانوے
اٹھانوے ننانوے""".split()
ENGLISH = """one two three four five six seven eight nine ten eleven twelve thirteen fourteen
fifteen sixteen seventeen eighteen nineteen""".split()
ROMAN = {"ek": 1, "do": 2, "teen": 3, "char": 4, "chaar": 4, "paanch": 5, "panch": 5, "chay": 6,
         "che": 6, "saat": 7, "aath": 8, "nau": 9, "das": 10, "gyara": 11, "bara": 12, "barah": 12,
         "tera": 13, "chauda": 14, "pandra": 15, "pandrah": 15, "sola": 16, "satra": 17,
         "athara": 18, "unnees": 19, "bees": 20, "pachees": 25, "tees": 30, "chalees": 40,
         "pachas": 50, "pachaas": 50, "saath": 60, "sattar": 70, "assi": 80, "navay": 90}
NUMBERS = {word: i for i, word in enumerate(URDU, 1)}
NUMBERS |= {word: i for i, word in enumerate(ENGLISH, 1)}
NUMBERS |= {w: 10 * i for i, w in enumerate(
    "twenty thirty forty fifty sixty seventy eighty ninety".split(), 2)}
NUMBERS |= ROMAN | {"چھے": 6}
TIMES = {"سو": 100, "sau": 100, "hundred": 100, "ہزار": 1000, "hazar": 1000, "hazaar": 1000,
         "thousand": 1000, "لاکھ": 100000, "lakh": 100000}
HALVES = {"ڈیڑھ": 1.5, "derh": 1.5, "dedh": 1.5, "ڈھائی": 2.5, "dhai": 2.5}
PARTS = {"ساڑھے": 0.5, "sarhe": 0.5, "saarhe": 0.5, "سوا": 0.25, "sawa": 0.25,
         "پونے": -0.25, "paune": -0.25}
# These also have everyday meanings ("give", "do I", "a"), so they count only before سو, ہزار ...
NEED_TIMES = {"دو", "do", "ایک", "ek", "one", "اسی", "چون", "نو", "bara", "che", "tera", "saath"}
MAX_AMOUNT = 1_000_000


def _read(run):
    """Value of a list of neighbouring number words, or None if unclear."""
    total, current, part, last_times, previous = 0, 0, 0, None, None
    for word in run:
        if word in TIMES:
            times = TIMES[word]
            if previous == "times" and times <= last_times:
                return None
            base = (current or 1) + part
            if times > 100:
                total, current = total + base * times, 0
            else:
                current = base * times
            part, last_times, previous = 0, times, "times"
        elif word in PARTS:
            part, previous = PARTS[word], "part"
        else:
            n = HALVES.get(word) or NUMBERS.get(word) or int(word)
            tens_then_unit = (previous == "number" and word in ENGLISH[:9]
                              and current % 10 == 0 and current % 100 >= 20)
            if previous == "number" and not tens_then_unit:
                return None
            if last_times and previous == "times" and n >= last_times:
                return None
            current, previous = current + n, "number"
    if part:
        return None
    value = total + current
    return int(value) if value == int(value) and 0 < value <= MAX_AMOUNT else None


def parse_amount(text):
    text = text.lower().translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789"))
    text = re.sub(r"(?<=\d)[,،](?=\d)", "", text)
    if re.search(r"\d\.\d", text):
        return None
    words = re.findall(r"\d+|[^\W\d_]+", text)
    known = lambda w: w.isdigit() or w in NUMBERS or w in TIMES or w in HALVES or w in PARTS
    runs, run = [], []
    for i, word in enumerate(words + [""]):
        following = words[i + 1] if i + 1 < len(words) else ""
        skip = word in NEED_TIMES and following not in TIMES and not run
        if word and known(word) and not skip:
            run.append(word)
        elif run and word in ("and", "اور", "aur") and following and known(following):
            continue
        elif run:
            runs.append(run)
            run = []
    # "1200 kar do": a trailing "do" or "دو" means "please", not 2.
    runs = [r[:-1] if len(r) > 1 and r[-1] in ("do", "دو") else r for r in runs]
    return _read(runs[0]) if len(runs) == 1 else None
