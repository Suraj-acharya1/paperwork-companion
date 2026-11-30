"""Deterministic eligibility. Rules live in data/forms/*.json so they can be cited and audited.
The LLM never decides eligibility."""
import json, operator
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data" / "forms"
_OPS = {"<=": operator.le, ">=": operator.ge, "==": operator.eq, "<": operator.lt, ">": operator.gt, "!=": operator.ne}

def load_forms():
    return {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in sorted(DATA.glob("*.json"))}

def evaluate(form, answers, lang="en"):
    """Returns {eligible: bool, failed: [reason], passed: [reason], sources: [str]}."""
    failed, passed, sources = [], [], []
    for rule in form["rules"]:
        val = answers.get(rule["field"])
        reason = rule["reason"].get(lang) or rule["reason"]["en"]
        sources.append(rule.get("source", ""))
        if val is not None and _OPS[rule["op"]](val, rule["value"]):
            passed.append(reason)
        else:
            failed.append(reason)
    return {"eligible": not failed, "failed": failed, "passed": passed, "sources": sources}
