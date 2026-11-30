import unittest, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from app.extraction import parse_int, parse_bool, parse_choice, parse_text, parse_field
from app.dialogue import DialogueManager
from app.pdf_gen import build_draft_pdf

class Extraction(unittest.TestCase):
    def test_ints(self):
        self.assertEqual(parse_int("I am 65 years old"), 65)
        self.assertEqual(parse_int("मेरी उम्र ६५ साल है"), 65)
        self.assertEqual(parse_int("ನನಗೆ ೬೫ ವರ್ಷ"), 65)
        self.assertEqual(parse_int("sixty five"), 65)
        self.assertEqual(parse_int("1.5 lakh"), 150000)
        self.assertEqual(parse_int("दो लाख"), 200000)
        self.assertEqual(parse_int("2 लाख"), 200000)
        self.assertEqual(parse_int("80 ಸಾವಿರ"), 80000)
        self.assertEqual(parse_int("50 వేలు"), 50000)
        self.assertEqual(parse_int("150", 0, 120), None)   # out of range -> re-ask
    def test_regional_number_words(self):
        # Telugu numbers, human counters, and transliterated English
        self.assertEqual(parse_int("నాలుగు మంది."), 4)
        self.assertEqual(parse_int("ఫోర్ మెంబర్."), 4)
        self.assertEqual(parse_int("నాలుగు."), 4)
        self.assertEqual(parse_int("రెండు లక్షలు"), 200000)
        self.assertEqual(parse_int("ఇద్దరు సభ్యులు"), 2)

        # Kannada numbers, human counters, and transliterated English
        self.assertEqual(parse_int("ನಾಲ್ಕು ಜನ"), 4)
        self.assertEqual(parse_int("ನಾಲ್ವರು"), 4)
        self.assertEqual(parse_int("ಫೋರ್ ಮೆಂಬರ್"), 4)
        self.assertEqual(parse_int("ಮೂರು ಸಾವಿರ"), 3000)

        # Hindi numbers and transliterated English
        self.assertEqual(parse_int("चार सदस्य"), 4)
        self.assertEqual(parse_int("दो लाख"), 200000)
        self.assertEqual(parse_int("फोर मेंबर्स"), 4)
    def test_bool_choice_text(self):
        self.assertTrue(parse_bool("हाँ जी")); self.assertFalse(parse_bool("ಇಲ್ಲ"))
        self.assertTrue(parse_bool("అవును")); self.assertIsNone(parse_bool("maybe"))
        self.assertEqual(parse_choice("मैं महिला हूँ", ["male", "female"]), "female")
        self.assertEqual(parse_text("my name is Lakshmi Devi"), "Lakshmi Devi")
    def test_confirmation_normalization(self):
        self.assertTrue(parse_bool("Yes."))
        self.assertTrue(parse_bool("Everything is good."))
        self.assertTrue(parse_bool("All good!"))
        self.assertTrue(parse_bool("Looks good, proceed."))
        self.assertTrue(parse_bool("Everything is correct."))
        self.assertTrue(parse_bool("सही है।"))
        self.assertTrue(parse_bool("ಸರಿಯಾಗಿದೆ."))
        self.assertTrue(parse_bool("సరిగ్గా ఉంది."))
    def test_occupation_and_purpose_validation(self):
        # ASR phonetic normalization: "retired version" -> "retired person"
        val, ok = parse_field("occupation", "retired version")
        self.assertTrue(ok)
        self.assertEqual(val, "retired person")

        val, ok = parse_field("occupation", "former")
        self.assertTrue(ok)
        self.assertEqual(val, "farmer")

        # Invalid occupation should be rejected
        val, ok = parse_field("occupation", "blue table")
        self.assertFalse(ok)
        self.assertIsNone(val)

        val, ok = parse_field("occupation", "banana")
        self.assertFalse(ok)
        self.assertIsNone(val)

        # Purpose validation: short words and with trailing period
        val, ok = parse_field("purpose", "Job.")
        self.assertTrue(ok)
        self.assertEqual(val, "job")

        val, ok = parse_field("purpose", "job")
        self.assertTrue(ok)
        self.assertEqual(val, "job")

        val, ok = parse_field("purpose", "for college admission")
        self.assertTrue(ok)
        self.assertEqual(val, "education")

        val, ok = parse_field("purpose", "blue table")
        self.assertFalse(ok)
        self.assertIsNone(val)

    def test_new_fields_extraction(self):
        # Land acres extraction in English and Indic languages
        val, ok = parse_field("land_acres", "5 acres")
        self.assertTrue(ok); self.assertEqual(val, 5)

        val, ok = parse_field("land_acres", "2.5 acre")
        self.assertTrue(ok); self.assertEqual(val, 2.5)

        val, ok = parse_field("land_acres", "3 ಎಕರೆ")
        self.assertTrue(ok); self.assertEqual(val, 3)

        val, ok = parse_field("land_acres", "4 ఎకరాలు")
        self.assertTrue(ok); self.assertEqual(val, 4)

        val, ok = parse_field("land_acres", "2 एकड़")
        self.assertTrue(ok); self.assertEqual(val, 2)

        # Support type
        val, ok = parse_field("support_type", "old age home care")
        self.assertTrue(ok); self.assertEqual(val, "old age home care")

        val, ok = parse_field("support_type", "monthly pension")
        self.assertTrue(ok); self.assertEqual(val, "monthly pension")

        # Gas service type
        val, ok = parse_field("gas_service_type", "cylinder refill booking")
        self.assertTrue(ok); self.assertEqual(val, "refill booking")

        val, ok = parse_field("gas_service_type", "new gas connection")
        self.assertTrue(ok); self.assertEqual(val, "new connection")

        # Aadhaar service type
        val, ok = parse_field("aadhaar_service_type", "update details")
        self.assertTrue(ok); self.assertEqual(val, "update details")

        val, ok = parse_field("aadhaar_service_type", "apply for new card")
        self.assertTrue(ok); self.assertEqual(val, "new card")

        # Education level
        val, ok = parse_field("education_level", "studying in degree college")
        self.assertTrue(ok); self.assertEqual(val, "degree / higher education")

        val, ok = parse_field("education_level", "PUC 2nd year")
        self.assertTrue(ok); self.assertEqual(val, "puc / 12th")

        val, ok = parse_field("education_level", "10th standard school")
        self.assertTrue(ok); self.assertEqual(val, "school")

def run(dm, lang, utterances):
    s, _ = dm.start(lang); out = None
    for u in utterances: out = dm.handle(s, u)
    return s, out

class Flows(unittest.TestCase):
    def setUp(self): self.dm = DialogueManager()
    def test_pension_eligible_english(self):
        s, out = run(self.dm, "en", ["I want old age pension", "Lakshmi Devi", "68", "female", "40000", "yes", "Ballari", "yes"])
        self.assertEqual(s.state, "done"); self.assertTrue(s.result["eligible"]); self.assertIn("NOT been submitted", out)
    def test_confirmation_with_trailing_period(self):
        s, out = run(self.dm, "en", ["I want old age pension", "Lakshmi Devi", "68", "female", "40000", "yes", "Ballari", "Yes."])
        self.assertEqual(s.state, "done"); self.assertTrue(s.result["eligible"])
    def test_confirmation_with_natural_phrase(self):
        s, out = run(self.dm, "en", ["I want old age pension", "Lakshmi Devi", "68", "female", "40000", "yes", "Ballari", "Everything is good."])
        self.assertEqual(s.state, "done"); self.assertTrue(s.result["eligible"])
    def test_pension_too_young_hindi(self):
        s, out = run(self.dm, "hi", ["मुझे पेंशन चाहिए", "राम कुमार", "५५", "पुरुष", "30000", "हाँ", "बेल्लारी", "हाँ"])
        self.assertFalse(s.result["eligible"]); self.assertIn("60", out)
    def test_ration_kannada(self):
        s, out = run(self.dm, "kn", ["ಪಡಿತರ ಚೀಟಿ ಬೇಕು", "ಲಕ್ಷ್ಮಿ", "೪೫", "ಮಹಿಳೆ", "5", "೧ ಲಕ್ಷ", "ಬಳ್ಳಾರಿ", "ಇಲ್ಲ", "ಹೌದು"])
        self.assertEqual(s.answers["annual_income"], 100000); self.assertTrue(s.result["eligible"])
    def test_income_cert_telugu(self):
        s, out = run(self.dm, "te", ["ఆదాయ ధృవీకరణ పత్రం కావాలి", "రాము", "30", "రైతు", "60 వేలు", "అనంతపురం", "స్కాలర్‌షిప్", "అవును"])
        self.assertEqual(s.state, "done"); self.assertEqual(s.answers["annual_income"], 60000)
    def test_occupation_reask_helpful_prompt(self):
        s, _ = self.dm.start("en")
        self.dm.handle(s, "income certificate")
        self.dm.handle(s, "Ramesh")
        self.dm.handle(s, "35")
        # pending is occupation
        out = self.dm.handle(s, "blue table")
        self.assertIn("That doesn't sound like a valid occupation", out)
        self.assertEqual(s.pending, "occupation")
        # correct input with ASR slip
        out = self.dm.handle(s, "retired version")
        self.assertEqual(s.answers["occupation"], "retired person")
        self.assertEqual(s.pending, "annual_income")
    def test_purpose_reask_and_acceptance(self):
        s, _ = self.dm.start("en")
        self.dm.handle(s, "income certificate")
        self.dm.handle(s, "Ramesh")
        self.dm.handle(s, "35")
        self.dm.handle(s, "farmer")
        self.dm.handle(s, "50000")
        self.dm.handle(s, "Ballari")
        # pending is purpose
        out = self.dm.handle(s, "random gibberish")
        self.assertIn("That doesn't sound like a valid purpose", out)
        self.assertEqual(s.pending, "purpose")
        out = self.dm.handle(s, "Job.")
        self.assertEqual(s.answers["purpose"], "job")
        self.assertEqual(s.state, "confirm")
    def test_opening_greetings(self):
        # English greeting
        s, _ = self.dm.start("en")
        out = self.dm.handle(s, "Hello!")
        self.assertIn("Welcome to Paperwork Companion", out)
        self.assertEqual(s.state, "route")

        out = self.dm.handle(s, "hi")
        self.assertIn("Welcome to Paperwork Companion", out)
        self.assertEqual(s.state, "route")

        # Hindi greeting
        s_hi, _ = self.dm.start("hi")
        out_hi = self.dm.handle(s_hi, "नमस्ते")
        self.assertIn("स्वागत", out_hi)
        self.assertEqual(s_hi.state, "route")

        # Kannada greeting
        s_kn, _ = self.dm.start("kn")
        out_kn = self.dm.handle(s_kn, "ನಮಸ್ಕಾರ")
        self.assertIn("ಸುಸ್ವಾಗತ", out_kn)
        self.assertEqual(s_kn.state, "route")

        # Telugu greeting
        s_te, _ = self.dm.start("te")
        out_te = self.dm.handle(s_te, "నమస్కారం")
        self.assertIn("స్వాగతం", out_te)
        self.assertEqual(s_te.state, "route")

    def test_opening_office_questions(self):
        s, _ = self.dm.start("en")
        out = self.dm.handle(s, "where is the office?")
        self.assertIn("Common Service Centre", out)
        self.assertIn("Nadakacheri", out)
        self.assertEqual(s.state, "route")

        out2 = self.dm.handle(s, "csc address")
        self.assertIn("Common Service Centre", out2)
        self.assertEqual(s.state, "route")

        # Kannada office question
        s_kn, _ = self.dm.start("kn")
        out_kn = self.dm.handle(s_kn, "ನಾಡಕಚೇರಿ ಎಲ್ಲಿಗೆ ಹೋಗಬೇಕು")
        self.assertIn("ನಾಡಕಚೇರಿ", out_kn)
        self.assertEqual(s_kn.state, "route")

    def test_opening_other_schemes_and_transition(self):
        s, _ = self.dm.start("en")
        out = self.dm.handle(s, "Can I get a housing scheme?")
        self.assertIn("covers 7 services", out)
        self.assertIn("Income Certificate", out)
        self.assertEqual(s.state, "route")

        # User confirms they want Income Certificate
        out_yn = self.dm.handle(s, "Yes please.")
        self.assertEqual(s.state, "collect")
        self.assertEqual(s.form_id, "income_certificate")
        self.assertIn("Income Certificate", out_yn)
        self.assertEqual(s.pending, "applicant_name")

    def test_scholarship_flow(self):
        s, out = run(self.dm, "en", ["I want scholarship", "Ananya Sharma", "20", "degree", "150000", "Bengaluru Urban", "yes"])
        self.assertEqual(s.state, "done")
        self.assertEqual(s.form_id, "scholarship")
        self.assertTrue(s.result["eligible"])
        self.assertIn("SSP", out)

    def test_gas_booking_flow(self):
        s, out = run(self.dm, "en", ["I need cylinder gas booking", "Suresh Kumar", "32", "refill", "Mysuru", "yes"])
        self.assertEqual(s.state, "done")
        self.assertEqual(s.form_id, "gas_booking")
        self.assertTrue(s.result["eligible"])

    def test_aadhaar_card_flow(self):
        # Matches "other card" as requested
        s, out = run(self.dm, "en", ["I need help with other card", "Pooja", "25", "update details", "Dharwad", "yes"])
        self.assertEqual(s.state, "done")
        self.assertEqual(s.form_id, "aadhaar_card")
        self.assertTrue(s.result["eligible"])

    def test_farmer_scheme_flow(self):
        s, out = run(self.dm, "en", ["I am a farmer", "Basavaraj", "45", "5 acres", "Kharif Paddy", "Ballari", "yes"])
        self.assertEqual(s.state, "done")
        self.assertEqual(s.form_id, "farmer_scheme")
        self.assertEqual(s.answers["land_acres"], 5)
        self.assertEqual(s.answers["crop_season"], "Kharif Paddy")
        self.assertTrue(s.result["eligible"])
        self.assertIn("FRUITS", out)

    def test_correction(self):
        s, _ = run(self.dm, "en", ["pension", "Sita", "70", "female", "20000", "yes", "Ballari"])
        self.assertEqual(s.state, "confirm")
        self.dm.handle(s, "change age"); self.assertEqual(s.state, "correct")
        self.dm.handle(s, "58"); self.assertEqual(s.answers["age"], 58); self.assertEqual(s.state, "confirm")
        self.dm.handle(s, "yes"); self.assertFalse(s.result["eligible"])
    def test_low_confidence_reask_and_human_flag(self):
        s, _ = run(self.dm, "en", ["pension", "Sita"])
        out = self.dm.handle(s, "mumble"); self.assertIn("did not catch", out)
        out = self.dm.handle(s, "blah"); self.assertTrue(s.needs_human); self.assertEqual(s.state, "collect")
    def test_unroutable(self):
        s, out = run(self.dm, "en", ["what is the weather"]); self.assertEqual(s.state, "route")

class PDF(unittest.TestCase):
    def test_pdf(self):
        dm = DialogueManager()
        s, _ = run(dm, "en", ["pension", "Sita", "70", "female", "20000", "yes", "Ballari", "yes"])
        pdf = build_draft_pdf(dm.forms[s.form_id], s.answers, s.result, "en")
        out_path = pathlib.Path(__file__).resolve().parent.parent / "outputs" / "sample_draft.pdf"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        self.assertTrue(pdf.startswith(b"%PDF")); out_path.write_bytes(pdf)
        from pypdf import PdfReader; import io
        txt = PdfReader(io.BytesIO(pdf)).pages[0].extract_text(); self.assertIn("DRAFT", txt); self.assertIn("Sita", txt)

if __name__ == "__main__": unittest.main()
