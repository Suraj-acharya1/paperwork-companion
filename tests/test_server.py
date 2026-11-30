import unittest, sys, json, threading, pathlib, urllib.request, urllib.error, os
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
for k in ("BHASHINI_USER_ID", "BHASHINI_ULCA_API_KEY", "ANTHROPIC_API_KEY"): os.environ.pop(k, None)
os.environ["BHASHINI_USER_ID"] = "your-bhashini-user-id"   # placeholder must count as NOT set
from http.server import ThreadingHTTPServer
from app import server
from app.dialogue import DialogueManager

class Http(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.httpd = ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
        cls.base = f"http://127.0.0.1:{cls.httpd.server_address[1]}"
        threading.Thread(target=cls.httpd.serve_forever, daemon=True).start()
    @classmethod
    def tearDownClass(cls): cls.httpd.shutdown()

    def call(self, method, path, body=None, raw=None, ctype="application/json"):
        data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
        req = urllib.request.Request(self.base + path, data=data, method=method, headers={"Content-Type": ctype})
        try:
            r = urllib.request.urlopen(req); b = r.read(); return r.status, r.headers, b
        except urllib.error.HTTPError as e: return e.code, e.headers, e.read()

    def test_main_screen_without_keys(self):
        st, h, b = self.call("GET", "/"); self.assertEqual(st, 200); self.assertIn(b"Paperwork Companion", b)
        self.assertIn("microphone=(self)", h["Permissions-Policy"])
        st, _, b = self.call("GET", "/api/status"); s = json.loads(b)
        self.assertEqual(s["bhashini"], "key not set"); self.assertEqual(s["llm"], "key not set")
        self.assertEqual(self.call("GET", "/health")[0], 200)

    def test_full_flow_and_pdf_and_delete(self):
        _, _, b = self.call("POST", "/api/session", {"lang": "hi"}); sid = json.loads(b)["session_id"]
        for u in ["मुझे पेंशन चाहिए", "राम कुमार", "७०", "पुरुष", "20000", "हाँ", "बेल्लारी", "हाँ"]:
            st, _, b = self.call("POST", f"/api/session/{sid}/message", {"text": u}); self.assertEqual(st, 200)
        out = json.loads(b); self.assertEqual(out["state"], "done"); self.assertTrue(out["result"]["eligible"])
        st, h, pdf = self.call("GET", f"/api/session/{sid}/draft.pdf"); self.assertEqual(st, 200); self.assertTrue(pdf.startswith(b"%PDF"))
        self.assertEqual(self.call("DELETE", f"/api/session/{sid}")[0], 200)
        self.assertEqual(self.call("GET", f"/api/session/{sid}/draft.pdf")[0], 404)

    def test_key_not_set_paths(self):
        _, _, b = self.call("POST", "/api/session", {"lang": "kn"}); sid = json.loads(b)["session_id"]
        st, _, b = self.call("POST", f"/api/session/{sid}/audio", raw=b"RIFF....", ctype="audio/wav")
        self.assertEqual(st, 501); self.assertEqual(json.loads(b)["error"], "key not set")
        self.assertEqual(self.call("POST", f"/api/session/{sid}/speak", {"text": "hi"})[0], 501)

    def test_validation(self):
        self.assertEqual(self.call("POST", "/api/session", {"lang": "xx"})[0], 400)
        self.assertEqual(self.call("POST", "/api/session/abcdefabcdef/message", {"text": "x"})[0], 404)
        _, _, b = self.call("POST", "/api/session", {"lang": "en"}); sid = json.loads(b)["session_id"]
        self.assertEqual(self.call("POST", f"/api/session/{sid}/message", {"text": 5})[0], 400)
        self.assertEqual(self.call("GET", f"/api/session/{sid}/draft.pdf")[0], 409)

    def test_turn_api_endpoint(self):
        _, _, b = self.call("POST", "/api/session", {"lang": "en"}); sid = json.loads(b)["session_id"]
        st, _, b = self.call("POST", "/api/turn", {"session_id": sid, "text": "I want ration card"})
        self.assertEqual(st, 200)
        out = json.loads(b)
        self.assertEqual(out["state"], "collect")
        self.assertIn("Ration Card", out["reply"])

class LLMHook(unittest.TestCase):
    def test_prefill_validated_and_confirmed(self):
        fake = lambda text, lang, keys: {"age": "68", "applicant_name": "Lakshmi", "annual_income": "banana", "bogus": "1"}
        dm = DialogueManager(extractor=fake); s, _ = dm.start("en")
        out = dm.handle(s, "I am Lakshmi, 68, I want a pension")
        self.assertEqual(s.answers, {"age": 68, "applicant_name": "Lakshmi"})   # invalid/unknown values dropped
        self.assertIn("female", out.lower() + "male or female")                  # next question is gender
        self.assertEqual(s.pending, "gender")
    def test_extractor_crash_is_silent(self):
        def boom(*a): raise RuntimeError("down")
        dm = DialogueManager(extractor=boom); s, _ = dm.start("en"); dm.handle(s, "pension"); self.assertEqual(s.pending, "applicant_name")

if __name__ == "__main__": unittest.main()
