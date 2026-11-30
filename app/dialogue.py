"""Dialogue manager: route -> collect (one field at a time) -> confirm/correct -> result.
Pure Python so it can be tested without audio, an LLM, or a server."""
import uuid
from dataclasses import dataclass, field
from .i18n import FIELDS, t, UI
from .eligibility import load_forms, evaluate
from .extraction import parse_field, parse_bool, normalize_digits, normalize_text, parse_gas_service_type, parse_aadhaar_service_type, parse_education_level

MAX_RETRIES = 2   # after this many failed attempts, offer the human-help path

GREETING_WORDS = {
    "hi", "hello", "hey", "namaste", "namaskar", "namaskara", "pranam", "greetings",
    "नमस्ते", "नमस्कार", "प्रणाम", "हेलो", "हाय",
    "ನಮಸ್ಕಾರ", "ನಮಸ್ಕಾರಗಳು", "ಹಲೋ", "ಹಾಯ್",
    "నమస్కారం", "నమస్తే", "హలో", "హాయ్"
}

GREETING_PHRASES = [
    "good morning", "good afternoon", "good evening", "शुभ प्रभात", "ಶುಭೋದಯ", "శుభోదయం"
]

OFFICE_WORDS = {
    "office", "address", "csc", "nadakacheri", "taluk", "tahsildar", "bapuji", "location",
    "कार्यालय", "दफ्तर", "पता",
    "ಕಚೇರಿ", "ವಿಳಾಸ", "ನಾಡಕಚೇರಿ",
    "కార్యాలయం", "చిరునామా", "నాడకచేరి"
}

OFFICE_PHRASES = [
    "where to go", "where do i go", "where should i go", "where to submit", "where can i submit",
    "where is the office", "grama one", "gram one",
    "कहाँ जाना", "कहाँ जाएं", "कहाँ जमा", "कहा जाना", "कहा जाए",
    "ಎಲ್ಲಿಗೆ ಹೋಗಬೇಕು", "ಗ್ರಾಮ ಒನ್", "ಎಲ್ಲಿಗೆ ಹೋಗಲಿ", "ಎಲ್ಲಿ ಸಲ್ಲಿಸಬೇಕು",
    "ఎక్కడికి వెళ్ళాలి", "గ్రామ వన్", "ఎక్కడ సమర్పించాలి"
]

SCHEME_WORDS = {
    "housing", "house", "pmay", "ashraya", "health card", "ayushman", "arogya",
    "आवास", "घर", "स्वास्थ्य", "आयुष्मान",
    "ವಸತಿ", "ಮನೆ", "ಆರೋಗ್ಯ", "ಆಯುಷ್ಮಾನ್",
    "గృహ", "ఇల్లు", "ఆరోగ్య", "ఆయుష్మాన్"
}

SCHEME_PHRASES = [
    "housing scheme", "pmay scheme", "health insurance", "arogya karnataka", "ವಸತಿ ಯೋಜನೆ", "ఇళ్ల పథకం"
]

def detect_opening_intent(text: str) -> str | None:
    norm = normalize_text(text)
    if not norm:
        return None
    words = set(norm.split())
    # Scheme intent (scholarship/SSP/etc.)
    if any(k in words for k in SCHEME_WORDS) or any(p in norm for p in SCHEME_PHRASES):
        return "other_scheme"
    # Office / address / location intent
    if any(k in words for k in OFFICE_WORDS) or any(p in norm for p in OFFICE_PHRASES):
        return "office_info"
    # Greeting intent
    if any(k in words for k in GREETING_WORDS) or any(p in norm for p in GREETING_PHRASES):
        return "greeting_response"
    return None

@dataclass
class Session:
    lang: str = "en"
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])
    state: str = "route"          # route | collect | confirm | correct | done
    form_id: str | None = None
    answers: dict = field(default_factory=dict)
    pending: str | None = None
    retries: int = 0
    result: dict | None = None
    needs_human: bool = False
    last_intent: str | None = None

class DialogueManager:
    def __init__(self, extractor=None):
        self.forms = load_forms()
        self.extractor = extractor      # optional LLM hook: (text, lang, field_keys) -> {key: raw_value}

    def _prefill(self, s, text):
        """Use fast heuristics or LLM (if configured) to fill fields from the opening sentence. Failures are silent."""
        keys = self.forms[s.form_id]["fields"]
        if s.form_id == "gas_booking" and "gas_service_type" in keys and "gas_service_type" not in s.answers:
            st = parse_gas_service_type(text)
            if st: s.answers["gas_service_type"] = st
        if s.form_id == "aadhaar_card" and "aadhaar_service_type" in keys and "aadhaar_service_type" not in s.answers:
            st = parse_aadhaar_service_type(text)
            if st: s.answers["aadhaar_service_type"] = st
        if s.form_id == "scholarship" and "education_level" in keys and "education_level" not in s.answers:
            el = parse_education_level(text)
            if el: s.answers["education_level"] = el

        if not self.extractor: return
        try:
            for k, raw in (self.extractor(text, s.lang, keys) or {}).items():
                if k in keys and k not in s.answers:
                    val, ok = parse_field(k, str(raw))
                    if ok: s.answers[k] = val
        except Exception:
            pass

    # ---- helpers
    def route(self, text):
        low = normalize_digits(text.lower())
        scores = {fid: sum(1 for k in f["keywords"] if k.lower() in low) for fid, f in self.forms.items()}
        best = max(scores, key=scores.get)
        return best if scores[best] > 0 else None

    def _next_missing(self, s):
        for k in self.forms[s.form_id]["fields"]:
            if k not in s.answers: return k
        return None

    def _ask(self, s, prefix=""):
        s.pending = self._next_missing(s)
        if s.pending is None:
            return self._to_confirm(s)
        return prefix + FIELDS[s.pending]["question"][s.lang]

    def format_value(self, key, v, lang):
        if isinstance(v, bool): return t("yes" if v else "no", lang)
        return str(v)

    def summary_lines(self, s):
        return [f"{FIELDS[k]['label'][s.lang]}: {self.format_value(k, s.answers[k], s.lang)}"
                for k in self.forms[s.form_id]["fields"]]

    def _to_confirm(self, s):
        s.state = "confirm"; s.pending = None
        return t("confirm_intro", s.lang) + "\n" + "\n".join(self.summary_lines(s)) + "\n" + t("confirm_q", s.lang)

    def _finish(self, s):
        form = self.forms[s.form_id]
        s.result = evaluate(form, s.answers, s.lang)
        s.state = "done"
        r = s.result
        parts = [t("eligible" if r["eligible"] else "not_eligible", s.lang)]
        if r["failed"]:
            parts.append(t("reasons", s.lang) + "\n- " + "\n- ".join(r["failed"]))
            alts = form.get("alternatives", {}).get(s.lang) or form.get("alternatives", {}).get("en")
            if alts: parts.append(t("alternatives", s.lang) + "\n- " + "\n- ".join(alts))
        cl = form.get("checklist", {}).get(s.lang) or form.get("checklist", {}).get("en", [])
        if cl: parts.append(t("checklist", s.lang) + "\n- " + "\n- ".join(cl))
        wtg = form.get("where_to_go", {}).get(s.lang) or form.get("where_to_go", {}).get("en")
        if wtg:
            if isinstance(wtg, list):
                parts.append(t("where_to_go", s.lang) + "\n- " + "\n- ".join(wtg))
            else:
                parts.append(t("where_to_go", s.lang) + "\n" + str(wtg))
        parts.append(t("disclaimer", s.lang))
        return "\n\n".join(parts)

    def _field_from_text(self, s, text):
        """Which field does the user want to change? Match label words (any language) or position numbers."""
        low = normalize_digits(text.lower())
        keys = self.forms[s.form_id]["fields"]
        for i, k in enumerate(keys, 1):
            label = FIELDS[k]["label"][s.lang].lower()
            words = [w for w in label.replace("(", " ").replace(")", " ").split() if len(w) > 2]
            if any(w in low for w in words) or low.strip() == str(i):
                return k
        return None

    def _reask_prompt(self, field_key, lang):
        specific_key = f"reask_{field_key}"
        if specific_key in UI:
            return t(specific_key, lang)
        return t("reask", lang) + FIELDS[field_key]["question"][lang]

    # ---- main entry
    def start(self, lang="en"):
        s = Session(lang=lang)
        return s, t("welcome", lang)

    def handle(self, s: Session, text: str) -> str:
        text = (text or "").strip()
        if s.state in ("route", "select_form"):
            # If user previously asked about a scheme like scholarship/SSP and was offered Income Certificate
            if s.last_intent == "other_scheme":
                yn = parse_bool(text)
                if yn is True:
                    fid = "income_certificate"
                    s.form_id, s.state, s.retries, s.last_intent = fid, "collect", 0, None
                    self._prefill(s, text)
                    return t("got_it_form", s.lang, form=self.forms[fid]["title"][s.lang]) + "\n" + self._ask(s)
                elif yn is False:
                    s.last_intent = None
                    return t("welcome", s.lang)

            fid = self.route(text)
            if not fid:
                intent = detect_opening_intent(text)
                if intent:
                    s.last_intent = intent
                    return t(intent, s.lang)
                s.retries += 1
                return t("route_fail", s.lang) + (" " + t("help_human", s.lang) if s.retries >= MAX_RETRIES and self._flag(s) else "")
            s.form_id, s.state, s.retries, s.last_intent = fid, "collect", 0, None
            self._prefill(s, text)
            return t("got_it_form", s.lang, form=self.forms[fid]["title"][s.lang]) + "\n" + self._ask(s)

        if s.state == "collect":
            val, ok = parse_field(s.pending, text)
            if not ok:
                s.retries += 1
                msg = self._reask_prompt(s.pending, s.lang)
                if s.retries >= MAX_RETRIES: msg += "\n" + t("help_human", s.lang); self._flag(s)
                return msg
            s.answers[s.pending] = val; s.retries = 0
            return self._ask(s)

        if s.state == "confirm":
            yn = parse_bool(text)
            if yn is True: return self._finish(s)
            k = self._field_from_text(s, text)
            if k:
                s.pending, s.state = k, "correct"
                return FIELDS[k]["question"][s.lang]
            if yn is False:
                s.state = "correct"; s.pending = None
                return "\n".join(f"{i}. {FIELDS[k]['label'][s.lang]}" for i, k in enumerate(self.forms[s.form_id]["fields"], 1))
            return t("reask", s.lang) + t("confirm_q", s.lang)

        if s.state == "correct":
            if s.pending is None:  # user must say which field
                k = self._field_from_text(s, text)
                if not k: return t("reask", s.lang) + t("confirm_q", s.lang)
                s.pending = k
                return FIELDS[k]["question"][s.lang]
            val, ok = parse_field(s.pending, text)
            if not ok:
                s.retries += 1
                return self._reask_prompt(s.pending, s.lang)
            s.answers[s.pending] = val; s.retries = 0
            return t("changed", s.lang) + "\n" + self._to_confirm(s)

        return t("disclaimer", s.lang)

    def _flag(self, s):
        s.needs_human = True
        return True
