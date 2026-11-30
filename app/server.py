"""Dependency-free HTTP server (stdlib). Serves the voice UI and a small JSON API.
Run:  python -m app.server     (PORT env, default 8000)
Sessions live in memory only, expire after SESSION_TTL_MINUTES, and can be deleted by the user."""
import json, re, time, threading, pathlib, logging
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse
from .config import env, bhashini_configured, llm_configured
from .dialogue import DialogueManager
from .llm import LLMExtractor
from .pdf_gen import build_draft_pdf
from .voice import Voice, KeyNotSet
from .i18n import LANGS

ROOT = pathlib.Path(__file__).resolve().parent.parent
INDEX = ROOT / "ui" / "index.html"
MAX_JSON, MAX_AUDIO, MAX_SESSIONS = 20_000, 8_000_000, 500
TTL = int(env("SESSION_TTL_MINUTES", "30")) * 60

llm = LLMExtractor()
dm = DialogueManager(extractor=llm if llm.available else None)
voice = Voice()
SESSIONS, LOCK = {}, threading.Lock()   # id -> (session, last_seen)
log = logging.getLogger("paperwork")

def _purge():
    now = time.time()
    for k in [k for k, (_, t) in SESSIONS.items() if now - t > TTL]: SESSIONS.pop(k, None)

def status():
    return {"browser_speech": "runs in your browser (no key needed; Chrome/Edge/Android)",
            "bhashini": "configured" if bhashini_configured() else "key not set",
            "llm": "configured" if llm_configured() else "key not set",
            "typed_input": "always available", "session_ttl_minutes": TTL // 60}

def view(s, reply):
    return {"session_id": s.id, "reply": reply, "state": s.state, "needs_human": s.needs_human,
            "answers": s.answers, "result": s.result}

SESSION_RE = re.compile(r"^/api/session/([0-9a-f]{12})(?:/(message|audio|speak|draft\.pdf))?$")

class Handler(BaseHTTPRequestHandler):
    server_version = "Paperwork/1.0"
    def log_message(self, fmt, *a): log.info("%s %s", self.address_string(), fmt % a)

    def _send(self, code, body=b"", ctype="application/json", extra=None):
        if isinstance(body, (dict, list)): body = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store"); self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Permissions-Policy", "microphone=(self)")
        self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; media-src 'self' blob:; img-src 'self' data:")
        for k, v in (extra or {}).items(): self.send_header(k, v)
        self.end_headers(); self.wfile.write(body)

    def _err(self, code, msg): self._send(code, {"error": msg})
    def _body(self, limit):
        n = int(self.headers.get("Content-Length") or 0)
        if n > limit: raise ValueError("too large")
        return self.rfile.read(n)
    def _json(self):
        try: return json.loads(self._body(MAX_JSON) or b"{}")
        except Exception: return None
    def _session(self, sid):
        with LOCK:
            _purge(); item = SESSIONS.get(sid)
            if item: SESSIONS[sid] = (item[0], time.time()); return item[0]
        return None

    def do_GET(self):
        u = urlparse(self.path); p = u.path
        if p in ("/", "/index.html"): return self._send(200, INDEX.read_bytes(), "text/html; charset=utf-8")
        if p == "/health": return self._send(200, {"ok": True})
        if p == "/api/status": return self._send(200, status())
        m = SESSION_RE.match(p)
        if m and m.group(2) == "draft.pdf":
            s = self._session(m.group(1))
            if not s: return self._err(404, "unknown or expired session")
            if s.state != "done": return self._err(409, "finish the conversation first")
            return self._send(200, build_draft_pdf(dm.forms[s.form_id], s.answers, s.result, s.lang), "application/pdf",
                              {"Content-Disposition": 'attachment; filename="draft_application.pdf"'})
        self._err(404, "not found")

    def do_POST(self):
        p = urlparse(self.path).path
        if p == "/api/turn":
            d = self._json()
            sid = (d or {}).get("session_id")
            text = (d or {}).get("text")
            s = self._session(sid) if sid else None
            if not s: return self._err(404, "unknown or expired session")
            if not isinstance(text, str) or len(text) > 1000: return self._err(400, "text required (max 1000 chars)")
            with LOCK: out = view(s, dm.handle(s, text))
            return self._send(200, out)
        if p == "/api/session":
            d = self._json()
            if d is None or d.get("lang", "en") not in LANGS: return self._err(400, f"lang must be one of {LANGS}")
            s, greeting = dm.start(d.get("lang", "en"))
            with LOCK:
                _purge()
                if len(SESSIONS) >= MAX_SESSIONS: return self._err(503, "busy, try again shortly")
                SESSIONS[s.id] = (s, time.time())
            return self._send(200, view(s, greeting))
        m = SESSION_RE.match(p)
        if not m or not m.group(2): return self._err(404, "not found")
        s = self._session(m.group(1))
        if not s: return self._err(404, "unknown or expired session")
        kind = m.group(2)
        if kind == "message":
            d = self._json(); text = (d or {}).get("text")
            if not isinstance(text, str) or len(text) > 1000: return self._err(400, "text required (max 1000 chars)")
            with LOCK: out = view(s, dm.handle(s, text))
            return self._send(200, out)
        if kind == "audio":     # raw 16 kHz mono WAV body
            try: wav = self._body(MAX_AUDIO)
            except ValueError: return self._err(413, "audio too large")
            try: heard = voice.transcribe(wav, s.lang)
            except KeyNotSet: return self._err(501, "key not set")
            except Exception as e: log.warning("ASR failed: %s", e); return self._err(502, "speech service failed - please type")
            with LOCK: out = view(s, dm.handle(s, heard))
            out["heard"] = heard; return self._send(200, out)
        if kind == "speak":
            d = self._json(); text = (d or {}).get("text")
            if not isinstance(text, str) or len(text) > 1500: return self._err(400, "text required")
            try: return self._send(200, voice.speak(text, s.lang), "audio/wav")
            except KeyNotSet: return self._err(501, "key not set")
            except Exception as e: log.warning("TTS failed: %s", e); return self._err(502, "speech service failed")
        self._err(404, "not found")

    def do_DELETE(self):
        m = SESSION_RE.match(urlparse(self.path).path)
        if not m or m.group(2): return self._err(404, "not found")
        with LOCK: SESSIONS.pop(m.group(1), None)
        self._send(200, {"deleted": True})

def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    port = int(env("PORT", "8000"))
    log.info("Listening on :%d | bhashini=%s llm=%s", port, status()["bhashini"], status()["llm"])
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()

if __name__ == "__main__": main()
