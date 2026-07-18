# AI Privacy Middleware - Architecture Documentation

## System Overview

AI Privacy Middleware is a comprehensive privacy protection system that sits between user inputs and AI services, ensuring that Personally Identifiable Information (PII) and sensitive data are detected, sanitized, and protected before being processed by AI models.

## Architecture Diagram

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
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Data & Logging Layer                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐   │
│  │   Audit      │  │   Knowledge  │  │   Configuration      │   │
│  │   Logs       │  │   Base       │  │   (YAML)             │   │
│  └──────────────┘  └──────────────┘  └──────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

## Core Components

### 1. Privacy Shield (`src/hackkk/tools/privacy_shield.py`)

The heart of the system, responsible for PII detection and sanitization.

**Features:**
- Multi-mode sanitization: strict, mask, synthetic
- Presidio integration for advanced PII detection
- Custom regex patterns for specific entity types
- Safety scoring engine (0-100)
- Comprehensive audit logging

**Supported Entities:**
- EMAIL_ADDRESS
- PHONE_NUMBER
- CREDIT_CARD
- API_KEY
- TOKEN
- ACCOUNT_ID
- USERNAME
- DATE_OF_BIRTH
- AADHAR_NUMBER
- GOV_ID
- CRYPTO_KEY

### 2. API Proxy (`api_proxy.py`)

FastAPI-based REST API providing programmatic access to privacy protection.

**Endpoints:**
- `POST /sanitize` - Sanitize text with PII protection
- `POST /proxy_ai` - Proxy to AI with sanitization
- `GET /health` - Health check endpoint

**Features:**
- Bearer token authentication
- Request/response logging
- SDK wrapper for easy integration
- Async request handling

### 3. Dashboard (`dashboard.py`)

Streamlit-based web interface for interactive privacy protection.

**Features:**
- Real-time PII detection visualization
- Safety score gauge (0-100)
- Secure chat integration with Groq AI
- Execution logs and audit trail
- Configurable detection rules

### 4. CrewAI Integration (`src/hackkk/`)

Multi-agent system for automated PII testing and validation.

**Agents:**
- Privacy Shield Agent - Sanitization specialist
- Groq AI Agent - Intelligence and reasoning
- Audit Agent - Compliance and logging

## Data Flow

### 1. Input Processing
```
User Input → Privacy Shield → PII Detection → Entity Extraction
```

### 2. Sanitization Pipeline
```
Detected PII → Mode Selection (strict/mask/synthetic) → Sanitization → Safety Scoring
```

### 3. AI Integration
```
Sanitized Text → Safety Score Check (≥70) → AI Service → Response
```

### 4. Logging & Audit
```
All Operations → Audit Log → JSONL Storage → Compliance Reporting
```

## Security Architecture

### 1. Authentication
- Bearer token-based API authentication
- Environment variable-based API key storage
- No hardcoded credentials in source code

### 2. Data Protection
- In-memory processing of sensitive data
- No persistent storage of raw PII
- Configurable sanitization modes

### 3. Audit Trail
- Comprehensive logging of all operations
- Request/response tracking with unique IDs
- Safety score history and trend analysis

## Configuration

### Environment Variables
```bash
GROQ_API_KEY=g-your-groq-api-key-here
OPENAI_API_KEY=sk-your-openai-api-key-here
CREWAI_TELEMETRY_ENABLED=false
PREFERRED_AI_PROVIDER=groq
```

### Agent Configuration
Located in `src/hackkk/config/agents.yaml` and `tasks.yaml`

## Deployment Architecture

### Local Development
```bash
# Dashboard
streamlit run dashboard.py

# API Proxy
uvicorn api_proxy:app --reload

# CrewAI
python -m hackkk.main
```

### Production Deployment
- Container-ready with Docker support
- Environment-based configuration
- Horizontal scaling capability
- Load balancer compatible

## Performance Considerations

1. **Latency**: Presidio analysis adds ~50-100ms per request
2. **Throughput**: API proxy handles ~100 req/sec with proper scaling
3. **Memory**: ~500MB base memory, scales with concurrent requests
4. **AI Integration**: Dependent on chosen AI provider's latency

## Extensibility

### Adding New Entity Types
1. Add regex pattern to `PrivacyShield.ENTITY_MAP`
2. Update configuration files
3. Add test cases

### Adding New AI Providers
1. Implement provider interface in `privacy_shield.py`
2. Add environment variable configuration
3. Update LiteLLM integration

### Custom Sanitization Modes
1. Extend `PrivacyShield` class
2. Implement custom sanitization logic
3. Add mode to configuration

## Monitoring & Observability

### Health Checks
- API endpoint: `/health`
- Dashboard status indicators
- Agent heartbeat monitoring

### Logging
- Structured JSONL logs
- Request ID tracking
- Error aggregation

### Metrics
- Safety score distribution
- PII detection rates
- API response times
- Agent execution statistics

## Compliance & Standards

- **GDPR**: PII detection and redaction
- **CCPA**: Data privacy protection
- **HIPAA**: Healthcare data handling (configurable)
- **SOC 2**: Audit trail and logging

## Future Architecture Enhancements

1. **Machine Learning**: Custom PII detection models
2. **Real-time Streaming**: Kafka integration for high-volume processing
3. **Multi-tenant**: Tenant isolation and configuration
4. **Advanced Analytics**: PII trend analysis and reporting
5. **Edge Deployment**: Lightweight container for edge computing
