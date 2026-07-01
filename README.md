# 🌍 Hinglish NLP Translator & NER Engine

**Python Version:** 3.9+
**Flask:** 3.x
**spaCy:** 3.x
**License:** MIT

Hinglish NLP Translator & NER Engine is a full-stack web application that translates **Hinglish text** (Hindi written in Roman/Latin script) into standard English and then performs **Named Entity Recognition (NER)** using Natural Language Processing.

Example input:

```text id="n2ubc0"
Mera naam Rahul hai aur main Delhi me rehta hoon
```

Translated output:

```text id="c6gb6r"
My name is Rahul and I live in Delhi.
```

The application detects and classifies entities such as:

* **PERSON** → Names of people
* **GPE** → Locations (cities, countries, states)
* **ORG** → Organizations or companies
* **DATE** → Dates and time references

---

## ✨ Features

### 🔄 Hinglish Auto-Translation

Uses **googletrans** to convert conversational Hinglish into clean English.

### 🧠 Named Entity Recognition (NER)

Uses **spaCy NLP pipeline** to identify meaningful entities from translated text.

### ⚙️ Automatic Model Loader

Automatically checks and downloads the required **spaCy model (`en_core_web_sm`)** during first execution if missing.

### 🎨 Interactive Glassmorphic UI

* Animated starry background
* Live processing pipeline
* Entity highlighting by category
* Hover tooltips with NLP explanations
* Quick sample inputs

### 🛡️ Fallback NLP Engine

If spaCy model download fails due to network restrictions, the application switches to a **regex-based fallback NER engine**.

---

## 🗺️ System Flow

```text id="jdzm4g"
User Input (Hinglish)
        ↓
Hinglish Translation
        ↓
English Text
        ↓
NER Processing (spaCy / Fallback Engine)
        ↓
Entity Visualization
```

---

## 📁 Project Structure

```bash id="5j6y5u"
project/
├── app.py             # Flask backend with translation + NLP pipeline
├── index.html         # Frontend UI
├── requirements.txt   # Project dependencies
├── steps.txt          # Setup guide
└── .gitignore         # Ignore virtual environment and cache files
```

---

## 🛠️ Installation & Setup

### 1. Create Virtual Environment

#### Windows

```bash id="6a1z40"
python -m venv .venv
.venv\Scripts\activate
```

#### macOS/Linux

```bash id="upjlwm"
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install Dependencies

```bash id="1t0hvb"
pip install -r requirements.txt
```

---

## 🏃 Running the Application

Start the Flask server:

```bash id="mb8x7q"
python app.py
```

On first launch, the application may automatically download the spaCy model (**~12 MB**). Please ensure internet access is available.

Open your browser and visit:

```text id="rfy9m5"
http://localhost:5000
```

---

## 🔌 API Documentation

### Process Text

**Endpoint:** `/process`
**Method:** `POST`
**Content-Type:** `application/json`

### Request Payload

```json id="p2gfh0"
{
  "text": "Microsoft Hyderabad me naya center khol raha hai October me."
}
```

### Success Response (200 OK)

```json id="hizfgj"
{
  "original": "Microsoft Hyderabad me naya center khol raha hai October me.",
  "translated": "Microsoft is opening a new center in Hyderabad in October.",
  "entities": [
    {
      "text": "Microsoft",
      "label": "ORG",
      "start": 0,
      "end": 9
    },
    {
      "text": "Hyderabad",
      "label": "GPE",
      "start": 32,
      "end": 41
    },
    {
      "text": "October",
      "label": "DATE",
      "start": 45,
      "end": 52
    }
  ]
}
```

---

## 🛠 Tech Stack

* Python
* Flask
* spaCy
* googletrans
* HTML
* CSS
* JavaScript

---

## 🌟 Key Highlights

✅ Hinglish to English translation
✅ NLP-based entity extraction
✅ Automatic model download
✅ Regex fallback engine
✅ Interactive frontend
✅ API support

---

## 📄 License

This project is licensed under the **MIT License**.
