"""Turn a (possibly code-mixed, multi-script) answer into a typed field value.
Deterministic first. An optional LLM hook (app/llm.py) can be layered on top."""
import re
from .i18n import FIELDS

_DIGIT_MAPS = [str.maketrans("०१२३४५६७८९", "0123456789"),   # Devanagari
               str.maketrans("೦೧೨೩೪೫೬೭೮೯", "0123456789"),   # Kannada
               str.maketrans("౦౧౨౩౪౫౬౭౮౯", "0123456789")]   # Telugu

def normalize_digits(s: str) -> str:
    for m in _DIGIT_MAPS:
        s = s.translate(m)
    return s

YES = {"yes", "yeah", "yep", "y", "ok", "okay", "correct", "right", "sure", "have", "haan", "ha", "han", "ji",
       "हाँ", "हां", "हा", "जी", "सही", "ठीक", "है", "ಹೌದು", "ಹೌದ", "ಸರಿ", "ಇದೆ", "అవును", "ఔను", "సరే", "సరైనది", "ఉంది", "ఉన్నది", "అవునండి"}
NO = {"no", "nope", "n", "not", "nahi", "nahin", "na", "illa", "kaadu", "ledu",
      "नहीं", "नही", "ना", "गलत", "नहि", "ಇಲ್ಲ", "ಇಲ್ಲಾ", "ತಪ್ಪು", "కాదు", "లేదు", "తప్పు", "కాదండి", "లేదండి"}

MALE = {"male", "man", "m", "boy", "purush", "पुरुष", "मर्द", "आदमी", "पुरुषर", "ಪುರುಷ", "ಗಂಡು", "ಗಂಡಸು", "పురుషుడు", "మగ", "మగవాడు", "పురుష"}
FEMALE = {"female", "woman", "f", "girl", "mahila", "स्त्री", "महिला", "औरत", "लड़की", "ಮಹಿಳೆ", "ಹೆಣ್ಣು", "ಸ್ತ್ರೀ", "స్త్రీ", "ఆడ", "మహిళ", "ఆడది"}

LAKH = ("lakh", "lakhs", "lac", "लाख", "ಲಕ್ಷ", "లక్ష", "లక్షలు")
THOUSAND = ("thousand", "k", "हज़ार", "हजार", "ಸಾವಿರ", "వేల", "వెయ్యి", "వేయి", "వేలు")
CRORE = ("crore", "करोड़", "ಕೋಟಿ", "కోటి")

EN_NUM = {"zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
          "ten": 10, "eleven": 11, "twelve": 12, "fifteen": 15, "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50,
          "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90, "hundred": 100}

def _tokens(text):
    return re.findall(r"[\w\u0900-\u097F\u0C80-\u0CFF\u0C00-\u0C7F\.]+", normalize_digits(text.lower()))

def parse_bool(text):
    toks = _tokens(text)
    y = any(t in YES for t in toks)
    n = any(t in NO for t in toks)
    if y and not n: return True
    if n and not y: return False
    return None

def parse_choice(text, choices):
    toks = set(_tokens(text))
    if "female" in choices:
        if toks & FEMALE: return "female"
        if toks & MALE: return "male"
    return None

def parse_int(text, lo=None, hi=None):
    s = normalize_digits(text.lower()).replace(",", "")
    m = re.search(r"(\d+(?:\.\d+)?)\s*([^\d\s]*)", s)
    val = None
    if m:
        num = float(m.group(1)); unit = m.group(2)
        tail = s[m.end(1):].strip()
        word = unit or tail.split(" ")[0] if tail else ""
        mult = 1
        if any(word.startswith(w) for w in LAKH): mult = 100000
        elif any(word.startswith(w) for w in CRORE): mult = 10000000
        elif any(word.startswith(w) for w in THOUSAND): mult = 1000
        val = int(round(num * mult))
    else:  # English number words, e.g. "sixty five"
        total, found = 0, False
        for tok in _tokens(s):
            if tok in EN_NUM:
                found = True
                total = total * EN_NUM[tok] if tok == "hundred" and total else total + EN_NUM[tok]
        val = total if found else None
    if val is None: return None
    if lo is not None and val < lo: return None
    if hi is not None and val > hi: return None
    return val

_FILLER = re.compile(r"^(my name is|name is|i am|i'm|this is|मेरा नाम|नाम|मेरी पेरु|ನನ್ನ ಹೆಸರು|ನನ್ನ ಹೆಸರೇ|నా పేరు)\s+", re.I)
_TAIL = re.compile(r"\s+(है|हूँ|हूं|ಆಗಿದೆ|ಅಂತ|ಎಂದು|అండి|అని|అంటారు|is|hai|ante)$", re.I)

def parse_text(text):
    s = text.strip().strip(".।")
    s = _FILLER.sub("", s)
    s = _TAIL.sub("", s).strip()
    return s if len(s) >= 2 else None

def parse_field(field_key, text):
    """Return (value, ok). Never guesses: returns (None, False) on low confidence so the dialogue re-asks."""
    spec = FIELDS[field_key]
    typ = spec["type"]
    if typ == "int": v = parse_int(text, spec.get("min"), spec.get("max"))
    elif typ == "bool": v = parse_bool(text)
    elif typ == "choice": v = parse_choice(text, spec["choices"])
    else: v = parse_text(text)
    return v, v is not None
