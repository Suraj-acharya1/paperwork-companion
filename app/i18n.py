"""Field questions and UI strings. Languages: en, hi (Hindi), kn (Kannada), te (Telugu).
NOTE: non-English strings are first drafts - have a native speaker review them before user testing."""

LANGS = ["en", "hi", "kn", "te"]
LANG_NAMES = {"en": "English", "hi": "हिन्दी", "kn": "ಕನ್ನಡ", "te": "తెలుగు"}

FIELDS = {
    "applicant_name": {
        "type": "text",
        "label": {"en": "Name", "hi": "नाम", "kn": "ಹೆಸರು", "te": "పేరు"},
        "question": {"en": "What is the applicant's full name?",
                     "hi": "आवेदक का पूरा नाम क्या है?",
                     "kn": "ಅರ್ಜಿದಾರರ ಪೂರ್ಣ ಹೆಸರು ಏನು?",
                     "te": "దరఖాస్తుదారు పూర్తి పేరు ఏమిటి?"}},
    "age": {
        "type": "int", "min": 0, "max": 120,
        "label": {"en": "Age", "hi": "उम्र", "kn": "ವಯಸ್ಸು", "te": "వయస్సు"},
        "question": {"en": "How old is the applicant?",
                     "hi": "आवेदक की उम्र कितनी है?",
                     "kn": "ಅರ್ಜಿದಾರರ ವಯಸ್ಸು ಎಷ್ಟು?",
                     "te": "దరఖాస్తుదారు వయస్సు ఎంత?"}},
    "gender": {
        "type": "choice", "choices": ["male", "female", "other"],
        "label": {"en": "Gender", "hi": "लिंग", "kn": "ಲಿಂಗ", "te": "లింగం"},
        "question": {"en": "Is the applicant male or female?",
                     "hi": "आवेदक पुरुष है या महिला?",
                     "kn": "ಅರ್ಜಿದಾರರು ಪುರುಷರೋ ಮಹಿಳೆಯೋ?",
                     "te": "దరఖాస్తుదారు పురుషుడా లేక స్త్రీనా?"}},
    "household_size": {
        "type": "int", "min": 1, "max": 30,
        "label": {"en": "Household size", "hi": "परिवार के सदस्य", "kn": "ಕುಟುಂಬದ ಸದಸ್ಯರು", "te": "కుటుంబ సభ్యులు"},
        "question": {"en": "How many people live in your household?",
                     "hi": "आपके परिवार में कितने लोग रहते हैं?",
                     "kn": "ನಿಮ್ಮ ಕುಟುಂಬದಲ್ಲಿ ಎಷ್ಟು ಜನ ಇದ್ದಾರೆ?",
                     "te": "మీ కుటుంబంలో ఎంత మంది ఉన్నారు?"}},
    "annual_income": {
        "type": "int", "min": 0, "max": 100000000,
        "label": {"en": "Annual family income (Rs)", "hi": "वार्षिक पारिवारिक आय (रु.)", "kn": "ವಾರ್ಷಿಕ ಕುಟುಂಬ ಆದಾಯ (ರೂ.)", "te": "వార్షిక కుటుంబ ఆదాయం (రూ.)"},
        "question": {"en": "What is your family's total income in a year, in rupees?",
                     "hi": "आपके परिवार की सालाना कुल आमदनी कितने रुपये है?",
                     "kn": "ನಿಮ್ಮ ಕುಟುಂಬದ ವಾರ್ಷಿಕ ಒಟ್ಟು ಆದಾಯ ಎಷ್ಟು ರೂಪಾಯಿ?",
                     "te": "మీ కుటుంబం ఏడాది మొత్తం ఆదాయం ఎన్ని రూపాయలు?"}},
    "district": {
        "type": "text",
        "label": {"en": "District", "hi": "जिला", "kn": "ಜಿಲ್ಲೆ", "te": "జిల్లా"},
        "question": {"en": "Which district do you live in?",
                     "hi": "आप किस जिले में रहते हैं?",
                     "kn": "ನೀವು ಯಾವ ಜಿಲ್ಲೆಯಲ್ಲಿ ವಾಸಿಸುತ್ತೀರಿ?",
                     "te": "మీరు ఏ జిల్లాలో నివసిస్తున్నారు?"}},
    "has_existing_ration_card": {
        "type": "bool",
        "label": {"en": "Already has a ration card", "hi": "पहले से राशन कार्ड है", "kn": "ಈಗಾಗಲೇ ಪಡಿತರ ಚೀಟಿ ಇದೆ", "te": "ఇప్పటికే రేషన్ కార్డు ఉంది"},
        "question": {"en": "Does your family already have a ration card? Say yes or no.",
                     "hi": "क्या आपके परिवार के पास पहले से राशन कार्ड है? हाँ या नहीं बोलें।",
                     "kn": "ನಿಮ್ಮ ಕುಟುಂಬದ ಬಳಿ ಈಗಾಗಲೇ ಪಡಿತರ ಚೀಟಿ ಇದೆಯೇ? ಹೌದು ಅಥವಾ ಇಲ್ಲ ಎನ್ನಿ.",
                     "te": "మీ కుటుంబానికి ఇప్పటికే రేషన్ కార్డు ఉందా? అవును లేదా కాదు అనండి."}},
    "is_bpl": {
        "type": "bool",
        "label": {"en": "Has BPL card", "hi": "बीपीएल कार्ड है", "kn": "ಬಿಪಿಎಲ್ ಕಾರ್ಡ್ ಇದೆ", "te": "బీపీఎల్ కార్డు ఉంది"},
        "question": {"en": "Does your family have a BPL (below poverty line) card? Say yes or no.",
                     "hi": "क्या आपके परिवार के पास बीपीएल (गरीबी रेखा से नीचे) कार्ड है? हाँ या नहीं बोलें।",
                     "kn": "ನಿಮ್ಮ ಕುಟುಂಬದ ಬಳಿ ಬಿಪಿಎಲ್ (ಬಡತನ ರೇಖೆಗಿಂತ ಕೆಳಗೆ) ಕಾರ್ಡ್ ಇದೆಯೇ? ಹೌದು ಅಥವಾ ಇಲ್ಲ ಎನ್ನಿ.",
                     "te": "మీ కుటుంబానికి బీపీఎల్ (దారిద్య్రరేఖ దిగువ) కార్డు ఉందా? అవును లేదా కాదు అనండి."}},
    "occupation": {
        "type": "text",
        "label": {"en": "Occupation", "hi": "व्यवसाय", "kn": "ಉದ್ಯೋಗ", "te": "వృత్తి"},
        "question": {"en": "What work do you do?",
                     "hi": "आप क्या काम करते हैं?",
                     "kn": "ನೀವು ಯಾವ ಕೆಲಸ ಮಾಡುತ್ತೀರಿ?",
                     "te": "మీరు ఏ పని చేస్తారు?"}},
    "purpose": {
        "type": "text",
        "label": {"en": "Purpose of certificate", "hi": "प्रमाणपत्र का उद्देश्य", "kn": "ಪ್ರಮಾಣಪತ್ರದ ಉದ್ದೇಶ", "te": "సర్టిఫికేట్ ఉద్దేశ్యం"},
        "question": {"en": "What do you need the certificate for? For example scholarship, job, or a scheme.",
                     "hi": "आपको यह प्रमाणपत्र किसलिए चाहिए? जैसे छात्रवृत्ति, नौकरी या कोई योजना।",
                     "kn": "ಈ ಪ್ರಮಾಣಪತ್ರ ಯಾವುದಕ್ಕಾಗಿ ಬೇಕು? ಉದಾಹರಣೆಗೆ ವಿದ್ಯಾರ್ಥಿವೇತನ, ಕೆಲಸ ಅಥವಾ ಯೋಜನೆ.",
                     "te": "ఈ సర్టిఫికేట్ దేనికి కావాలి? ఉదాహరణకు స్కాలర్‌షిప్, ఉద్యోగం లేదా పథకం."}},
}

UI = {
    "welcome": {"en": "Hello! Tell me what help you need. For example: ration card, old age pension, or income certificate.",
                "hi": "नमस्ते! बताइए आपको किस काम में मदद चाहिए। जैसे: राशन कार्ड, वृद्धावस्था पेंशन या आय प्रमाणपत्र।",
                "kn": "ನಮಸ್ಕಾರ! ನಿಮಗೆ ಯಾವ ಕೆಲಸಕ್ಕೆ ಸಹಾಯ ಬೇಕು ಹೇಳಿ. ಉದಾಹರಣೆಗೆ: ಪಡಿತರ ಚೀಟಿ, ವೃದ್ಧಾಪ್ಯ ವೇತನ ಅಥವಾ ಆದಾಯ ಪ್ರಮಾಣಪತ್ರ.",
                "te": "నమస్కారం! మీకు ఏ పనిలో సహాయం కావాలో చెప్పండి. ఉదాహరణకు: రేషన్ కార్డు, వృద్ధాప్య పెన్షన్ లేదా ఆదాయ ధృవీకరణ పత్రం."},
    "route_fail": {"en": "Sorry, I did not understand which form you need. Please say: ration card, pension, or income certificate.",
                   "hi": "माफ़ कीजिए, मैं समझ नहीं पाया कि आपको कौन सा फॉर्म चाहिए। कृपया बोलें: राशन कार्ड, पेंशन या आय प्रमाणपत्र।",
                   "kn": "ಕ್ಷಮಿಸಿ, ನಿಮಗೆ ಯಾವ ಫಾರ್ಮ್ ಬೇಕು ಎಂದು ಅರ್ಥವಾಗಲಿಲ್ಲ. ದಯವಿಟ್ಟು ಹೇಳಿ: ಪಡಿತರ ಚೀಟಿ, ಪಿಂಚಣಿ ಅಥವಾ ಆದಾಯ ಪ್ರಮಾಣಪತ್ರ.",
                   "te": "క్షమించండి, మీకు ఏ ఫారం కావాలో అర్థం కాలేదు. దయచేసి చెప్పండి: రేషన్ కార్డు, పెన్షన్ లేదా ఆదాయ ధృవీకరణ పత్రం."},
    "reask": {"en": "Sorry, I did not catch that. ", "hi": "माफ़ कीजिए, मैं समझ नहीं पाया। ",
              "kn": "ಕ್ಷಮಿಸಿ, ಅರ್ಥವಾಗಲಿಲ್ಲ. ", "te": "క్షమించండి, అర్థం కాలేదు. "},
    "got_it_form": {"en": "I will help you with: {form}. I will ask a few questions.",
                    "hi": "मैं आपकी मदद करूँगा: {form}। मैं कुछ सवाल पूछूँगा।",
                    "kn": "ನಾನು ಸಹಾಯ ಮಾಡುತ್ತೇನೆ: {form}. ಕೆಲವು ಪ್ರಶ್ನೆಗಳನ್ನು ಕೇಳುತ್ತೇನೆ.",
                    "te": "నేను సహాయం చేస్తాను: {form}. కొన్ని ప్రశ్నలు అడుగుతాను."},
    "confirm_intro": {"en": "Please check these details:", "hi": "कृपया ये जानकारी जाँच लें:",
                      "kn": "ದಯವಿಟ್ಟು ಈ ವಿವರಗಳನ್ನು ಪರಿಶೀಲಿಸಿ:", "te": "దయచేసి ఈ వివరాలను సరిచూడండి:"},
    "confirm_q": {"en": "Is everything correct? Say yes, or say which detail to change.",
                  "hi": "क्या सब सही है? हाँ बोलें, या बताएँ कौन सी जानकारी बदलनी है।",
                  "kn": "ಎಲ್ಲವೂ ಸರಿಯಾಗಿದೆಯೇ? ಹೌದು ಎನ್ನಿ, ಅಥವಾ ಯಾವ ವಿವರ ಬದಲಾಯಿಸಬೇಕು ಹೇಳಿ.",
                  "te": "అన్నీ సరిగ్గా ఉన్నాయా? అవును అనండి, లేదా ఏ వివరం మార్చాలో చెప్పండి."},
    "yes": {"en": "Yes", "hi": "हाँ", "kn": "ಹೌದು", "te": "అవును"},
    "no": {"en": "No", "hi": "नहीं", "kn": "ಇಲ್ಲ", "te": "కాదు"},
    "eligible": {"en": "Based on what you told me, you appear to be eligible.",
                 "hi": "आपकी बताई जानकारी के अनुसार, आप पात्र लगते हैं।",
                 "kn": "ನೀವು ಹೇಳಿದ ಮಾಹಿತಿಯ ಪ್ರಕಾರ, ನೀವು ಅರ್ಹರಂತೆ ಕಾಣುತ್ತೀರಿ.",
                 "te": "మీరు చెప్పిన వివరాల ప్రకారం, మీరు అర్హులుగా కనిపిస్తున్నారు."},
    "not_eligible": {"en": "Based on what you told me, you may not be eligible.",
                     "hi": "आपकी बताई जानकारी के अनुसार, आप पात्र नहीं हो सकते हैं।",
                     "kn": "ನೀವು ಹೇಳಿದ ಮಾಹಿತಿಯ ಪ್ರಕಾರ, ನೀವು ಅರ್ಹರಲ್ಲದಿರಬಹುದು.",
                     "te": "మీరు చెప్పిన వివరాల ప్రకారం, మీరు అర్హులు కాకపోవచ్చు."},
    "reasons": {"en": "Reasons:", "hi": "कारण:", "kn": "ಕಾರಣಗಳು:", "te": "కారణాలు:"},
    "checklist": {"en": "Documents to bring:", "hi": "साथ ले जाने वाले दस्तावेज़:",
                  "kn": "ತರಬೇಕಾದ ದಾಖಲೆಗಳು:", "te": "తీసుకురావాల్సిన పత్రాలు:"},
    "alternatives": {"en": "You could also look at:", "hi": "आप इन्हें भी देख सकते हैं:",
                     "kn": "ನೀವು ಇವುಗಳನ್ನೂ ನೋಡಬಹುದು:", "te": "మీరు వీటిని కూడా చూడవచ్చు:"},
    "disclaimer": {"en": "This is only a draft and has NOT been submitted. Please verify at the office or with a volunteer before submitting.",
                   "hi": "यह केवल एक मसौदा है और जमा नहीं किया गया है। जमा करने से पहले कार्यालय या स्वयंसेवक से जाँच लें।",
                   "kn": "ಇದು ಕೇವಲ ಕರಡು, ಸಲ್ಲಿಸಲಾಗಿಲ್ಲ. ಸಲ್ಲಿಸುವ ಮೊದಲು ಕಚೇರಿ ಅಥವಾ ಸ್ವಯಂಸೇವಕರ ಬಳಿ ಪರಿಶೀಲಿಸಿ.",
                   "te": "ఇది కేవలం ముసాయిదా, సమర్పించబడలేదు. సమర్పించే ముందు కార్యాలయంలో లేదా వాలంటీర్‌తో సరిచూసుకోండి."},
    "changed": {"en": "Updated.", "hi": "बदल दिया।", "kn": "ಬದಲಾಯಿಸಲಾಗಿದೆ.", "te": "మార్చబడింది."},
    "help_human": {"en": "If you need help, please ask a volunteer or visit the nearest office.",
                   "hi": "मदद चाहिए तो किसी स्वयंसेवक से पूछें या नज़दीकी कार्यालय जाएँ।",
                   "kn": "ಸಹಾಯ ಬೇಕಾದರೆ ಸ್ವಯಂಸೇವಕರನ್ನು ಕೇಳಿ ಅಥವಾ ಹತ್ತಿರದ ಕಚೇರಿಗೆ ಭೇಟಿ ನೀಡಿ.",
                   "te": "సహాయం కావాలంటే వాలంటీర్‌ను అడగండి లేదా సమీప కార్యాలయానికి వెళ్ళండి."},
}

def t(key, lang, **kw):
    s = UI[key].get(lang) or UI[key]["en"]
    return s.format(**kw) if kw else s
