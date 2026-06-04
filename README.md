# 🧠 MELO - AI Mental Health Support Chatbot

> An AI-powered mental wellness companion designed to provide emotional support, mood tracking, sentiment analysis, and empathetic conversations using Generative AI.

---

## 📌 Overview

MELO is an intelligent mental health chatbot that creates a safe and supportive environment where users can express their feelings, receive emotional support, and track their mental well-being.

The project combines Artificial Intelligence, Natural Language Processing, Sentiment Analysis, Voice Interaction, and Retrieval-Augmented Generation (RAG) to provide personalized and context-aware responses.

---

## ✨ Features

### 💬 AI-Powered Conversations
- Human-like supportive responses using Gemini AI
- Context-aware and empathetic interactions
- Emotional support and encouragement

### 😊 Mood Tracking
- Daily emotional check-ins
- Mood intensity tracking
- Emotional trend monitoring

### 🧠 Sentiment Analysis
- Detects emotional tone from user messages
- Classifies emotions and moods

### 🎤 Voice Support
- Voice input support
- AI-generated voice responses

### 🔍 RAG-Based Knowledge Retrieval
- ChromaDB-powered document retrieval
- Context-enhanced responses using mental health resources

### 🔐 Secure Authentication
- Firebase OTP-based login
- Secure user access

### 📊 Admin Dashboard
- View anonymous emotional trends
- Mood analytics and insights

### 🎨 Interactive UI
- Streamlit-based interface
- User-friendly and responsive design

---

## 🏗️ Tech Stack

| Category | Technology |
|-----------|------------|
| Frontend | Streamlit |
| Backend | Python |
| Generative AI | Gemini AI |
| Database | Firebase |
| Vector Database | ChromaDB |
| NLP | TextBlob, Transformers |
| Authentication | Firebase OTP |
| Speech Processing | SpeechRecognition, gTTS |
| Frameworks | LangChain |

---

## 📂 Project Structure

```text
MELO/
│
├── app.py
├── admin_app.py
├── ingest.py
├── data_vectorisation.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── assets/
├── dataset/
├── chroma_db/
└── temp/
```

---

## ⚙️ Installation

### Clone the Repository

```bash
git clone https://github.com/Meenu55/MELO---Mental-health-chatbot.git
cd MELO---Mental-health-chatbot
```

### Create a Virtual Environment

#### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

#### Linux / Mac

```bash
python3 -m venv venv
source venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 🔑 Environment Variables

Create a `.env` file in the root directory.

```env
GEMINI_API_KEY=your_gemini_api_key
FIREBASE_API_KEY=your_firebase_api_key
FIREBASE_PROJECT_ID=your_project_id
```

---

## ▶️ Running the Application

### Start the Chatbot

```bash
streamlit run app.py
```

### Start the Admin Dashboard

```bash
streamlit run admin_app.py
```

---

## 🧠 System Workflow

```text
User Input
    ↓
Sentiment Analysis
    ↓
Emotion Detection
    ↓
RAG Retrieval (ChromaDB)
    ↓
Gemini AI Response Generation
    ↓
Supportive Response
```

---


## 🔒 Privacy & Ethics

MELO follows a privacy-first approach:

- Secure authentication
- Anonymous interaction support
- Ethical AI usage
- Mental health awareness focused

> **Disclaimer:**  
> MELO is not a replacement for professional mental health services, therapy, or medical advice.

---

## 🚀 Future Enhancements

- Multi-language support
- Mobile application
- Advanced emotion detection
- Personalized wellness plans
- AI-powered mental health insights
- Community support features

---


