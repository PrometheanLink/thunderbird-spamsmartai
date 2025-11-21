# Thunderbird SpamSmartAI - Backend

FastAPI backend for local AI-powered email management.

## Quick Start

### 1. Install Dependencies

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Initialize Database

```bash
python -m app.core.init_db
```

### 3. Run Server

```bash
python -m app.main
```

Or with uvicorn directly:

```bash
uvicorn app.main:app --host 127.0.0.1 --port 8765 --reload
```

### 4. Test Endpoints

- Health: http://127.0.0.1:8765/health
- Config: http://127.0.0.1:8765/api/v1/config
- API Docs: http://127.0.0.1:8765/docs
- OpenAPI JSON: http://127.0.0.1:8765/openapi.json

## Project Structure

```
backend/
├── app/
│   ├── api/              # API routes
│   │   └── v1/
│   │       └── email.py
│   ├── core/             # Core utilities
│   │   ├── config.py
│   │   ├── constants.py
│   │   ├── database.py
│   │   ├── id_generator.py
│   │   └── init_db.py
│   ├── models/           # SQLAlchemy models
│   │   ├── email.py
│   │   ├── category.py
│   │   ├── classification.py
│   │   └── sender.py
│   ├── schemas/          # Pydantic schemas
│   │   └── email.py
│   └── main.py           # FastAPI app
├── data/                 # Generated at runtime
│   ├── spamsmartai.db
│   └── logs/
├── requirements.txt
└── .env
```

## Development

### Running Tests

```bash
pytest
```

### Code Quality

```bash
# Format code
black app/

# Lint
ruff check app/

# Type check
mypy app/
```

## Phase 1 Status

✅ **Completed:**
- FastAPI skeleton
- Database models
- /health endpoint
- /api/v1/config endpoint
- /api/v1/email/analyze (stub with rule-based classification)
- Database initialization

⏳ **Pending (Phase 2):**
- Ollama integration
- Embedding generation
- ML-based classification
- Pattern learning from feedback

## API Endpoints

### GET /health
Health check with system status

### GET /api/v1/config
System configuration

### POST /api/v1/email/analyze
Analyze email and return classification

**Request:**
```json
{
  "client_version": "1.0.0",
  "email": {
    "client_email_id": "msg-123",
    "account_id": "account-1",
    "folder": "INBOX",
    "from": "sender@example.com",
    "to": ["recipient@example.com"],
    "subject": "Test Email",
    "body_plain": "Email body...",
    "timestamp": "2025-11-21T10:00:00Z"
  }
}
```

**Response:**
```json
{
  "analysis_id": "anl_abc123",
  "email_id": "eml_xyz789",
  "version": "v1",
  "results": {
    "category": {...},
    "spam": {...},
    "priority": {...}
  },
  "flags": {...},
  "diagnostics": {...}
}
```

## Environment Variables

See `.env.example` for all available configuration options.

## Database

- **Engine:** SQLite with aiosqlite
- **Location:** `./data/spamsmartai.db`
- **Migrations:** Alembic (Phase 2)

## Notes

- Phase 1 uses simple rule-based classification
- All ML features will be added in Phase 2
- API contracts are immutable (see planning/SYSTEM-CONSTANTS.md)
