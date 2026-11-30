"""Optional LLM layer: pulls several fields out of one free-form utterance.
Output is only a *suggestion*: every value is re-validated by the deterministic parsers and then read back to the user.
The LLM never decides eligibility. Without ANTHROPIC_API_KEY this feature is simply off ('key not set')."""
import json, requests
from .config import env, llm_configured
from .i18n import FIELDS

class LLMExtractor:
    URL = "https://api.anthropic.com/v1/messages"
    @property
    def available(self): return llm_configured()

    def __call__(self, text, lang, field_keys):
        if not self.available: return {}
        spec = {k: {"type": FIELDS[k]["type"], "meaning": FIELDS[k]["label"]["en"]} for k in field_keys}
        prompt = ("Extract ONLY facts the user explicitly stated. Return one JSON object using only these keys "
                  f"(omit any key the user did not state; never guess): {json.dumps(spec)}. "
                  "Values are short strings: numbers as digits (rupees for income), booleans as yes/no, gender as male/female.\n"
                  f"User said (language {lang}): {text}")
        r = requests.post(self.URL, timeout=20, headers={"x-api-key": env("ANTHROPIC_API_KEY"), "anthropic-version": "2023-06-01",
                          "content-type": "application/json"},
                          json={"model": env("LLM_MODEL", "claude-haiku-5-5"), "max_tokens": 300,
                                "messages": [{"role": "user", "content": prompt}]})
        r.raise_for_status()
        out = "".join(b.get("text", "") for b in r.json().get("content", []))
        a, b = out.find("{"), out.rfind("}")
        return json.loads(out[a:b+1]) if a >= 0 and b > a else {}
