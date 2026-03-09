# AI Privacy Middleware

A comprehensive FastAPI-based middleware solution for protecting AI applications with advanced privacy and security features.

## 🛡️ Features

- **PII Detection & Redaction**: Automatically identify and redact Personally Identifiable Information including:
  - Email addresses
  - Phone numbers
  - Social Security Numbers
  - Credit card numbers
  - API keys
  - IP addresses

- **Prompt Injection Protection**: Detect and prevent prompt injection attacks with pattern-based analysis

- **Secure Request Filtering**: Real-time processing of AI requests to ensure privacy compliance

- **Risk Assessment**: Multi-level risk classification (LOW, MEDIUM, HIGH, CRITICAL) for detected entities

- **Audit Logging**: Comprehensive logging for compliance and monitoring

## 🚀 Quick Start

### Prerequisites

- Python 3.10 or higher
- pip or uv package manager

### Installation

1. Clone the repository:
```bash
git clone https://github.com/nikhithaathem/ai-privacy-middleware.git
cd ai-privacy-middleware
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

### Running the Service

Start the FastAPI server:
```bash
python -m src.api.main
```

Or use uvicorn directly:
```bash
uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload
```

The API will be available at `http://localhost:8000`

## 📚 API Documentation

### Endpoints

#### `GET /`
Root endpoint - Service information

#### `GET /health`
Health check endpoint

#### `POST /process`
Process text for PII detection and redaction

**Request:**
```json
{
    "text": "Contact john@example.com or call (555) 123-4567",
    "options": {
        "redact_pii": true,
        "detect_injection": true
    }
}
```

**Response:**
```json
{
    "original_text": "Contact john@example.com or call (555) 123-4567",
    "redacted_text": "Contact @@@@@@@@@@@@@@@ or call ##########",
    "pii_entities": [
        {
            "type": "email",
            "text": "john@example.com",
            "risk_level": "medium",
            "confidence": 0.8
        }
    ],
    "injection_analysis": {
        "is_injection": false,
        "score": 0,
        "risk_level": "NONE"
    },
    "audit": {
        "timestamp": "2024-01-01T12:00:00",
        "pii_count": 2,
        "processed": true
    }
}
```

#### `POST /detect-pii`
Detect PII without redaction

#### `POST /detect-injection`
Detect prompt injection attempts

#### `GET /stats`
Get service statistics

## 🧪 Testing

Run the test suite:
```bash
python -m pytest tests/
```

Run with coverage:
```bash
python -m pytest tests/ --cov=src --cov-report=html
```

## 📁 Project Structure

```
ai-privacy-middleware/
├── src/
│   ├── api/
│   │   ├── __init__.py
│   │   └── main.py          # FastAPI application
│   ├── middleware/
│   │   ├── __init__.py
│   │   └── privacy.py       # Core privacy logic
│   └── __init__.py
├── tests/
│   ├── __init__.py
│   └── test_privacy.py      # Test suite
├── requirements.txt         # Python dependencies
├── .gitignore              # Git ignore file
└── README.md               # This file
```

## 🔧 Configuration

The middleware can be configured through environment variables or by modifying the core patterns in `src/middleware/privacy.py`:

- **PII Patterns**: Regex patterns for different PII types
- **Injection Patterns**: Patterns for detecting prompt injection attempts
- **Risk Levels**: Customizable risk assessment criteria

## 🛠️ Development

### Adding New PII Types

1. Add the regex pattern to `_setup_pii_patterns()` method
2. Update the `_assess_risk_level()` method if needed
3. Add corresponding tests

### Adding New Injection Patterns

1. Add patterns to `_setup_injection_patterns()` method
2. Update risk calculation logic if needed
3. Test with various injection attempts

## 📊 Use Cases

- **AI Chat Applications**: Filter user inputs before sending to LLMs
- **Data Processing Pipelines**: Ensure PII compliance in text processing
- **API Gateways**: Protect AI services from malicious inputs
- **Compliance Tools**: Meet GDPR, CCPA, and other privacy regulations

## 🔒 Security Considerations

- All processing is done in-memory with no persistent storage of sensitive data
- Configurable redaction symbols for different PII types
- Comprehensive audit logging for compliance
- Rate limiting and input validation recommended for production

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For issues and questions:
- Open an issue on GitHub
- Check the API documentation at `/docs` endpoint
- Review the test cases for usage examples

---

**Built with ❤️ for privacy-preserving AI applications**
