"""Field-extraction accuracy over data/test_utterances/extraction_cases.jsonl.  Add your own recorded/transcribed cases."""
import json, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from app.extraction import parse_field
cases = [json.loads(l) for l in open(pathlib.Path(__file__).resolve().parent.parent / "data/test_utterances/extraction_cases.jsonl", encoding="utf-8") if l.strip()]
bad = []
for c in cases:
    got, _ = parse_field(c["field"], c["text"])
    if got != c["expected"]: bad.append((c, got))
print(f"Extraction accuracy: {len(cases)-len(bad)}/{len(cases)} = {(len(cases)-len(bad))/len(cases):.0%}")
for c, got in bad: print("  MISS:", c["field"], repr(c["text"]), "expected", c["expected"], "got", got)
