# Voice-First Paperwork Companion

Speak in Kannada, Telugu, Hindi or English. The assistant finds the right form (old age pension, ration card, income certificate),
asks one question at a time, reads the details back, explains eligibility and what documents to bring, and produces a **draft** PDF.
It never submits anything. Submission document: `docs/submission.pdf`.

## Run (local)
    docker compose up --build
    # open http://localhost:8000

No `.env` file and no keys are needed. Features that need a key show **"key not set"** (see the status panel on the page).
`.env.example` lists every variable with placeholder values (placeholders count as "not set"). Never commit a real `.env`.

Voice input works with no key through the browser's built-in speech recognition (Chrome / Edge / Android Chrome; typed input is always available).
Optional keys: `BHASHINI_*` (server-side ASR/TTS), `ANTHROPIC_API_KEY` (fill several fields from one sentence).

## Public URL (HTTPS is required for the microphone)
On any small VPS with Docker, ports 80/443 open and a DNS A record pointing at it:

    cp .env.example .env          # set DOMAIN=your.domain ; keys optional
    docker compose --profile public up -d --build
    # -> https://your.domain  (Caddy obtains the certificate automatically)

Deploy the same commit you submit so the live site matches the repo. `restart: unless-stopped` keeps it up across reboots;
add an external uptime monitor and check `https://your.domain/health`.
Then rebuild the submission PDF with your links: `PUBLIC_URL=https://your.domain REPO_URL=https://github.com/you/repo python docs/build_submission_pdf.py`

## Develop / test (no Docker needed; Python 3.11+)
    pip install -r requirements-dev.txt
    python -m unittest discover -s tests -v     # 16 tests: dialogue (4 languages), HTTP API, key-not-set paths, PDF
    python eval/extraction_eval.py              # field-extraction accuracy
    PORT=8000 python -m app.server              # run without Docker

## Layout
    app/        server.py (stdlib HTTP), dialogue.py, extraction.py, eligibility.py, pdf_gen.py, voice.py, bhashini.py, llm.py, i18n.py
    data/forms/ form schemas + eligibility rules (JSON, one source per rule)
    ui/         index.html (voice-first single page, no external assets)
    eval/       word error rate + extraction accuracy      docs/  submission PDF + generator
    scripts/    bhashini_smoke_test.py (ASR -> translate -> TTS with real keys)

## Known limits (be honest with evaluators)
- Eligibility thresholds are **placeholders** (`source: TODO` in each rule file); verify against official scheme text before real use.
- Hindi/Kannada/Telugu prompts are first drafts needing native-speaker review.
- Bhashini and LLM code paths are implemented but unverified against live keys. The Docker build and the in-browser microphone flow were not run in the authoring environment.
- PDF text in Indic scripts uses ReportLab (no complex-script shaping); conjuncts in names may render imperfectly.
- Spoken Indic number *words* ("दो लाख") are not parsed; digits and "2 लाख" style are.
- Sessions are in memory only (deleted after 30 min or on "Start over"); no Aadhaar number is collected.
