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

_PUNCT_RE = re.compile(r"[\.,!\?;:\।॥\-_'\"`\(\)\[\]\{\}]")

def normalize_text(s: str) -> str:
    s = normalize_digits((s or "").lower())
    # Preserve decimal points in numbers like 1.5, 2.5
    s = re.sub(r"(?<=\d)\.(?=\d)", "@DECIMAL@", s)
    s = _PUNCT_RE.sub(" ", s)
    s = s.replace("@DECIMAL@", ".")
    return " ".join(s.split())

YES_WORDS = {
    "yes", "yeah", "yep", "y", "ok", "okay", "correct", "right", "good", "sure", "have", "haan", "ha", "han", "ji",
    "confirm", "fine", "proceed",
    "हाँ", "हां", "हा", "जी", "सही", "ठीक", "है",
    "ಹೌದು", "ಹೌದ", "ಸರಿ", "ಇದೆ", "ಸರಿಯಾಗಿದೆ",
    "అవును", "ఔను", "సరే", "సరైనది", "ఉంది", "ఉన్నది", "అవునండి", "సరిగ్గా"
}

YES_PHRASES = [
    "all good", "looks good", "everything is good", "everything is correct", "all correct",
    "it is good", "it is correct", "sounds good",
    "सही है", "सब सही है", "सब ठीक है", "ठीक है",
    "ಸರಿಯಾಗಿದೆ", "ಎಲ್ಲವೂ ಸರಿ", "ಎಲ್ಲ ಸರಿಯಾಗಿದೆ",
    "సరిగ్గా ఉంది", "అంతా బాగుంది", "అంతా సరిగ్గా ఉంది"
]

NO_WORDS = {
    "no", "nope", "n", "not", "nahi", "nahin", "na", "illa", "kaadu", "ledu",
    "नहीं", "नही", "ना", "गलत", "नहि",
    "ಇಲ್ಲ", "ಇಲ್ಲಾ", "ತಪ್ಪು",
    "కాదు", "లేదు", "తప్పు", "కాదండి", "లేదండి"
}

NO_PHRASES = [
    "not correct", "not right", "not good", "something is wrong",
    "सही नहीं है", "गलत है",
    "ಸರಿಯಿಲ್ಲ", "ತಪ್ಪಾಗಿದೆ",
    "సరిగ్గా లేదు", "తప్పుగా ఉంది"
]

YES = YES_WORDS
NO = NO_WORDS

MALE = {"male", "man", "m", "boy", "purush", "पुरुष", "मर्द", "आदमी", "पुरुषर", "ಪುರುಷ", "ಗಂಡು", "ಗಂಡಸು", "పురుషుడు", "మగ", "మగవాడు", "పురుష"}
FEMALE = {"female", "woman", "f", "girl", "mahila", "स्त्री", "महिला", "औरत", "लड़की", "ಮಹಿಳೆ", "ಹೆಣ್ಣು", "ಸ್ತ್ರೀ", "స్త్రీ", "ఆడ", "మహిళ", "ఆడది"}

LAKH = ("lakh", "lakhs", "lac", "lacs", "लाख", "ಲಕ್ಷ", "ಲ್ಯಾಕ್", "లక్ష", "లక్షలు", "లాక్", "ల్యాక్")
THOUSAND = ("thousand", "k", "हज़ार", "हजार", "ಸಾವಿರ", "ವೇಲ", "వెయ్యి", "వేయి", "వేలు")
CRORE = ("crore", "crores", "करोड़", "ಕೋಟಿ", "కోటి", "కోట్లు")
HUNDRED = ("hundred", "hundreds", "सौ", "ನೂರು", "ವಂದ", "నూరు")

# Complete multilingual dictionary for numbers in English, Telugu, Kannada, Hindi
ALL_NUM_WORDS = {
    # English cardinals & tens
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
    "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16,
    "seventeen": 17, "eighteen": 18, "nineteen": 19, "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50,
    "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90,

    # Telugu: cardinals, tens, human counters, and transliterated English
    "ఒకటి": 1, "ఒక": 1, "ఒక్క": 1, "ఒక్కరు": 1, "ఒకరు": 1, "వన్": 1,
    "రెండు": 2, "ఇద్దరు": 2, "టూ": 2,
    "మూడు": 3, "ముగ్గురు": 3, "త్రీ": 3,
    "నాలుగు": 4, "నలుగురు": 4, "ఫోర్": 4,
    "ఐదు": 5, "ఐదుగురు": 5, "ఫైవ్": 5,
    "ఆరు": 6, "ఆరుగురు": 6, "సిక్స్": 6,
    "ఏడు": 7, "ఏడుగురు": 7, "సెవెన్": 7,
    "ఎనిమిది": 8, "ఎయిట్": 8,
    "తొమ్మిది": 9, "నైన్": 9,
    "పది": 10, "టెన్": 10,
    "పదకొండు": 11, "పన్నెండు": 12, "పదమూడు": 13, "పద్నాలుగు": 14, "పదిహేను": 15,
    "పదహారు": 16, "పదిహేడు": 17, "పద్దెనిమిది": 18, "పందొమ్మిది": 19,
    "ఇరవై": 20, "ముప్పై": 30, "నలభై": 40, "యాభై": 50,
    "అరవై": 60, "డెబ్బై": 70, "ఎనభై": 80, "తొంభై": 90,

    # Kannada: cardinals, tens, human counters, and transliterated English
    "ಒಂದು": 1, "ಒಬ್ಬರು": 1, "ಒಬ್ಬ": 1, "ಒನ್": 1,
    "ಎರಡು": 2, "ಇಬ್ಬರು": 2, "ಇಬ್ಬ": 2, "ಟೂ": 2,
    "ಮೂರು": 3, "ಮೂವರು": 3, "ತ್ರೀ": 3,
    "ನಾಲ್ಕು": 4, "ನಾಲ್ವರು": 4, "ಫೋರ್": 4,
    "ಐದು": 5, "ಐವರು": 5, "ಫೈವ್": 5,
    "ಆರು": 6, "ಆರ್ವರು": 6, "ಸಿಕ್ಸ್": 6,
    "ಏಳು": 7, "ಏಳ್ವರು": 7, "ಸೆವೆನ್": 7,
    "ಎಂಟು": 8, "ಏಟ್": 8, "ಎಯಿಟ್": 8,
    "ಒಂಬತ್ತು": 9, "ನೈನ್": 9,
    "ಹತ್ತು": 10, "ಟೆನ್": 10,
    "ಹನ್ನೊಂದು": 11, "ಹನ್ನೆರಡು": 12, "ಹದಿಮೂರು": 13, "ಹದಿನಾಲ್ಕು": 14, "ಹದಿನೈದು": 15,
    "ಹದಿನಾರು": 16, "ಹದಿನೇಳು": 17, "ಹದಿನೆಂಟು": 18, "ಹತ್ತೊಂಬತ್ತು": 19,
    "ಇಪ್ಪತ್ತು": 20, "ಮೂವತ್ತು": 30, "ನಲವತ್ತು": 40, "ಐವತ್ತು": 50,
    "ಅರವತ್ತು": 60, "ಎಪ್ಪತ್ತು": 70, "ಎಂಬತ್ತು": 80, "ತೊಂಬತ್ತು": 90,

    # Hindi: cardinals, tens, and transliterated English
    "एक": 1, "वन": 1,
    "दो": 2, "टू": 2,
    "तीन": 3, "थ्री": 3,
    "चार": 4, "फोर": 4,
    "पांच": 5, "पाँच": 5, "फाइव": 5, "फ़ाइव": 5,
    "छह": 6, "छे": 6, "छः": 6, "सिक्स": 6,
    "सात": 7, "सेवन": 7,
    "आठ": 8, "एट": 8,
    "नौ": 9, "नाइन": 9,
    "दस": 10, "टेन": 10,
    "ग्यारह": 11, "बारह": 12, "तेरह": 13, "चौदह": 14, "पंद्रह": 15,
    "सोलह": 16, "सत्रह": 17, "अठारह": 18, "उन्नीस": 19,
    "बीस": 20, "तीस": 30, "चालीस": 40, "पचास": 50,
    "साठ": 60, "सत्तर": 70, "अस्सी": 80, "नब्बे": 90,
}

MULTIPLIERS = {
    # Hundreds
    "hundred": 100, "hundreds": 100, "सौ": 100, "ನೂರು": 100, "ವಂದ": 100, "నూరు": 100,
    # Thousands
    "thousand": 1000, "thousands": 1000, "k": 1000, "हज़ार": 1000, "हजार": 1000, "ಸಾವಿರ": 1000,
    "వేయి": 1000, "వేలు": 1000, "వెయ్యి": 1000, "వేల": 1000,
    # Lakhs
    "lakh": 100000, "lakhs": 100000, "lac": 100000, "lacs": 100000,
    "लाख": 100000, "ಲಕ್ಷ": 100000, "ಲ್ಯಾಕ್": 100000,
    "లక్ష": 100000, "లక్షలు": 100000, "లాక్": 100000, "ల్యాక్": 100000,
    # Crores
    "crore": 10000000, "crores": 10000000,
    "करोड़": 10000000, "ಕೋಟಿ": 10000000, "కోటి": 10000000, "కోట్లు": 10000000
}

# Common speech-to-text / ASR phonetic slips to normalize
ASR_REPLACEMENTS = [
    (re.compile(r"\bretired\s+version\b", re.I), "retired person"),
    (re.compile(r"\bformer\b", re.I), "farmer"),
    (re.compile(r"\bdaily\s+wages\b", re.I), "daily-wage worker"),
    (re.compile(r"\bdaily\s+wage\b", re.I), "daily-wage worker"),
    (re.compile(r"\bday\s+laborer\b", re.I), "daily-wage worker"),
    (re.compile(r"\bday\s+labourer\b", re.I), "daily-wage worker"),
]

def apply_asr_fixes(text: str) -> str:
    s = text
    for pattern, replacement in ASR_REPLACEMENTS:
        s = pattern.sub(replacement, s)
    return s

def _tokens(text):
    clean = normalize_text(text)
    return re.findall(r"[\w\u0900-\u097F\u0C80-\u0CFF\u0C00-\u0C7F]+", clean)

def parse_bool(text):
    cleaned = normalize_text(text)
    phrase_y = any(p in cleaned for p in YES_PHRASES)
    phrase_n = any(p in cleaned for p in NO_PHRASES)
    if phrase_y and not phrase_n:
        return True
    if phrase_n and not phrase_y:
        return False

    toks = _tokens(text)
    y = any(t in YES_WORDS for t in toks)
    n = any(t in NO_WORDS for t in toks)
    if y and not n: return True
    if n and not y: return False
    return None

def parse_choice(text, choices):
    toks = set(_tokens(text))
    if "female" in choices:
        if toks & FEMALE: return "female"
        if toks & MALE: return "male"
    return None

def _eval_num_tokens(tokens):
    """Evaluate a sequence of number words and multipliers into an integer."""
    total = 0
    current = 0
    found = False
    for tok in tokens:
        if tok in ALL_NUM_WORDS:
            found = True
            current += ALL_NUM_WORDS[tok]
        elif tok in MULTIPLIERS:
            found = True
            mult = MULTIPLIERS[tok]
            if current == 0:
                current = 1
            if mult >= 1000:
                total += current * mult
                current = 0
            else:  # hundred
                current = current * mult
    total += current
    return total if found else None

def parse_int(text, lo=None, hi=None):
    clean = normalize_text(text).replace(",", "")
    if not clean:
        return None
    val = None
    # Check for digit expressions first: "4", "65", "1.5 lakh", "80 ಸಾವಿರ"
    m = re.search(r"(\d+(?:\.\d+)?)\s*([^\d\s]*)", clean)
    if m:
        num = float(m.group(1))
        unit = m.group(2)
        tail = clean[m.end(1):].strip()
        tail_toks = _tokens(tail)
        mult = 1
        for t in ([unit] if unit else []) + tail_toks:
            if t in MULTIPLIERS:
                mult = MULTIPLIERS[t]
                break
        val = int(round(num * mult))
    else:
        # Word-based numbers across English, Telugu, Kannada, Hindi
        toks = _tokens(clean)
        val = _eval_num_tokens(toks)

    if val is None: return None
    if lo is not None and val < lo: return None
    if hi is not None and val > hi: return None
    return val

_FILLER = re.compile(r"^(my name is|name is|i am|i'm|this is|मेरा नाम|नाम|मेरी पेरु|ನನ್ನ ಹೆಸರು|ನನ್ನ ಹೆಸರೇ|ನಾ పేరు|i do|i work as|i am a|i am an|काम|ಕೆಲಸ|పని)\s+", re.I)
_TAIL = re.compile(r"\s+(है|हूँ|हूं|ಆಗಿದೆ|ಅಂತ|ಎಂದು|ಅಂಡಿ|అని|అంటారు|is|hai|ante|work|job)$", re.I)

# Recognised occupations / work keywords in English, Hindi, Kannada, Telugu
OCCUPATION_MAP = [
    # English terms & canonical forms
    ("farmer", ["farmer", "farming", "agriculture", "cultivator", "peasant", "krishi", "kisan", "raitha", "raithu"]),
    ("retired person", ["retired person", "retired", "pensioner", "ex-serviceman", "former employee"]),
    ("daily-wage worker", ["daily-wage worker", "daily wage worker", "daily wage", "daily-wage", "worker", "laborer", "labourer", "coolie", "mazdoor", "cooly", "daily labour"]),
    ("student", ["student", "studying", "learner", "scholar", "candidate"]),
    ("homemaker", ["homemaker", "housewife", "home maker", "house wife", "domestic"]),
    ("teacher", ["teacher", "lecturer", "professor", "tutor", "instructor", "master", "guru"]),
    ("driver", ["driver", "chauffeur", "auto driver", "cab driver", "taxi driver"]),
    ("shopkeeper", ["shopkeeper", "shop owner", "merchant", "vendor", "retailer", "trader"]),
    ("business", ["business", "businessman", "businesswoman", "entrepreneur", "self employed", "self-employed", "trade", "commerce"]),
    ("artisan", ["artisan", "carpenter", "weaver", "blacksmith", "potter", "tailor", "mason", "painter", "electrician", "plumber", "mechanic"]),
    ("private employee", ["private employee", "private job", "private service", "company employee", "office worker", "clerk", "it employee", "software engineer", "staff"]),
    ("government employee", ["government employee", "govt employee", "government job", "govt job", "civil servant", "sarkari"]),
    ("unemployed", ["unemployed", "jobless", "looking for work", "no work", "none"]),
    # Hindi
    ("किसान", ["किसान", "खेती", "कृषि", "काश्तकार"]),
    ("सेवानिवृत्त", ["सेवानिवृत्त", "रिटायर्ड", "पेंशनर"]),
    ("मजदूर", ["मजदूर", "मज़दूर", "दिहाड़ी", "श्रमिक", "कुली"]),
    ("विद्यार्थी", ["विद्यार्थी", "छात्र", "छात्रा", "पढ़ाई"]),
    ("गृहणी", ["गृहणी", "गृहिणी", "हाउसवाइफ"]),
    ("शिक्षक", ["शिक्षक", "शिक्षिका", "अध्यापक"]),
    ("चालक", ["चालक", "ड्राइवर"]),
    ("दुकानदार", ["दुकानदार", "व्यापारी"]),
    ("व्यवसाय", ["व्यवसाय", "व्यापार", "कारोबार"]),
    ("कारीगर", ["कारीगर", "बढ़ई", "दर्जी"]),
    ("नौकरी", ["नौकरी", "प्राइवेट नौकरी", "सरकारी नौकरी", "कर्मचारी"]),
    ("बेरोजगार", ["बेरोजगार", "बेरोज़गार"]),
    # Kannada
    ("ರೈತ", ["ರೈತ", "ಕೃಷಿ", "ವ್ಯವಸಾಯ", "ಕೃಷಿಕ"]),
    ("ನಿವೃತ್ತ", ["ನಿವೃತ್ತ", "ರಿಟೈರ್ಡ್", "ಪೆನ್ಷನರ್"]),
    ("ದಿನಗೂಲಿ ಕಾರ್ಮಿಕ", ["ದಿನಗೂಲಿ", "ಕೂಲಿ", "ಕಾರ್ಮಿಕ", "ಕೂಲಿಕಾರ"]),
    ("ವಿದ್ಯಾರ್ಥಿ", ["ವಿದ್ಯಾರ್ಥಿ", "ವಿದ್ಯಾರ್ಥಿನಿ", "ಓದುತ್ತಿದ್ದೇನೆ"]),
    ("ಗೃಹಿಣಿ", ["ಗೃಹಿಣಿ", "ಮನೆಕೆಲಸ"]),
    ("ಶಿಕ್ಷಕ", ["ಶಿಕ್ಷಕ", "ಶಿಕ್ಷಕಿ", "ಮೇಷ್ಟ್ರು"]),
    ("ಚಾಲಕ", ["ಚಾಲಕ", "ಡ್ರೈವರ್"]),
    ("ಅಂಗಡಿಯವ", ["ಅಂಗಡಿಯವ", "ವ್ಯಾಪಾರಿ", "ವರ್ತಕ"]),
    ("ವ್ಯಾಪಾರ", ["ವ್ಯಾಪಾರ", "ಉದ್ಯಮ"]),
    ("ಉದ್ಯೋಗಿ", ["ಉದ್ಯೋಗಿ", "ಖಾಸಗಿ ಕೆಲಸ", "ಸರ್ಕಾರಿ ಕೆಲಸ"]),
    ("ನಿರುದ್ಯೋಗಿ", ["ನಿರುದ್ಯೋಗಿ"]),
    # Telugu
    ("రైతు", ["రైతు", "వ్యవసాయం", "కృషి"]),
    ("రిటైర్డ్", ["రిటైర్డ్", "పెన్షనర్", "విశ్రాంత"]),
    ("రోజువారీ కూలీ", ["కూలీ", "రోజువారీ కూలీ", "కూలి", "శ్రామికుడు", "కార్మికుడు"]),
    ("విద్యార్థి", ["విద్యార్థి", "విద్యార్థిని", "చదువు"]),
    ("గృహిణి", ["గృహిణి", "ఇంటి పని"]),
    ("ఉపాధ్యాయుడు", ["ఉపాధ్యాయుడు", "ఉపాధ్యాయురాలు", "టీచర్"]),
    ("డ్రైవర్", ["డ్రైవర్"]),
    ("దుకాణదారుడు", ["దుకాణదారుడు", "వ్యాపారి"]),
    ("వ్యాపారం", ["వ్యాపారం"]),
    ("ఉద్యోగి", ["ఉద్యోగి", "ప్రైవేట్ ఉద్యోగం", "ప్రభుత్వ ఉద్యోగం"]),
    ("నిరుద్యోగి", ["నిరుద్యోగి"]),
]

def parse_occupation(text: str):
    """Normalize and validate occupation against recognized professions."""
    cleaned = normalize_text(apply_asr_fixes(text))
    # Remove common filler prefixes/suffixes
    cleaned = _FILLER.sub("", cleaned)
    cleaned = _TAIL.sub("", cleaned).strip()

    # Direct check against known phrases
    for canonical, keywords in OCCUPATION_MAP:
        for kw in keywords:
            if kw in cleaned:
                return canonical
    return None

# Valid certificate purposes across languages
PURPOSE_MAP = [
    # English
    ("job", ["job", "employment", "service", "recruitment", "interview", "joining"]),
    ("scholarship", ["scholarship", "fellowship", "stipend", "freeship"]),
    ("education", ["education", "college", "school", "admission", "study", "studies", "university", "hostel"]),
    ("scheme", ["scheme", "government scheme", "subsidy", "welfare", "yojana", "financial aid", "aid"]),
    ("pension", ["pension", "old age pension", "widow pension"]),
    ("ration", ["ration card", "ration", "food card", "bpl"]),
    ("bank", ["bank", "loan", "bank loan", "credit", "account"]),
    ("government work", ["government work", "govt work", "office", "court", "official", "certificate"]),
    # Hindi
    ("नौकरी", ["नौकरी", "रोजगार", "भर्ती"]),
    ("छात्रवृत्ति", ["छात्रवृत्ति", "स्कॉलरशिप"]),
    ("शिक्षा", ["शिक्षा", "कॉलेज", "स्कूल", "दाखिला", "प्रवेश", "पढ़ाई"]),
    ("योजना", ["योजना", "सरकारी योजना", "सब्सिडी", "लाभ"]),
    ("ऋण", ["ऋण", "लोन", "बैंक"]),
    ("राशन", ["राशन"]),
    # Kannada
    ("ಕೆಲಸ", ["ಕೆಲಸ", "ಉದ್ಯೋಗ", "ನೇಮಕಾತಿ"]),
    ("ವಿದ್ಯಾರ್ಥಿವೇತನ", ["ವಿದ್ಯಾರ್ಥಿವೇತನ", "ಸ್ಕಾಲರ್‌ಶಿಪ್"]),
    ("ಶಿಕ್ಷಣ", ["ಶಿಕ್ಷಣ", "ಕಾಲೇಜು", "ಶಾಲೆ", "ಪ್ರವೇಶ"]),
    ("ಯೋಜನೆ", ["ಯೋಜನೆ", "ಸಹಾಯಧನ", "ಸರ್ಕಾರಿ ಸೌಲಭ್ಯ"]),
    ("ಸಾಲ", ["ಸಾಲ", "ಬ್ಯಾಂಕ್ ಸಾಲ"]),
    # Telugu
    ("ఉద్యోగం", ["ఉద్యోగం", "ఉద్యోగ", "కొలువు"]),
    ("స్కాలర్‌షిప్", ["స్కాలర్‌షిప్", "స్కాలర్షిప్"]),
    ("విద్య", ["విద్య", "చదువు", "కాలేజీ", "స్కూల్", "అడ్మిషన్"]),
    ("పథకం", ["పథకం", "సంక్షేమ పథకం", "సబ్సిడీ"]),
    ("రుణం", ["రుణం", "లోన్", "బ్యాంక్ రుణం"]),
]

def parse_purpose(text: str):
    """Normalize and validate certificate purpose."""
    cleaned = normalize_text(text)
    # Strip common sentence tails
    cleaned = _TAIL.sub("", cleaned).strip()

    for canonical, keywords in PURPOSE_MAP:
        for kw in keywords:
            if kw in cleaned or kw == cleaned:
                return canonical
    return None

def parse_text(text):
    s = text.strip().strip(".।")
    s = _FILLER.sub("", s)
    s = _TAIL.sub("", s).strip()
    return s if len(s) >= 2 else None

def parse_land_acres(text: str):
    """Extract agricultural land in acres (supports int, float, and regional words)."""
    cleaned = normalize_digits(normalize_text(text))
    m = re.search(r"(\d+(?:\.\d+)?)\s*(?:acres?|acre|ಎಕರೆ|ಎಕರೆಗಳು|ఎకరాలు|ఎకరం|एकड़)?", cleaned)
    if m:
        try:
            val = float(m.group(1))
            if 0 < val <= 10000:
                return int(val) if val.is_integer() else val
        except ValueError:
            pass
    num = parse_int(text, 1, 10000)
    if num is not None:
        return num
    return None

def parse_crop_season(text: str):
    """Normalize and accept crop and season string."""
    return parse_text(text)

def parse_support_type(text: str):
    """Map to 'monthly pension' vs 'old age home care'."""
    low = normalize_text(text)
    if any(k in low for k in ["home", "care", "shelter", "ashram", "ವೃದ್ಧಾಶ್ರಮ", "ಆಶ್ರಮ", "ಆರೈಕೆ", "వృద్ధాశ్రమం", "ఆశ్రమం", "సంరక్షణ", "वृद्धाश्रम", "आश्रम", "देखभाल"]):
        return "old age home care"
    if any(k in low for k in ["pension", "monthly", "money", "ವೇತನ", "ಪಿಂಚಣಿ", "ಮಾಸಿಕ", "ಹಣ", "పెన్షన్", "పింఛన్", "నెలవారీ", "డబ్బు", "पेंशन", "पेन्शन", "मासिक", "रुपये"]):
        return "monthly pension"
    return None

def parse_gas_service_type(text: str):
    """Map to 'new connection' vs 'refill booking'."""
    low = normalize_text(text)
    if any(k in low for k in ["refill", "booking", "cylinder", "cylinder booking", "gas refill", "ರಿಫಿಲ್", "ಬುಕಿಂಗ್", "ಸಿಲಿಂಡರ್", "రీఫిల్", "బుకింగ్", "సిలిండర్", "रिफिल", "बुकिंग", "सिलेंडर"]):
        return "refill booking"
    if any(k in low for k in ["new", "connection", "apply", "ujjwala", "ಹೊಸ", "ಸಂಪರ್ಕ", "ಉಜ್ವಲ", "కొత్త", "కనెక్షన్", "ఉజ్వల", "नया", "कनेक्शन", "उज्ज्वला"]):
        return "new connection"
    return None

def parse_aadhaar_service_type(text: str):
    """Map to 'new card' vs 'update details'."""
    low = normalize_text(text)
    if any(k in low for k in ["update", "change", "correction", "modify", "details", "address", "ನವೀಕರಣ", "ಬದಲಾವಣೆ", "ತಿದ್ದುಪಡಿ", "అప్‌డేట్", "మార్పు", "సవరణ", "अपडेट", "सुधार", "बदलाव"]):
        return "update details"
    if any(k in low for k in ["new", "fresh", "apply", "card", "enroll", "enrollment", "ಹೊಸ", "ನೋಂದಣಿ", "కొత్త", "నమోదు", "नया", "नामांकन"]):
        return "new card"
    return None

def parse_education_level(text: str):
    """Map to 'school', 'puc / 12th', or 'degree / higher education'."""
    low = normalize_text(text)
    if any(k in low for k in ["degree", "college", "graduation", "btech", "bsc", "bcom", "ba", "engineering", "diploma", "masters", "university", "pg", "ಪದವಿ", "ಕಾಲೇಜು", "ಡಿಪ್ಲೊಮಾ", "డిగ్రీ", "కాలేజీ", "డిప్లొమా", "डिग्री", "कॉलेज", "स्नातक"]):
        return "degree / higher education"
    if any(k in low for k in ["puc", "11th", "12th", "intermediate", "inter", "plus two", "12", "11", "ಪಿಯುಸಿ", "ಇಂಟರ್", "ఇంటర్మీడియట్", "పీయూసీ", "12वीं", "बारहवीं", "इंटर"]):
        return "puc / 12th"
    if any(k in low for k in ["school", "10th", "sslc", "high school", "8th", "9th", "10", "ಶಾಲೆ", "ಎಸ್ಎಸ್ಎಲ್ಸಿ", "పాఠశాల", "స్కూల్", "स्कूल", "दसवीं"]):
        return "school"
    return None

def parse_field(field_key, text):
    """Return (value, ok). Never guesses: returns (None, False) on low confidence so the dialogue re-asks."""
    spec = FIELDS[field_key]
    typ = spec["type"]
    if field_key == "occupation":
        v = parse_occupation(text)
    elif field_key == "purpose":
        v = parse_purpose(text)
    elif field_key == "land_acres":
        v = parse_land_acres(text)
    elif field_key == "crop_season":
        v = parse_crop_season(text)
    elif field_key == "support_type":
        v = parse_support_type(text)
    elif field_key == "gas_service_type":
        v = parse_gas_service_type(text)
    elif field_key == "aadhaar_service_type":
        v = parse_aadhaar_service_type(text)
    elif field_key == "education_level":
        v = parse_education_level(text)
    elif typ in ("int", "float"):
        if typ == "float" and field_key == "land_acres":
            v = parse_land_acres(text)
        else:
            v = parse_int(text, spec.get("min"), spec.get("max"))
    elif typ == "bool":
        v = parse_bool(text)
    elif typ == "choice":
        v = parse_choice(text, spec["choices"])
    else:
        v = parse_text(text)
    return v, v is not None
