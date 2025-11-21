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
│   │       ├── email.py
│   │       └── feedback.py    # NEW: Phase 2
│   ├── core/             # Core utilities
│   │   ├── config.py
│   │   ├── constants.py
│   │   ├── database.py
│   │   ├── id_generator.py
│   │   └── init_db.py
│   ├── ml/               # NEW: Phase 2 - ML components
│   │   ├── ollama_client.py
│   │   └── embedding_generator.py
│   ├── models/           # SQLAlchemy models
│   │   ├── email.py
│   │   ├── category.py
│   │   ├── classification.py
│   │   ├── sender.py
│   │   ├── feedback.py      # NEW: Phase 2
│   │   └── pattern.py       # NEW: Phase 2
│   ├── schemas/          # Pydantic schemas
│   │   ├── email.py
│   │   └── feedback.py      # NEW: Phase 2
│   ├── services/         # NEW: Phase 2 - Business logic
│   │   ├── pattern_service.py
│   │   ├── sender_service.py
│   │   ├── feedback_service.py
│   │   └── classification_service.py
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

## Phase 1 & 2 Status

✅ **Phase 1 - Foundation (Completed):**
- FastAPI skeleton with CORS middleware
- Database models (Email, Category, Classification, Sender)
- /health endpoint
- /api/v1/config endpoint
- /api/v1/email/analyze endpoint
- Database initialization with all 6 tables
- ID generation system (nanoid-based)

✅ **Phase 2 - Core Intelligence (Completed):**
- Ollama LLM integration (llama3.2, 3.2B parameters)
- Sentence-BERT embeddings (all-MiniLM-L6-v2, 384-dim)
- Pattern learning system with confidence tracking (0.3-0.95)
- Sender reputation tracking (trust_score, spam_rate, auto-blocking)
- Feedback models (Feedback, Pattern)
- Feedback API endpoints (/api/v1/feedback, /api/v1/feedback/history)
- Enhanced classification service (AI + patterns + reputation)
- Graceful degradation to rule-based fallback

⏳ **Phase 3 - Advanced Features (Planned):**
- Action item extraction (meetings, tasks, deadlines)
- Auto-reply suggestions
- Email threading and conversation tracking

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

### POST /api/v1/feedback
Submit user feedback on email classification

**Request:**
```json
{
  "email_id": "eml_xyz789",
  "analysis_id": "anl_abc123",
  "corrections": {
    "category_id": "cat_work",
    "is_spam": false,
    "priority_level": "high"
  },
  "notes": "This was incorrectly classified",
  "user_id": "user_1"
}
```

**Response:**
```json
{
  "feedback_id": "fbk_def456",
  "status": "success",
  "message": "Feedback processed successfully",
  "learning_metrics": {
    "patterns_extracted": 2,
    "patterns_reinforced": 1,
    "sender_reputation_updated": true
  },
  "extracted_patterns": [...],
  "processing_ms": 45.2
}
```

### GET /api/v1/feedback/history
Get feedback history with optional email filtering

**Query Parameters:**
- `limit` (int, default: 50) - Number of results per page
- `offset` (int, default: 0) - Pagination offset
- `email_id` (string, optional) - Filter by specific email

**Response:**
```json
{
  "total": 10,
  "items": [
    {
      "feedback_id": "fbk_def456",
      "email_id": "eml_xyz789",
      "analysis_id": "anl_abc123",
      "created_at": "2025-11-21T10:00:00Z",
      "corrected_category": "WORK",
      "corrected_spam": false,
      "corrected_priority": "high",
      "has_notes": true
    }
  ],
  "page": 1,
  "page_size": 50
}
```

## Environment Variables

See `.env.example` for all available configuration options.

## Database

- **Engine:** SQLite with aiosqlite
- **Location:** `./data/spamsmartai.db`
- **Migrations:** Alembic (Phase 2)

## Notes

- Phase 1 & 2 are complete with full AI-powered classification
- Ollama runs locally with llama3.2 (3.2B parameters, Q4_K_M quantization)
- Graceful degradation to rule-based classification when AI unavailable
- All processing is 100% local - no data leaves your machine
- API contracts are immutable (see planning/SYSTEM-CONSTANTS.md)
- Database uses DESC indexes for optimal query performance
