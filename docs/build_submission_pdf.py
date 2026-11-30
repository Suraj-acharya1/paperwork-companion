"""Builds docs/submission.pdf (text-based, ~9 pages). Usage:
   PUBLIC_URL=https://your.domain REPO_URL=https://github.com/you/repo python docs/build_submission_pdf.py"""
import os, pathlib
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether

PUBLIC_URL = os.environ.get("PUBLIC_URL", "[PUBLIC URL - fill in after deployment]")
REPO_URL = os.environ.get("REPO_URL", "[REPOSITORY URL - fill in]")
OUT = pathlib.Path(__file__).with_name("submission.pdf")

ss = getSampleStyleSheet()
B = ParagraphStyle("B", parent=ss["BodyText"], fontSize=10, leading=14, spaceAfter=5)
H1 = ParagraphStyle("H1", parent=ss["Heading1"], fontSize=16, spaceBefore=10, spaceAfter=6, textColor=colors.HexColor("#1d6b4f"))
H2 = ParagraphStyle("H2", parent=ss["Heading2"], fontSize=12, spaceBefore=8, spaceAfter=4)
T = ParagraphStyle("T", parent=B, fontSize=8.5, leading=11, spaceAfter=0)
TH = ParagraphStyle("TH", parent=T, fontName="Helvetica-Bold", textColor=colors.white)
BL = ParagraphStyle("BL", parent=B, leftIndent=12, bulletIndent=2, spaceAfter=3)
NOTE = ParagraphStyle("N", parent=B, fontSize=9, textColor=colors.HexColor("#6b4a00"), backColor=colors.HexColor("#fff6df"), borderPadding=5, spaceBefore=4, spaceAfter=8)

def P(t, s=B): return Paragraph(t, s)
def bullets(items): return [Paragraph(i, BL, bulletText="\u2022") for i in items]
def table(rows, widths, header=True):
    data = [[Paragraph(str(c), TH if (header and r == 0) else T) for c in row] for r, row in enumerate(rows)]
    t = Table(data, colWidths=[w * mm for w in widths], repeatRows=1 if header else 0)
    st = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#c9c2b0")),
          ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]
    if header: st.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1d6b4f")))
    t.setStyle(TableStyle(st)); return t

s = []
s += [P("Voice-First Paperwork Companion", ParagraphStyle("T0", parent=ss["Title"], fontSize=24, leading=28)),
      P("Submission document: problem, solution, market, dependencies and go-to-market", ParagraphStyle("S0", parent=B, fontSize=12)),
      P(f"Live prototype: {PUBLIC_URL}<br/>Source repository: {REPO_URL}<br/>Prepared: 30 November 2026"),
      P("<b>In one paragraph.</b> Millions of people in India are entitled to pensions, ration cards, certificates and scholarships but "
        "cannot use them because the forms, rules and counters work in English, formal Hindi or legal language. Paperwork Companion lets a person "
        "<b>speak</b> in Kannada, Telugu, Hindi or English, finds the right scheme, asks one follow-up question at a time, reads the details back "
        "for confirmation, fills a <b>draft</b> form, explains in the person's language whether they appear eligible and why, and lists the "
        "documents to bring. It never submits anything. The first customers are the operators who already help citizens with paperwork "
        "(Common Service Centres, NGOs, panchayat volunteers), not individual citizens."),
      P("Reading note: figures marked <b>(source)</b> come from the public sources listed in the appendix. Figures marked <b>(assumption)</b> "
        "are my own hypotheses and have not been validated with customers.", NOTE)]

# 1 Problem
s += [P("1. Problem", H1),
      P("Welfare delivery in India is increasingly digital, but the interface is still language- and literacy-heavy. A first-time applicant "
        "has to (a) know which scheme exists, (b) know whether they qualify, (c) read an English or formal-language form, and (d) know which "
        "documents to carry. Mistakes cost a second trip to a government office, which for a daily-wage worker or an elderly person in a "
        "village is a real loss of income and time."),
      P("What goes wrong today", H2)]
s += bullets([
    "<b>Language gap.</b> Forms and eligibility rules are written in English, Hindi or legalese; many users speak Kannada, Telugu or a regional dialect and some cannot read.",
    "<b>Intermediary dependence.</b> People rely on a village-level operator or a relative to fill forms. Quality varies, and operators repeat the same explanations all day.",
    "<b>Silent ineligibility.</b> People are rejected without understanding why, and are rarely told about an alternative scheme they do qualify for.",
    "<b>Translation is not enough.</b> General translators translate sentences but do not complete the task: pick the scheme, collect the facts, fill the form, list documents."])
s += [P("Who feels it most", H2),
      P("Older adults applying for pensions, low-income families applying for ration cards and income certificates, first-generation students applying "
        "for scholarships, and people with limited reading ability. All of them are better served by speaking than by typing or reading.")]

# 2 Solution
s += [P("2. Solution", H1),
      P("Paperwork Companion is a voice-first assistant that completes one task end to end. The user taps one large microphone button and talks; the "
        "assistant talks back and shows the same text on screen.")]
s += [table([["Step", "What the user experiences", "What happens underneath"],
    ["1. Speak", "Chooses a language, taps the microphone, says what they need (for example, old age pension).", "Browser speech recognition (no key) or Bhashini ASR (if a key is configured) turns speech into text. Typed input is always available."],
    ["2. Route", "Hears which form the assistant will help with.", "Keyword routing across four languages; an optional LLM can pre-fill several fields from one long sentence, each value re-validated."],
    ["3. Ask", "Answers one short question at a time (age, income, district, and so on).", "Deterministic parsers read digits in Hindi, Kannada and Telugu scripts and amounts such as 1.5 lakh. Unclear answers are re-asked, never guessed. After two failures the user is pointed to a volunteer."],
    ["4. Confirm", "Hears the details read back and can say which one to change.", "Read-back confirmation with field-level correction before any result is produced."],
    ["5. Result", "Hears whether they appear eligible, the reasons if not, an alternative scheme, and a document checklist.", "Eligibility rules are plain data files with a cited source per rule. The LLM never decides eligibility."],
    ["6. Take away", "Downloads a draft PDF stamped DRAFT - NOT SUBMITTED and can delete their data with one button.", "PDF generated on demand; sessions live in memory only and expire automatically."]],
    [20, 65, 85])]
s += [P("Design principles", H2)]
s += bullets([
    "<b>Voice first, text second.</b> Large microphone, spoken replies, optional hands-free listening; typing is the fallback, not the default.",
    "<b>Never guess, never submit.</b> Low-confidence answers trigger a re-ask; everything is confirmed; nothing is sent to any government system.",
    "<b>Rules are data.</b> Each eligibility rule lives in a JSON file with its source, so a reviewer (not a programmer) can audit and update it.",
    "<b>Minimal data.</b> No Aadhaar number is collected; no database; sessions expire (default 30 minutes).",
    "<b>Works without keys.</b> The prototype starts with no configuration; paid or restricted services are optional and clearly marked 'key not set'."])
s += [P("Prototype scope (what exists today)", H2),
      table([["Area", "Status"],
             ["Languages", "English, Hindi, Kannada, Telugu (Hindi, Kannada and Telugu prompt text are first drafts that still need native-speaker review)"],
             ["Forms", "Three: old age pension, ration card (BPL), income certificate"],
             ["Voice in / out", "Browser speech recognition and speech synthesis (no key); optional Bhashini ASR/TTS path (implemented, not yet verified against live keys)"],
             ["Eligibility", "Deterministic rule engine. <b>Thresholds are placeholders</b> marked 'TODO: cite official source' and must be verified before real use"],
             ["Output", "Spoken and written explanation, document checklist, draft PDF"],
             ["Quality checks", "16 automated tests (dialogue flows in four languages, server API, key-not-set behaviour, PDF output); extraction-accuracy and word-error-rate scripts"],
             ["Deployment", "Docker Compose; one command; optional HTTPS reverse proxy profile"]], [32, 138])]

s += [PageBreak(), P("3. Addressable market", H1),
      P("Two ways to look at the market: the <b>people</b> who need help, and the <b>paying customers</b> who serve them. The people define the impact; "
        "the customers define the business.")]
s += [P("3.1 The people (need)", H2)]
s += bullets([
    "The National Social Assistance Programme (NSAP) provides financial assistance to over 3.09 crore beneficiaries, including 2.21 crore elderly under IGNOAPS <b>(source: PIB)</b>.",
    "Counting state-run schemes as well, total pension coverage across NSAP and state schemes was reported at about 8.95 crore beneficiaries in 2024-25 <b>(source: Economic Survey 2024-25 as reported in a policy analysis)</b>.",
    "The programme is not shrinking: the Union Cabinet reportedly approved Rs 53,428 crore for NSAP for 2026-27 to 2030-31 <b>(source: news report)</b>.",
    "Language reach of the first three launch languages, by 2011 Census mother tongue: Hindi about 52.8 crore speakers, Telugu about 8.1 crore, Kannada about 4.4 crore <b>(source: Census of India 2011; old data, shown for scale only)</b>.",
    "These are people already inside welfare systems. Many more are eligible but not enrolled; that number is not reliably published, so I do not size it."])
s += [P("3.2 The customers (revenue)", H2),
      P("Individuals with limited income will not pay for this. The natural buyers are the intermediaries who already help people with paperwork and are "
        "paid per transaction: Common Service Centre (CSC) operators, NGOs, panchayat-level volunteers, and state e-governance programmes."),
      P("<b>Anchor fact:</b> 4,07,122 CSCs were functional at Gram Panchayat level as of 30 June 2026, 70,069 of them run by women <b>(source: IBEF citing government data)</b>. "
        "Another report puts total functional CSCs near 4.67 lakh in September 2026 <b>(source: secondary website; treat as approximate)</b>."),
      table([["Layer", "Definition", "Size (illustrative)"],
             ["TAM", "Every Gram-Panchayat-level CSC in India, one subscription each: 4,07,122 x Rs 299 per month x 12", "about Rs 146 crore per year <b>(assumption: price)</b>"],
             ["SAM", "CSCs in regions where Hindi, Kannada or Telugu is the main language, taken as about half of all CSCs", "about 2,03,561 CSCs, about Rs 73 crore per year <b>(assumption: 50% share)</b>"],
             ["SOM (year 3 goal)", "2% of SAM CSCs", "about 4,071 CSCs, about Rs 1.46 crore per year"]], [28, 90, 52]),
      P("The Rs 299 monthly price is a hypothesis to test in pilots, not a validated willingness to pay. A second revenue stream is grant or CSR funding "
        "for NGO and government deployments, where success is measured in forms completed correctly rather than subscriptions.", NOTE),
      P("Why an intermediary-first model", H2)]
s += bullets([
    "Operators are paid per service, so every minute saved per application is more income for them; this is a concrete value story.",
    "Operators already have devices, connectivity and trust in their village, which removes the hardest distribution problem.",
    "A human in the loop reduces the safety risk of a wrong eligibility answer; the tool prepares, the operator verifies."])

# 4 Dependencies
s += [PageBreak(), P("4. Third-party dependencies, cost and availability risk", H1),
      P("The prototype is deliberately built so that <b>nothing paid is required to run it</b>. Each dependency below is either optional or replaceable.")]
s += [table([["Dependency", "Used for", "Cost", "Availability and other risk", "Mitigation"],
 ["Browser Web Speech API (Chrome, Edge, Android)", "Speech to text and spoken replies in the default path", "Free, no key", "Not in every browser (Firefox lacks speech recognition). In Chrome, audio is processed by the browser vendor's cloud service, so it needs internet and has privacy implications. Kannada and Telugu quality and installed voices vary by device. Behaviour can change without notice.", "Typed input always works; optional Bhashini path; plan to add self-hosted ASR; plain-language consent notice."],
 ["Bhashini (MeitY) ASR, translation, TTS", "Optional server-side speech in 22 languages", "Free for developers today. A third-party integration guide reports the terms say API use is for proof of concept only, and production or paid use needs an agreement.", "Production terms, rate limits and uptime guarantees are not confirmed. Keys are per integrator with a small cap. My client code follows the documented pipeline flow but was written without network access, so it is unverified against live keys.", "Run the smoke test with real keys early; open a conversation with the Bhashini team about production use; keep a self-hosted fallback."],
 ["AI4Bharat open models (IndicConformer ASR, IndicTrans2 translation, Indic TTS)", "Planned offline fallback", "Free weights; real cost is compute (CPU or GPU hosting)", "Not integrated yet. Each model has its own licence that must be checked for commercial use. Accuracy on rural dialects and code-mixed speech must be measured on my own test set.", "Week-by-week evaluation plan with a recorded test set and word error rate reporting."],
 ["Anthropic Claude API (optional)", "Pull several fields from one long spoken sentence", "Usage-based per token. One short call per session at most; see the vendor's current price list", "Outage or price change; data leaves the device, so it needs explicit consent. Off by default; shows 'key not set' without a key.", "Every LLM value is re-validated by deterministic parsers and read back. Eligibility never depends on the LLM. A local model (for example via Ollama) can replace it."],
 ["Official scheme texts and state portals", "Source of eligibility rules and document lists", "Free, public", "No API; rules change (for example, NSAP was reported renamed in October 2026), and state rules differ.", "Rules in versioned data files with a source per rule and an owner who reviews them; 'verify at the office' wording on every result."],
 ["Hosting: small VPS, Docker, Caddy, Let's Encrypt", "Public demo and pilots", "A small server is typically a few US dollars per month; a domain adds a small yearly cost (assumption)", "Single server means no redundancy; microphone access needs HTTPS.", "Caddy provides automatic HTTPS; container restarts automatically; move to a managed platform when load grows."],
 ["Open-source libraries: Python standard library, ReportLab, Requests, Noto fonts", "Server, PDF, HTTP, Indic fonts", "Free; permissive or open font licences", "ReportLab does not shape complex Indic scripts, so conjunct letters in Kannada or Telugu names may look imperfect in the PDF.", "Move PDF generation to an HTML-to-PDF engine with proper shaping (planned)."],
 ["Later: WhatsApp Business Platform, IVR / telephony provider", "Reach users without smartphones", "Per-conversation or per-minute fees; onboarding and approval needed", "Not in the prototype. Provider policy and price changes are outside my control.", "Pilot with CSC operators first; add channels only when a partner funds them."]],
 [27, 25, 27, 50, 41])]

# 5 GTM
s += [PageBreak(), P("5. Go-to-market plan", H1),
      P("Strategy: win trust with a small number of operators in one region, prove time saved and fewer rejected forms, then scale through the channels that "
        "already aggregate operators.")]
s += [table([["Phase", "Timing", "What we do", "Success measure"],
 ["0. Validate", "Months 0-2", "Interview 10 or more CSC operators, NGO caseworkers and panchayat volunteers in Ballari district and nearby (Karnataka). Record 30-50 real utterances including code-mixed speech. Verify and cite the rules for the three forms. Get native-speaker review of prompts.", "Measured word error rate and field-extraction accuracy; list of the five most painful forms; willingness-to-pay signal"],
 ["1. Pilot", "Months 2-5", "Free pilot with 20-50 CSCs or an NGO network in Karnataka. Operators use the tool beside the usual process. Volunteer review of every draft.", "Time per application versus baseline; share of drafts accepted first time; user can explain back what to bring"],
 ["2. Paid beta", "Months 5-9", "Start charging operators (hypothesis: Rs 299 per month). Add the next 3-5 forms and Telugu and Hindi depth. Offer a free tier for NGOs.", "Paid conversion; monthly retention; support requests per operator"],
 ["3. Partnerships", "Months 9-18", "Approach CSC e-Governance Services India and state designated agencies for a listing or integration; seek Bhashini ecosystem visibility; pursue CSR and grant funding for NGO deployments; explore WhatsApp and IVR with a funded partner.", "Signed partnership; number of operators onboarded through channels"]],
 [22, 20, 82, 46])]
s += [P("Channels", H2)]
s += bullets([
    "<b>Direct to operators:</b> demo at CSC trainings and district meetings; a one-page guide in Kannada and Telugu; a WhatsApp group for operator support.",
    "<b>NGOs and civil society:</b> organisations that run legal-aid or social-security camps; grant-funded deployments.",
    "<b>Government and ecosystem:</b> state e-governance programmes, district administrations and the national language-technology ecosystem as endorsement and reach.",
    "<b>Content:</b> short video demos in local languages showing a real application from first word to document checklist."])
s += [P("Pricing and positioning (hypotheses)", H2)]
s += bullets([
    "Operators: monthly subscription, price to be tested; free for volunteers and NGOs.",
    "Institutions: per-district or per-programme licence, plus reporting on forms completed and common rejection reasons.",
    "Positioning: 'the operator's assistant', not a replacement. This keeps a human accountable for submission."])
s += [P("Trust, safety and compliance", H2)]
s += bullets([
    "Wrong advice is the main risk: deterministic rules, cited sources, 'verify at the office' wording, read-back confirmation and a human-help path.",
    "Privacy: no Aadhaar number collected, in-memory sessions with automatic deletion, an explicit delete button, and a visible notice that browser speech recognition may use the browser vendor's cloud.",
    "India's Digital Personal Data Protection Act applies once real personal data is processed at scale; a compliance review (consent, retention, grievance contact) is a pilot-phase task, and I have not yet done it.",
    "Fairness: measure error rates separately by language, dialect, gender and age group, and publish them."])

# 6 status/run
s += [P("6. Honest status, limits and roadmap", H1),
      P("What I have verified myself: the dialogue manager, extraction, eligibility engine, PDF output and the HTTP API pass 16 automated tests, "
        "and the server starts with no configuration and serves the main screen and a status endpoint reporting 'key not set'. "
        "What I have <b>not</b> verified: the container build itself (no Docker in my build environment), the Bhashini calls, the LLM call, "
        "and the in-browser microphone flow on real phones. These are the first items on the roadmap."),
      table([["Priority", "Next step"],
             ["1", "Test the voice flow on real Android and desktop Chrome in Kannada and Telugu; fix problems found"],
             ["2", "Verify Bhashini with real keys using the included smoke test; record the real limits and terms"],
             ["3", "Cite official sources and correct thresholds for every rule; native-speaker review of all prompts"],
             ["4", "Record 30-50 test utterances (including code-mixed); report word error rate and extraction accuracy"],
             ["5", "Add retrieval over scheme text for 'why am I not eligible' explanations; HTML-based PDF for correct Indic shaping"],
             ["6", "Self-hosted ASR fallback (IndicConformer); volunteer review dashboard; WhatsApp or IVR access"]], [18, 152]),
      P("How to run: <font face='Courier'>docker compose up --build</font> then open http://localhost:8000. No .env file or keys are needed; "
        "a .env.example lists every variable. For a public HTTPS deployment set DOMAIN and run "
        "<font face='Courier'>docker compose --profile public up -d --build</font>.")]

# Appendix
s += [P("Appendix: sources", H1)]
s += bullets([
    "PIB (Government of India), National Social Assistance Programme factsheet: over 3.09 crore beneficiaries; 2.21 crore under IGNOAPS (static.pib.gov.in, November 2025).",
    "IBEF news item on government digital service delivery: 4,07,122 functional CSCs at Gram Panchayat level as of 30 June 2026, 70,069 women-operated.",
    "eChai Ventures page on CSC: about 4.67 lakh functional CSCs in September 2026 (secondary; approximate).",
    "Policy analysis (impriindia.com) quoting Economic Survey 2024-25: about 8.95 crore pension beneficiaries across NSAP and state schemes.",
    "Onmanorama current affairs, 16 October 2026: Cabinet approval of Rs 53,428 crore for NSAP 2026-27 to 2030-31 and reported renaming (news report; verify).",
    "Ecorpit, Indic localization cost guide (2026): Bhashini onboarding via ULCA portal and statement that API use is for proof of concept, with production use requiring contact with the Bhashini team (third-party summary; confirm with Bhashini directly).",
    "Bhashini / ULCA open-source repository (github.com/bhashini-dibd/ulca) and the Bhashini portal (bhashini.gov.in): platform description.",
    "Census of India 2011, mother-tongue tables: Hindi, Telugu and Kannada speaker counts (quoted from memory of the published totals; verify before external use).",
    "All market sizing arithmetic in section 3.2 is mine and rests on the stated assumptions."])

SimpleDocTemplate(str(OUT), pagesize=A4, leftMargin=20*mm, rightMargin=20*mm, topMargin=18*mm, bottomMargin=18*mm,
                  title="Voice-First Paperwork Companion - Submission", author="Paperwork Companion").build(s)
print("wrote", OUT)
