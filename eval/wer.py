"""Word error rate.  Test set: CSV 'audio_path,reference' ; hypotheses come from your ASR run.
  python eval/wer.py refs.txt hyps.txt   (one utterance per line)"""
import sys, re, unicodedata

def norm(s): return re.sub(r"[^\w\s]", "", unicodedata.normalize("NFC", s.lower())).split()

def wer(ref, hyp):
    r, h = norm(ref), norm(hyp)
    d = list(range(len(h) + 1))
    for i in range(1, len(r) + 1):
        prev, d[0] = d[0], i
        for j in range(1, len(h) + 1):
            cur = d[j]
            d[j] = min(d[j] + 1, d[j-1] + 1, prev + (r[i-1] != h[j-1]))
            prev = cur
    return d[len(h)] / max(len(r), 1)

if __name__ == "__main__":
    refs, hyps = open(sys.argv[1], encoding="utf-8").read().splitlines(), open(sys.argv[2], encoding="utf-8").read().splitlines()
    scores = [wer(a, b) for a, b in zip(refs, hyps)]
    print(f"WER: {sum(scores)/len(scores):.3f} over {len(scores)} utterances")
