# ── Python 3.13+ Compatibility Mock for 'cgi' ────────────────────────────────
import sys
try:
    import cgi
except ImportError:
    import types
    import email.message
    cgi_mock = types.ModuleType("cgi")
    
    def parse_header(line):
        msg = email.message.Message()
        msg['content-type'] = line
        params = {}
        for k, v in msg.get_params(failobj=[]):
            if v:
                params[k] = v
        return msg.get_content_type(), params
        
    cgi_mock.parse_header = parse_header
    sys.modules["cgi"] = cgi_mock
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import subprocess
import re
app = Flask(__name__, static_folder=".")
CORS(app)
# ── Fallback NLP NER Engine (Regex & Rule-Based) ──────────────────────────────
def fallback_ner(text):
    print("Running rule-based Fallback NER Engine...")
    entities = []
    used_ranges = []
    
    # 1. Match Dates
    date_patterns = [
        r'\b\d{1,2}\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4}\b',
        r'\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4}\b',
        r'\b\d{4}s\b', # e.g. 1970s
        r'\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\b',
        r'\b(?:yesterday|today|tomorrow|Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)\b'
    ]
    
    for pattern in date_patterns:
        for match in re.finditer(pattern, text, re.IGNORECASE):
            start, end = match.span()
            if any(s < end and start < e for s, e in used_ranges):
                continue
            entities.append({
                "text": match.group(),
                "label": "DATE",
                "start": start,
                "end": end,
                "explanation": "Absolute or relative dates or periods (Fallback Engine)"
            })
            used_ranges.append((start, end))
    # Vocabulary dictionaries for GPE (Geopolitical Entity) and ORG (Organization)
    gpe_words = {"delhi", "mumbai", "hyderabad", "cupertino", "allahabad", "india", "usa", "london", "new york"}
    org_words = {"microsoft", "google", "apple", "facebook", "amazon", "ibm", "corporation", "inc", "co"}
    # 2. Match exact vocabulary hits for GPE & ORG
    word_pattern = r'\b[A-Za-z0-9\.\-]+\b'
    for match in re.finditer(word_pattern, text):
        word = match.group()
        word_lower = word.lower().rstrip('.')
        start, end = match.span()
        if any(s < end and start < e for s, e in used_ranges):
            continue
            
        if word_lower in gpe_words:
            entities.append({
                "text": word,
                "label": "GPE",
                "start": start,
                "end": end,
                "explanation": "Countries, cities, states (Fallback Engine)"
            })
            used_ranges.append((start, end))
        elif word_lower in org_words:
            entities.append({
                "text": word,
                "label": "ORG",
                "start": start,
                "end": end,
                "explanation": "Companies, agencies, institutions, etc. (Fallback Engine)"
            })
            used_ranges.append((start, end))
    # 3. Match Capitalized Name Sequences (PERSON)
    capitalized_sequence_pattern = r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b'
    for match in re.finditer(capitalized_sequence_pattern, text):
        name = match.group()
        start, end = match.span()
        if any(s < end and start < e for s, e in used_ranges):
            continue
            
        name_lower = name.lower()
        # Skip if it contains known locations or organizations
        if any(w in name_lower for w in gpe_words) or any(w in name_lower for w in org_words):
            continue
            
        # Filter out common starting words that are not names
        if start == 0 and name in {"My", "I", "He", "She", "They", "We", "The", "A", "An", "This", "That", "Mera"}:
            continue
            
        entities.append({
            "text": name,
            "label": "PERSON",
            "start": start,
            "end": end,
            "explanation": "People, including fictional (Fallback Engine)"
        })
        used_ranges.append((start, end))
    # Sort entities by start index
    entities.sort(key=lambda x: x["start"])
    return entities
# ── Load or Download spaCy model ─────────────────────────────────────────────
nlp = None
fallback_mode = False
def get_nlp_model():
    global nlp, fallback_mode
    if nlp is not None:
        return nlp, fallback_mode
    
    model_name = "en_core_web_sm"
    try:
        import spacy
        print(f"Loading spaCy model: {model_name}...")
        nlp = spacy.load(model_name)
        fallback_mode = False
    except OSError:
        print(f"spaCy model '{model_name}' not found. Attempting to download...")
        try:
            # Try standard download
            subprocess.run([sys.executable, "-m", "spacy", "download", model_name], check=True)
            import spacy
            nlp = spacy.load(model_name)
            fallback_mode = False
        except Exception as e:
            print(f"\n[!] Network blocked connection to raw.githubusercontent.com.")
            print(f"    Switching to rule-based fallback NLP Engine for NER.")
            print(f"    To manually install the spaCy model, run this command in your terminal:")
            print(f"    pip install https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.7.1/en_core_web_sm-3.7.1-py3-none-any.whl\n")
            fallback_mode = True
    return nlp, fallback_mode
# ── Route to serve UI ────────────────────────────────────────────────────────
@app.route("/")
def index():
    return send_from_directory(".", "index.html")
# ── POST /process endpoint ──────────────────────────────────────────────────
@app.route("/process", methods=["POST"])
def process_text():
    data = request.get_json() or {}
    hinglish_text = data.get("text", "").strip()
    if not hinglish_text:
        return jsonify({"error": "Please enter some text in Hinglish."}), 400
    try:
        # 1. Translate Hinglish to English using googletrans
        from googletrans import Translator
        translator = Translator()
        
        print(f"Translating: '{hinglish_text}'")
        translation = translator.translate(hinglish_text, dest='en')
        english_text = translation.text
        
        if not english_text:
            return jsonify({"error": "Translation failed. The returned text was empty."}), 500
        # 2. Extract Named Entities
        nlp_model, is_fallback = get_nlp_model()
        
        if is_fallback or nlp_model is None:
            entities = fallback_ner(english_text)
        else:
            doc = nlp_model(english_text)
            entities = []
            import spacy
            for ent in doc.ents:
                entities.append({
                    "text": ent.text,
                    "label": ent.label_,
                    "start": ent.start_char,
                    "end": ent.end_char,
                    "explanation": spacy.explain(ent.label_) or "Custom Entity Type"
                })
        return jsonify({
            "original": hinglish_text,
            "translated": english_text,
            "entities": entities,
            "engine": "Fallback NLP (Regex)" if (is_fallback or nlp_model is None) else "spaCy en_core_web_sm"
        })
    except Exception as e:
        print(f"Error in processing pipeline: {e}")
        return jsonify({"error": f"Failed to process request: {str(e)}"}), 500
if __name__ == "__main__":
    # Initialize spaCy model or fallback on startup
    get_nlp_model()
        
    print("🌍 Hinglish NER app running at http://localhost:5000")
    app.run(host="0.0.0.0", port=5000, debug=False)
