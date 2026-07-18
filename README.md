# 🛡️ AI Privacy Middleware

> A privacy-first middleware for Large Language Models (LLMs) that detects and redacts Personally Identifiable Information (PII), protects against prompt injection attacks, and ensures secure AI interactions.

---

## 🚀 Overview

AI Privacy Middleware is a backend security layer built using **FastAPI** that safeguards AI applications by filtering sensitive information before it reaches the Large Language Model (LLM).

The middleware automatically:

- 🔒 Detects Personally Identifiable Information (PII)
- ✂️ Redacts sensitive user data
- 🛡️ Prevents Prompt Injection attacks
- 🤖 Sends only safe prompts to the AI model
- ⚡ Returns secure responses to users

---

## ✨ Features

- ✅ PII Detection
- ✅ Automatic PII Redaction
- ✅ Prompt Injection Protection
- ✅ Secure REST APIs
- ✅ FastAPI Middleware
- ✅ AI Request Validation
- ✅ Scalable Backend Architecture

---

## 🏗️ Tech Stack

| Category | Technologies |
|----------|--------------|
| Language | Python |
| Framework | FastAPI |
| AI | CrewAI, Groq API |
| API | REST API |
| Version Control | Git, GitHub |

---

## 📂 Project Structure

```
AI-Privacy-Middleware/
│
├── app.py
├── middleware/
├── utils/
├── models/
├── requirements.txt
├── README.md
└── screenshots/
```

---

## ⚙️ Workflow

```
User Prompt
      │
      ▼
FastAPI Middleware
      │
      ▼
PII Detection
      │
      ▼
PII Redaction
      │
      ▼
Prompt Injection Detection
      │
      ▼
Secure Prompt
      │
      ▼
Groq LLM
      │
      ▼
Safe Response
```

---

## 🔍 How It Works

1. User submits a prompt.
2. Middleware scans the prompt for sensitive information.
3. Personally Identifiable Information (PII) is detected.
4. Sensitive information is automatically redacted.
5. Prompt injection attempts are identified and blocked.
6. Safe prompt is forwarded to the AI model.
7. Secure response is returned to the user.

---

## 💻 Installation

Clone the repository

```bash
git clone https://github.com/nikhitha2807/AI-Privacy-Middleware.git
```

Navigate to the project

```bash
cd AI-Privacy-Middleware
```

Install dependencies

```bash
pip install -r requirements.txt
```

Run the application

```bash
uvicorn app:app --reload
```

---

## 📸 Screenshots

> Add screenshots of your application inside the **screenshots** folder.

Example:

```
screenshots/
├── Home.png
├── API.png
├── Redaction.png
└── Output.png
```

---

## 📈 Future Enhancements

- 🔐 User Authentication
- 🌐 Multi-LLM Support
- 📊 Analytics Dashboard
- 📁 Audit Logs
- 🤖 RAG Integration
- ☁️ Cloud Deployment

---

## 👩‍💻 Author

**Athem Nikhitha**

- GitHub: https://github.com/nikhitha2807
- LinkedIn: https://www.linkedin.com/in/nikhitha-athem-bb982a29b

---

## ⭐ If you found this project useful, consider giving it a Star!
