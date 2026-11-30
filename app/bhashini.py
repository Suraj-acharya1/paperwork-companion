"""Bhashini (ULCA / Dhruva) pipeline client: ASR -> NMT -> TTS.
Flow from the plan: (1) search pipeline + get config, (2) compute against the returned callback URL.
!! Endpoints and payload shapes below follow Bhashini's documented 'pipeline' API as I know it, but I could
!! not reach the network while writing this. VERIFY against https://bhashini.gov.in/ulca/ (developer docs)
!! with scripts/bhashini_smoke_test.py before relying on it."""
import os, base64, requests

from .config import env
DEFAULT_CONFIG_URL = "https://meity-auth.ulcacontrib.org/ulca/apis/v0/model/getModelsPipeline"

class BhashiniError(RuntimeError): pass

class Bhashini:
    def __init__(self, timeout=30):
        self.timeout = timeout; self._cfg = {}
        self.user_id = env("BHASHINI_USER_ID", ""); self.key = env("BHASHINI_ULCA_API_KEY", "")
        self.config_url = env("BHASHINI_CONFIG_URL", DEFAULT_CONFIG_URL)

    def _pipeline(self, tasks, source, target=None):
        key = (tuple(t["type"] for t in tasks), source, target)
        if key in self._cfg: return self._cfg[key]
        lang = {"sourceLanguage": source}
        if target: lang["targetLanguage"] = target
        body = {"pipelineTasks": [{"taskType": t["type"], "config": {"language": lang}} for t in tasks],
                "pipelineRequestConfig": {"pipelineId": "64392f96daac500b55c543cd"}}
        r = requests.post(self.config_url, json=body, headers={"userID": self.user_id, "ulcaApiKey": self.key}, timeout=self.timeout)
        if r.status_code != 200: raise BhashiniError(f"pipeline config failed: {r.status_code} {r.text[:200]}")
        self._cfg[key] = r.json(); return self._cfg[key]

    def _compute(self, cfg, tasks, input_data):
        ep = cfg["pipelineInferenceAPIEndPoint"]
        auth = ep["inferenceApiKey"]
        body = {"pipelineTasks": [{"taskType": t["type"], "config": {"language": t["lang"],
                **({"serviceId": self._service(cfg, t["type"])} if self._service(cfg, t["type"]) else {}), **t.get("extra", {})}} for t in tasks],
                "inputData": input_data}
        r = requests.post(ep["callbackUrl"], json=body, headers={auth["name"]: auth["value"]}, timeout=self.timeout)
        if r.status_code != 200: raise BhashiniError(f"compute failed: {r.status_code} {r.text[:200]}")
        return r.json()

    @staticmethod
    def _service(cfg, task_type):
        for c in cfg.get("pipelineResponseConfig", []):
            if c["taskType"] == task_type: return c["config"][0]["serviceId"]
        return None

    def asr(self, wav_bytes: bytes, lang: str) -> str:
        cfg = self._pipeline([{"type": "asr"}], lang)
        out = self._compute(cfg, [{"type": "asr", "lang": {"sourceLanguage": lang}, "extra": {"audioFormat": "wav", "samplingRate": 16000}}],
                            {"audio": [{"audioContent": base64.b64encode(wav_bytes).decode()}]})
        return out["pipelineResponse"][0]["output"][0]["source"]

    def translate(self, text: str, src: str, tgt: str) -> str:
        cfg = self._pipeline([{"type": "translation"}], src, tgt)
        out = self._compute(cfg, [{"type": "translation", "lang": {"sourceLanguage": src, "targetLanguage": tgt}}],
                            {"input": [{"source": text}]})
        return out["pipelineResponse"][0]["output"][0]["target"]

    def tts(self, text: str, lang: str, gender="female") -> bytes:
        cfg = self._pipeline([{"type": "tts"}], lang)
        out = self._compute(cfg, [{"type": "tts", "lang": {"sourceLanguage": lang}, "extra": {"gender": gender}}],
                            {"input": [{"source": text}]})
        return base64.b64decode(out["pipelineResponse"][0]["audio"][0]["audioContent"])
