# 🛡️ AI Privacy Middleware

<div align="center">

**Enterprise-grade PII detection and sanitization for AI applications**

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.28%2B-red.svg)](https://streamlit.io/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104%2B-teal.svg)](https://fastapi.tiangolo.com/)

[Features](#-features) • [Architecture](#-architecture) • [Installation](#-installation) • [Usage](#-usage) • [API](#-api-endpoints) • [Screenshots](#-screenshots)

</div>

---

## 📋 Overview

AI Privacy Middleware is a comprehensive privacy protection system that sits between user inputs and AI services, ensuring that Personally Identifiable Information (PII) and sensitive data are detected, sanitized, and protected before being processed by AI models. Built with Microsoft Presidio, CrewAI, and modern Python frameworks, it provides military-grade data privacy for enterprise AI applications.

## 🎯 Problem Statement

As organizations increasingly integrate AI services into their workflows, the risk of exposing sensitive data to third-party AI providers grows significantly. Common challenges include:

- **Data Privacy Compliance**: GDPR, CCPA, HIPAA requirements for PII protection
- **Prompt Injection Attacks**: Malicious attempts to extract sensitive information
- **API Key Leakage**: Accidental exposure of credentials in prompts
- **Audit Trail Requirements**: Need for comprehensive logging and compliance reporting

AI Privacy Middleware addresses these challenges by providing a robust, configurable, and auditable privacy protection layer.

## ✨ Features

### 🔍 Advanced PII Detection
- **12+ Entity Types**: Email, Phone, Credit Card, API Keys, Tokens, Account IDs, SSN, Aadhaar, Government IDs, Crypto Keys, and more
- **Microsoft Presidio Integration**: Industry-standard NLP-based PII recognition
- **Custom Regex Patterns**: Extensible pattern matching for specific use cases
- **Multi-language Support**: Detects PII across multiple languages and formats

### 🛡️ Flexible Sanitization Modes
- **Strict Mode**: Complete replacement with `[REDACTED]` tags
- **Mask Mode**: Partial masking (e.g., `j***@email.com`, `555--4567`)
- **Synthetic Mode**: Realistic fake data generation using Faker

### 🤖 AI Integration
- **Multi-Provider Support**: Groq (Llama-3), OpenAI (GPT), LiteLLM
- **Safety Scoring**: 0-100 safety score with risk assessment
- **Intelligent Gateway**: Only safe data (score ≥70) reaches AI services
-**Secure Chat**: Real-time AI interaction with privacy protection

### 📊 Monitoring & Audit
- **Comprehensive Logging**: JSONL-based audit trail for all operations
- **Safety Score Dashboard**: Real-time visualization with Plotly
- **Execution Logs**: Session-based activity tracking
- **Compliance Reporting**: Detailed reports for regulatory requirements

### 🚀 Multiple Interfaces
- **Streamlit Dashboard**: Interactive web interface for privacy operations
- **FastAPI Proxy**: RESTful API for programmatic access
- **CrewAI Integration**: Multi-agent system for automated testing
- **SDK Wrapper**: Easy integration into existing applications

## 🏗️ Architecture

```mermaid
graph TD
    A[User Input] --> B[Privacy Shield]
    B --> C{PII Detection}
    C -->|PII Found| D[Sanitization]
    C -->|No PII| E[Safety Scoring]
    D --> E
    E --> F{Score ≥ 70?}
    F -->|Yes| G[AI Service]
    F -->|No| H[Block & Log]
    G --> I[Response]
    I --> J[Audit Log]
    H --> J
```

### System Components

```
┌─────────────────────────────────────────────────────────────────┐
│                     User Interface Layer                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐   │
│  │   Dashboard  │  │  API Proxy   │  │   CrewAI Interface   │   │
│  │  (Streamlit) │  │   (FastAPI)  │  │      (CLI)           │   │
│  └──────────────┘  └──────────────┘  └──────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                  Privacy Shield Layer                            │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │           PrivacyShield (PII Detection & Sanitization)     │  │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────────┐  │  │
│  │  │ Presidio    │  │ Custom      │  │ Safety Scoring  │  │  │
│  │  │ Analyzer    │  │ Regex       │  │ Engine          │  │  │
│  │  └─────────────┘  └─────────────┘  └─────────────────┘  │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                   AI Integration Layer                           │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐   │
│  │   Groq AI    │  │   OpenAI     │  │   LiteLLM            │   │
│  │   (Llama-3)  │  │   (GPT)      │  │   (Multi-provider)   │   │
│  └──────────────┘  └──────────────┘  └──────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

## 🔄 Project Workflow

1. **Input Processing**: User submits text through Dashboard, API, or CLI
2. **PII Detection**: Privacy Shield scans for 12+ entity types using Presidio
3. **Sanitization**: Detected PII is redacted based on selected mode (strict/mask/synthetic)
4. **Safety Scoring**: System calculates safety score (0-100) based on residual risk
5. **Gateway Decision**: Only scores ≥70 proceed to AI services
6. **AI Processing**: Sanitized text is sent to configured AI provider
7. **Response & Logging**: AI response is returned and logged to audit trail

## 📁 Folder Structure
=======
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
>>>>>>> 651af019cc0871072d22b302d257f320fb9e0d4c

```
AI-Privacy-Middleware/
│
<<<<<<< HEAD
├── README.md                    # This file
├── LICENSE                      # MIT License
├── requirements.txt             # Python dependencies
├── pyproject.toml              # Project configuration
├── .gitignore                  # Git ignore rules
├── .env.example               # Environment variables template
│
├── src/                        # Source code
│   └── hackkk/
│       ├── __init__.py
│       ├── main.py            # CLI entry point
│       ├── agents.py          # CrewAI agents
│       ├── crew.py            # Crew configuration
│       ├── safety_crew.py     # Safety pipeline
│       ├── config/            # Agent and task configs
│       │   ├── agents.yaml
│       │   └── tasks.yaml
│       └── tools/             # Custom tools
│           ├── privacy_shield.py
│           └── custom_tool.py
│
├── knowledge/                  # Knowledge base
│   └── user_preference.txt
│
├── tests/                     # Test suite
│   ├── test_api_proxy.py
│   ├── test_dashboard.py
│   └── ...
│
├── screenshots/               # Documentation screenshots
│   ├── dashboard.png
│   ├── api_request.png
│   ├── pii_redaction.png
│   └── prompt_injection.png
│
├── docs/                      # Documentation
│   └── architecture.md       # Detailed architecture docs
│
├── api_proxy.py              # FastAPI proxy server
└── dashboard.py              # Streamlit dashboard
```

## 🛠️ Tech Stack

| Component | Technology | Purpose |
|-----------|------------|---------|
| **PII Detection** | Microsoft Presidio | NLP-based entity recognition |
| **AI Framework** | CrewAI | Multi-agent orchestration |
| **Web Dashboard** | Streamlit | Interactive UI |
| **API Server** | FastAPI | RESTful API |
| **AI Providers** | Groq, OpenAI, LiteLLM | AI model integration |
| **Data Generation** | Faker | Synthetic data creation |
| **Visualization** | Plotly | Safety score charts |
| **Data Processing** | Pandas | Data manipulation |
| **Validation** | Pydantic | Data validation |

## 📦 Installation

### Prerequisites
- Python 3.10 or higher
- pip or uv package manager

### Step 1: Clone the Repository

```bash
git clone https://github.com/nikhitha2807/AI-privacy-middleware.git
cd AI-privacy-middleware
```

### Step 2: Create Virtual Environment

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### Step 3: Install Dependencies
=======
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
>>>>>>> 651af019cc0871072d22b302d257f320fb9e0d4c

```bash
pip install -r requirements.txt
```

<<<<<<< HEAD
Or using uv:

```bash
pip install uv
uv pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

```bash
cp .env.example .env
```

Edit `.env` and add your API keys:

```bash
# Groq API Key (recommended)
GROQ_API_KEY=g-your-groq-api-key-here

# OpenAI API Key (alternative)
OPENAI_API_KEY=sk-your-openai-api-key-here

# CrewAI Configuration
CREWAI_TELEMETRY_ENABLED=false
```

## 🚀 Usage

### 1. Streamlit Dashboard

Launch the interactive web interface:

```bash
streamlit run dashboard.py
```

The dashboard provides:
- Real-time PII detection visualization
- Safety score gauge (0-100)
- Secure chat integration with Groq AI
- Execution logs and audit trail
- Configurable detection rules

### 2. FastAPI Proxy

Start the REST API server:

```bash
uvicorn api_proxy:app --reload --host 0.0.0.0 --port 8000
```

API documentation available at: `http://localhost:8000/docs`

### 3. CrewAI CLI

Run the PII testing crew:

```bash
python -m hackkk.main
```

Or using the installed script:

```bash
ai-privacy-middleware
```

### 4. Python SDK

```python
from api_proxy import MiddlewareClient

# Initialize client
client = MiddlewareClient(
    base_url="http://localhost:8000",
    auth_token="Bearer pii-middleware-token-2024"
)

# Sanitize text
result = client.sanitize(
    text="Contact john@example.com or call 555-123-4567",
    mode="strict"
)

print(result['redacted_text'])
# Output: "Contact [REDACTED] or call [REDACTED]"
```

## 🔌 API Endpoints

### POST /sanitize

Sanitize text containing PII.

**Request:**
```json
{
  "text": "Contact john@example.com or call 555-123-4567",
  "mode": "strict",
  "entities": ["EMAIL", "PHONE"]
}
```

**Response:**
```json
{
  "redacted_text": "Contact [REDACTED] or call [REDACTED]",
  "log_entry": {
    "entities": [
      {"type": "EMAIL", "value": "john@example.com"},
      {"type": "PHONE", "value": "555-123-4567"}
    ]
  },
  "request_id": "uuid-1234-5678",
  "timestamp": "2024-01-01T00:00:00"
}
```

### POST /proxy_ai

Proxy text to AI service with PII sanitization.

**Request:**
```json
{
  "text": "Email support@company.com about account acct_456xyz",
  "target_ai_url": "https://api.groq.com/openai/v1/chat/completions",
  "mode": "mask"
}
```

**Response:**
```json
{
  "original_text": "Email support@company.com about account acct_456xyz",
  "sanitized_text": "Email s******@company.com about account a******xyz",
  "ai_response": {
    "status": "success",
    "data": "AI response based on sanitized text"
  },
  "request_id": "uuid-1234-5678",
  "timestamp": "2024-01-01T00:00:00"
}
```

### GET /health

Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "service": "PII Middleware API Proxy",
  "timestamp": "2024-01-01T00:00:00",
  "version": "1.0.0"
}
```

## 📸 Screenshots

### Dashboard Interface
![Dashboard](screenshots/dashboard.png)

### API Request Flow
![API Request](screenshots/api_request.png)

### PII Redaction Example
![PII Redaction](screenshots/pii_redaction.png)

### Prompt Injection Protection
![Prompt Injection](screenshots/prompt_injection.png)

## 🔮 Future Enhancements

- [ ] Machine Learning-based PII detection models
- [ ] Real-time streaming with Kafka integration
- [ ] Multi-tenant architecture with tenant isolation
- [ ] Advanced analytics and trend reporting
- [ ] Edge deployment support
- [ ] Custom entity type training
- [ ] Webhook notifications for security events
- [ ] Role-based access control (RBAC)
- [ ] Integration with SIEM systems
- [ ] Mobile SDK for native applications

## 👤 Author Information

**Nikhitha**

- GitHub: [@nikhitha2807](https://github.com/nikhitha2807)
- Project: AI Privacy Middleware
- License: MIT

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🔗 GitHub Repository

[https://github.com/nikhitha2807/AI-privacy-middleware](https://github.com/nikhitha2807/AI-privacy-middleware)

## 🙏 Acknowledgments

- [Microsoft Presidio](https://github.com/microsoft/presidio) for PII detection
- [CrewAI](https://github.com/joaomdmoura/crewAI) for multi-agent framework
- [Groq](https://groq.com/) for fast AI inference
- [Streamlit](https://streamlit.io/) for the web framework

---

<div align="center">

**Built with ❤️ for secure AI applications**

[⬆ Back to Top](#-ai-privacy-middleware)

</div>
