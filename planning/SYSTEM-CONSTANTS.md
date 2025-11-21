# System Constants & Immutable Contracts
## Thunderbird SpamSmartAI - Reference Document

**⚠️ CRITICAL: This document defines all system constants that MUST remain consistent across sessions.**

**Purpose:** Prevent inadvertent breaking changes during development handoffs.

**Rule:** Any change to this document requires explicit approval and a migration plan.

---

## Table of Contents
1. [ID Namespaces & Formats](#id-namespaces--formats)
2. [Database Schema (Complete DDL)](#database-schema-complete-ddl)
3. [API Endpoints](#api-endpoints)
4. [API Field Names (Contracts)](#api-field-names-contracts)
5. [Enumerations & Constants](#enumerations--constants)
6. [Configuration Keys](#configuration-keys)
7. [Error Codes](#error-codes)
8. [File & Folder Structure](#file--folder-structure)
9. [Environment Variables](#environment-variables)
10. [Version Compatibility Matrix](#version-compatibility-matrix)

---

## ID Namespaces & Formats

All IDs follow the pattern: `{prefix}_{random_string}`

### ID Prefixes (IMMUTABLE)

| Prefix | Entity | Format | Example | Generator |
|--------|--------|--------|---------|-----------|
| `eml_` | Email | `eml_{nanoid(12)}` | `eml_1a2b3c4d5e6f` | Backend auto-generates |
| `anl_` | Analysis | `anl_{nanoid(12)}` | `anl_a73f9c79e2ab` | Backend auto-generates |
| `cls_` | Classification | `cls_{nanoid(12)}` | `cls_9x8y7z6w5v4u` | Backend auto-generates |
| `fbk_` | Feedback | `fbk_{nanoid(12)}` | `fbk_3t4r5e6w7q8a` | Backend auto-generates |
| `cat_` | Category | `cat_{slug}` | `cat_finance` | User-defined or system |
| `pat_` | Pattern | `pat_{nanoid(12)}` | `pat_2s3d4f5g6h7j` | Backend auto-generates |
| `snd_` | Sender | `snd_{nanoid(12)}` | `snd_8k9l0m1n2o3p` | Backend auto-generates |
| `act_` | Action Item | `act_{nanoid(12)}` | `act_4q5w6e7r8t9y` | Backend auto-generates |
| `usr_` | User | `usr_{nanoid(12)}` | `usr_5u6i7o8p9a0s` | Backend auto-generates (future) |
| `ses_` | Session | `ses_{token_urlsafe(32)}` | `ses_Kx7...` | Backend auto-generates |

### ID Generation Rules
1. **MUST** use consistent length (12 chars for nanoid, 32 for session)
2. **MUST** be URL-safe (no special chars except underscore)
3. **MUST** be case-sensitive
4. **MUST NOT** be sequential/guessable
5. **MUST** check for collision (retry if exists)

### Python ID Generation
```python
from nanoid import generate as nanoid
import secrets

def generate_email_id() -> str:
    return f"eml_{nanoid(size=12)}"

def generate_analysis_id() -> str:
    return f"anl_{nanoid(size=12)}"

def generate_session_key() -> str:
    return f"ses_{secrets.token_urlsafe(32)}"

# Category IDs are slugified from names
def generate_category_id(name: str) -> str:
    slug = name.lower().replace(' ', '_').replace('/', '_')
    return f"cat_{slug}"
```

---

## Database Schema (Complete DDL)

### Table: emails

```sql
CREATE TABLE emails (
    -- Primary key
    id TEXT PRIMARY KEY NOT NULL,              -- eml_xxxxxxxxxxxx

    -- Client identification
    client_email_id TEXT NOT NULL,             -- Thunderbird's message key
    account_id TEXT NOT NULL,                  -- Thunderbird account identifier
    folder TEXT NOT NULL,                      -- INBOX, Sent, etc.

    -- Email addresses
    from_address TEXT NOT NULL,                -- sender@example.com
    from_domain TEXT NOT NULL,                 -- example.com (extracted for fast queries)
    from_display_name TEXT,                    -- "John Doe"
    to_addresses TEXT,                         -- JSON array: ["recipient1@example.com"]
    cc_addresses TEXT,                         -- JSON array
    bcc_addresses TEXT,                        -- JSON array (if available)

    -- Content
    subject TEXT,
    body_plain TEXT,                           -- Plain text body
    body_html TEXT,                            -- HTML body

    -- Metadata
    timestamp DATETIME NOT NULL,               -- ISO 8601 format
    thread_id TEXT,                            -- Email thread identifier
    headers TEXT,                              -- JSON object with all headers

    -- ML data
    embedding BLOB,                            -- Vector embedding (pickle or msgpack)
    embedding_model TEXT,                      -- "all-MiniLM-L6-v2"

    -- Audit
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    -- Indexes
    UNIQUE(client_email_id, account_id)
);

CREATE INDEX idx_emails_from_domain ON emails(from_domain);
CREATE INDEX idx_emails_timestamp ON emails(timestamp DESC);
CREATE INDEX idx_emails_thread_id ON emails(thread_id);
CREATE INDEX idx_emails_folder ON emails(folder);
CREATE INDEX idx_emails_account_id ON emails(account_id);
```

### Table: categories

```sql
CREATE TABLE categories (
    -- Primary key
    id TEXT PRIMARY KEY NOT NULL,              -- cat_finance or cat_personal

    -- Category info
    name TEXT NOT NULL UNIQUE,                 -- "Finance / Billing"
    description TEXT,                          -- User-provided description

    -- Hierarchy
    parent_id TEXT,                            -- cat_work (for cat_work_projects)

    -- UI
    color TEXT DEFAULT '#808080',              -- Hex color code
    icon TEXT,                                 -- Icon name or emoji

    -- Auto-application
    auto_apply_rule TEXT,                      -- JSON rule definition

    -- Stats
    email_count INTEGER DEFAULT 0,             -- Number of emails in this category

    -- Audit
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (parent_id) REFERENCES categories(id) ON DELETE SET NULL
);

CREATE INDEX idx_categories_parent_id ON categories(parent_id);
```

### Table: classifications

```sql
CREATE TABLE classifications (
    -- Primary key
    id TEXT PRIMARY KEY NOT NULL,              -- cls_xxxxxxxxxxxx

    -- References
    email_id TEXT NOT NULL,                    -- eml_xxxxxxxxxxxx
    analysis_id TEXT NOT NULL UNIQUE,          -- anl_xxxxxxxxxxxx (exposed to extension)

    -- Category classification
    category_id TEXT,                          -- cat_finance
    category_confidence REAL,                  -- 0.0 to 1.0

    -- Spam detection
    spam_score REAL NOT NULL,                  -- 0.0 (not spam) to 1.0 (spam)
    is_spam BOOLEAN NOT NULL,                  -- Final spam determination
    spam_reason TEXT,                          -- Human-readable explanation
    spam_auto_blocked BOOLEAN DEFAULT FALSE,   -- Was it auto-blocked?

    -- Priority scoring
    priority_level TEXT NOT NULL,              -- 'high' | 'medium' | 'low'
    priority_score REAL NOT NULL,              -- 0.0 to 1.0
    priority_factors TEXT,                     -- JSON array of factor strings

    -- Actions & suggestions
    actions TEXT,                              -- JSON array of action objects
    auto_reply_suggestion TEXT,                -- JSON object or NULL

    -- Model info
    model_used TEXT,                           -- "ollama:llama3.2"
    embedding_model TEXT,                      -- "all-MiniLM-L6-v2"
    used_fallback_rules BOOLEAN DEFAULT FALSE, -- True if ML failed
    partial_results BOOLEAN DEFAULT FALSE,     -- True if some parts failed

    -- Performance
    processing_ms INTEGER,                     -- Time taken to analyze

    -- Audit
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (email_id) REFERENCES emails(id) ON DELETE CASCADE,
    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE SET NULL,

    CHECK (spam_score >= 0.0 AND spam_score <= 1.0),
    CHECK (priority_score >= 0.0 AND priority_score <= 1.0),
    CHECK (category_confidence IS NULL OR (category_confidence >= 0.0 AND category_confidence <= 1.0)),
    CHECK (priority_level IN ('high', 'medium', 'low'))
);

CREATE INDEX idx_classifications_email_id ON classifications(email_id);
CREATE INDEX idx_classifications_category_id ON classifications(category_id);
CREATE INDEX idx_classifications_is_spam ON classifications(is_spam);
CREATE INDEX idx_classifications_priority_level ON classifications(priority_level);
CREATE INDEX idx_classifications_created_at ON classifications(created_at DESC);
```

### Table: feedback

```sql
CREATE TABLE feedback (
    -- Primary key
    id TEXT PRIMARY KEY NOT NULL,              -- fbk_xxxxxxxxxxxx

    -- References
    email_id TEXT NOT NULL,                    -- eml_xxxxxxxxxxxx
    analysis_id TEXT NOT NULL,                 -- anl_xxxxxxxxxxxx
    user_id TEXT,                              -- usr_xxxxxxxxxxxx (future: multi-user)

    -- Corrections
    corrected_category_id TEXT,                -- cat_personal (if user changed it)
    corrected_spam BOOLEAN,                    -- true/false (if user changed it)
    corrected_priority_level TEXT,             -- 'high'|'medium'|'low' (if changed)
    actions_adjusted TEXT,                     -- JSON array of action adjustments
    auto_reply_used BOOLEAN,                   -- Did user use the suggested reply?

    -- User notes
    notes TEXT,                                -- Free-form user notes

    -- Audit
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (email_id) REFERENCES emails(id) ON DELETE CASCADE,
    FOREIGN KEY (corrected_category_id) REFERENCES categories(id) ON DELETE SET NULL,

    CHECK (corrected_priority_level IS NULL OR corrected_priority_level IN ('high', 'medium', 'low'))
);

CREATE INDEX idx_feedback_email_id ON feedback(email_id);
CREATE INDEX idx_feedback_analysis_id ON feedback(analysis_id);
CREATE INDEX idx_feedback_created_at ON feedback(created_at DESC);
CREATE INDEX idx_feedback_corrected_category_id ON feedback(corrected_category_id);
```

### Table: patterns

```sql
CREATE TABLE patterns (
    -- Primary key
    id TEXT PRIMARY KEY NOT NULL,              -- pat_xxxxxxxxxxxx

    -- Pattern type
    type TEXT NOT NULL,                        -- 'sender_domain' | 'subject_keyword' | 'body_theme' | 'time_pattern' | 'custom_rule'

    -- Pattern data
    pattern_data TEXT NOT NULL,                -- JSON representation of the pattern

    -- Associated predictions
    category_id TEXT,                          -- Predicts this category
    spam_indicator BOOLEAN DEFAULT FALSE,      -- Indicates spam
    priority_indicator TEXT,                   -- 'high' | 'medium' | 'low' | NULL

    -- Learning metrics
    confidence_weight REAL DEFAULT 0.5,        -- Increases with correct predictions (0.0 to 1.0)
    match_count INTEGER DEFAULT 0,             -- How many times this pattern matched
    correct_count INTEGER DEFAULT 0,           -- How many times it was correct
    incorrect_count INTEGER DEFAULT 0,         -- How many times it was wrong

    -- Usage tracking
    last_matched DATETIME,                     -- Last time this pattern matched

    -- Audit
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE CASCADE,

    CHECK (confidence_weight >= 0.0 AND confidence_weight <= 1.0),
    CHECK (type IN ('sender_domain', 'subject_keyword', 'body_theme', 'time_pattern', 'custom_rule')),
    CHECK (priority_indicator IS NULL OR priority_indicator IN ('high', 'medium', 'low'))
);

CREATE INDEX idx_patterns_type ON patterns(type);
CREATE INDEX idx_patterns_category_id ON patterns(category_id);
CREATE INDEX idx_patterns_confidence_weight ON patterns(confidence_weight DESC);
CREATE INDEX idx_patterns_spam_indicator ON patterns(spam_indicator);
```

### Table: senders

```sql
CREATE TABLE senders (
    -- Primary key
    id TEXT PRIMARY KEY NOT NULL,              -- snd_xxxxxxxxxxxx

    -- Sender identification
    email_address TEXT NOT NULL UNIQUE,        -- sender@example.com
    domain TEXT NOT NULL,                      -- example.com
    display_name TEXT,                         -- "John Doe"

    -- History
    first_seen DATETIME NOT NULL,              -- ISO 8601
    last_seen DATETIME NOT NULL,               -- ISO 8601
    email_count INTEGER DEFAULT 0,             -- Total emails from this sender

    -- Spam metrics
    spam_count INTEGER DEFAULT 0,              -- How many marked as spam
    spam_rate REAL DEFAULT 0.0,                -- spam_count / email_count

    -- Priority metrics
    avg_priority_score REAL DEFAULT 0.5,       -- Average priority (0.0 to 1.0)
    high_priority_count INTEGER DEFAULT 0,     -- Count of high priority emails

    -- Trust status
    is_trusted BOOLEAN DEFAULT FALSE,          -- Manually marked as trusted
    is_blocked BOOLEAN DEFAULT FALSE,          -- Manually blocked
    whitelist_reason TEXT,                     -- Why trusted
    blacklist_reason TEXT,                     -- Why blocked

    -- User notes
    notes TEXT,                                -- Free-form notes

    -- Audit
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CHECK (spam_rate >= 0.0 AND spam_rate <= 1.0),
    CHECK (avg_priority_score >= 0.0 AND avg_priority_score <= 1.0)
);

CREATE INDEX idx_senders_domain ON senders(domain);
CREATE INDEX idx_senders_spam_rate ON senders(spam_rate DESC);
CREATE INDEX idx_senders_is_trusted ON senders(is_trusted);
CREATE INDEX idx_senders_is_blocked ON senders(is_blocked);
CREATE INDEX idx_senders_last_seen ON senders(last_seen DESC);
```

### Table: action_items

```sql
CREATE TABLE action_items (
    -- Primary key
    id TEXT PRIMARY KEY NOT NULL,              -- act_xxxxxxxxxxxx

    -- Reference
    email_id TEXT NOT NULL,                    -- eml_xxxxxxxxxxxx

    -- Action details
    type TEXT NOT NULL,                        -- 'task' | 'meeting' | 'follow_up' | 'deadline' | 'reminder'
    description TEXT NOT NULL,                 -- Human-readable action
    due_date DATETIME,                         -- ISO 8601 (optional)

    -- Status
    status TEXT DEFAULT 'pending',             -- 'pending' | 'completed' | 'dismissed' | 'snoozed'
    completed_at DATETIME,                     -- When marked complete
    dismissed_at DATETIME,                     -- When dismissed
    snoozed_until DATETIME,                    -- When to remind again

    -- Confidence
    confidence REAL,                           -- 0.0 to 1.0 (AI's confidence in extraction)

    -- Audit
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (email_id) REFERENCES emails(id) ON DELETE CASCADE,

    CHECK (type IN ('task', 'meeting', 'follow_up', 'deadline', 'reminder')),
    CHECK (status IN ('pending', 'completed', 'dismissed', 'snoozed')),
    CHECK (confidence IS NULL OR (confidence >= 0.0 AND confidence <= 1.0))
);

CREATE INDEX idx_action_items_email_id ON action_items(email_id);
CREATE INDEX idx_action_items_status ON action_items(status);
CREATE INDEX idx_action_items_due_date ON action_items(due_date);
CREATE INDEX idx_action_items_type ON action_items(type);
```

### Table: system_config

```sql
CREATE TABLE system_config (
    -- Configuration key-value store
    key TEXT PRIMARY KEY NOT NULL,             -- 'ollama_model', 'spam_threshold', etc.
    value TEXT NOT NULL,                       -- JSON-encoded value
    type TEXT NOT NULL,                        -- 'string' | 'number' | 'boolean' | 'json'
    description TEXT,                          -- Human-readable description

    -- Audit
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CHECK (type IN ('string', 'number', 'boolean', 'json'))
);
```

---

## API Endpoints

### Base URL
- Production: `http://127.0.0.1:8765`
- Development: `http://127.0.0.1:8765`
- Test: `http://127.0.0.1:8766`

### API Version
- Current: `v1`
- All endpoints prefixed with: `/api/v1`

### Endpoint Registry (IMMUTABLE PATHS)

| Method | Path | Purpose | Request Body | Response |
|--------|------|---------|--------------|----------|
| `GET` | `/health` | Health check | None | `{status, version, uptime}` |
| `GET` | `/api/v1/config` | Get system config | None | `{config}` |
| `PUT` | `/api/v1/config` | Update config | `{key, value}` | `{status}` |
| `POST` | `/api/v1/email/analyze` | Analyze email | Email object | Classification result |
| `GET` | `/api/v1/email/{email_id}` | Get email details | None | Email object |
| `POST` | `/api/v1/email/feedback` | Submit feedback | Feedback object | `{status}` |
| `GET` | `/api/v1/categories` | List categories | None | `{categories[]}` |
| `POST` | `/api/v1/categories` | Create category | Category object | `{category_id}` |
| `PUT` | `/api/v1/categories/{id}` | Update category | Category object | `{status}` |
| `DELETE` | `/api/v1/categories/{id}` | Delete category | None | `{status}` |
| `GET` | `/api/v1/patterns` | List patterns | None | `{patterns[]}` |
| `GET` | `/api/v1/patterns/{id}` | Get pattern details | None | Pattern object |
| `POST` | `/api/v1/patterns/retrain` | Trigger retraining | None | `{job_id}` |
| `GET` | `/api/v1/jobs/{job_id}` | Get job status | None | Job status object |
| `GET` | `/api/v1/stats` | Get statistics | None | Stats object |
| `GET` | `/api/v1/stats/categories` | Category stats | None | `{stats[]}` |
| `GET` | `/api/v1/stats/senders` | Sender stats | None | `{stats[]}` |
| `GET` | `/api/v1/senders` | List senders | None | `{senders[]}` |
| `GET` | `/api/v1/senders/{id}` | Get sender details | None | Sender object |
| `PUT` | `/api/v1/senders/{id}/trust` | Trust sender | None | `{status}` |
| `PUT` | `/api/v1/senders/{id}/block` | Block sender | None | `{status}` |
| `GET` | `/api/v1/actions` | List action items | Query params | `{actions[]}` |
| `PUT` | `/api/v1/actions/{id}/complete` | Complete action | None | `{status}` |
| `PUT` | `/api/v1/actions/{id}/dismiss` | Dismiss action | None | `{status}` |

---

## API Field Names (Contracts)

### Email Object (Request to /api/v1/email/analyze)

```json
{
  "client_version": "string (REQUIRED)",
  "email": {
    "client_email_id": "string (REQUIRED)",
    "account_id": "string (REQUIRED)",
    "folder": "string (REQUIRED)",
    "from": "string (REQUIRED)",
    "to": "string[] (REQUIRED)",
    "cc": "string[]",
    "bcc": "string[]",
    "subject": "string",
    "body_plain": "string",
    "body_html": "string",
    "timestamp": "ISO 8601 string (REQUIRED)",
    "headers": "object",
    "thread_id_hint": "string"
  },
  "requested_outputs": {
    "categorization": "boolean",
    "spam_score": "boolean",
    "priority": "boolean",
    "actions": "boolean",
    "auto_reply_suggestion": "boolean"
  }
}
```

### Analysis Response Object

```json
{
  "analysis_id": "string (anl_xxx)",
  "email_id": "string (eml_xxx)",
  "version": "string (API version)",
  "results": {
    "category": {
      "id": "string (cat_xxx)",
      "name": "string",
      "confidence": "number (0.0-1.0)",
      "parent_category": "string | null"
    },
    "spam": {
      "is_spam": "boolean",
      "score": "number (0.0-1.0)",
      "reason": "string",
      "auto_blocked": "boolean"
    },
    "priority": {
      "level": "high | medium | low",
      "score": "number (0.0-1.0)",
      "factors": "string[]"
    },
    "actions": [
      {
        "type": "task | meeting | follow_up | deadline | reminder",
        "description": "string",
        "due": "ISO 8601 string | null",
        "confidence": "number (0.0-1.0)"
      }
    ],
    "auto_reply": {
      "suggested": "boolean",
      "subject": "string",
      "body": "string",
      "confidence": "number (0.0-1.0)"
    } | null
  },
  "flags": {
    "used_fallback_rules": "boolean",
    "partial_results": "boolean",
    "degraded_mode": "boolean"
  },
  "diagnostics": {
    "processing_ms": "number",
    "model_used": "string",
    "embedding_model": "string",
    "pattern_matches": "number",
    "similar_emails_found": "number"
  }
}
```

### Feedback Object (Request to /api/v1/email/feedback)

```json
{
  "email_id": "string (eml_xxx) (REQUIRED)",
  "client_email_id": "string",
  "analysis_id": "string (anl_xxx) (REQUIRED)",
  "feedback": {
    "category_corrected_to": "string (cat_xxx)",
    "spam_corrected_to": "boolean",
    "priority_corrected_to": "high | medium | low",
    "actions_adjusted": [
      {
        "action_id": "string (act_xxx)",
        "change": "removed | modified | added",
        "reason": "string"
      }
    ],
    "auto_reply_used": "boolean",
    "notes": "string"
  },
  "timestamp": "ISO 8601 string (REQUIRED)"
}
```

---

## Enumerations & Constants

### Priority Levels (IMMUTABLE)
```python
class PriorityLevel:
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
```

### Action Types (IMMUTABLE)
```python
class ActionType:
    TASK = "task"
    MEETING = "meeting"
    FOLLOW_UP = "follow_up"
    DEADLINE = "deadline"
    REMINDER = "reminder"
```

### Action Status (IMMUTABLE)
```python
class ActionStatus:
    PENDING = "pending"
    COMPLETED = "completed"
    DISMISSED = "dismissed"
    SNOOZED = "snoozed"
```

### Pattern Types (IMMUTABLE)
```python
class PatternType:
    SENDER_DOMAIN = "sender_domain"
    SUBJECT_KEYWORD = "subject_keyword"
    BODY_THEME = "body_theme"
    TIME_PATTERN = "time_pattern"
    CUSTOM_RULE = "custom_rule"
```

### Config Types (IMMUTABLE)
```python
class ConfigType:
    STRING = "string"
    NUMBER = "number"
    BOOLEAN = "boolean"
    JSON = "json"
```

### Default Thresholds
```python
# Spam detection
SPAM_AUTO_BLOCK_THRESHOLD = 0.98
SPAM_LIKELY_THRESHOLD = 0.75

# Priority scoring
PRIORITY_HIGH_THRESHOLD = 0.8
PRIORITY_MEDIUM_THRESHOLD = 0.4

# Confidence thresholds
MIN_CONFIDENCE_FOR_AUTO_ACTION = 0.9
MIN_CONFIDENCE_FOR_SUGGESTION = 0.7

# Performance
MAX_PROCESSING_TIME_MS = 2000
WARNING_PROCESSING_TIME_MS = 1000

# Pattern learning
MIN_PATTERN_CONFIDENCE = 0.3
MAX_PATTERN_CONFIDENCE = 0.95
PATTERN_CONFIDENCE_INCREMENT = 0.05
PATTERN_CONFIDENCE_DECREMENT = 0.03

# Transient/session
SESSION_TTL_SECONDS = 600  # 10 minutes
```

---

## Configuration Keys

### System Configuration (system_config table)

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `ollama.host` | string | `http://localhost:11434` | Ollama API endpoint |
| `ollama.model` | string | `llama3.2` | Ollama model name |
| `ollama.timeout` | number | `30` | Request timeout (seconds) |
| `embedding.model` | string | `all-MiniLM-L6-v2` | Sentence transformer model |
| `embedding.dimension` | number | `384` | Embedding vector size |
| `spam.auto_block_threshold` | number | `0.98` | Auto-block spam threshold |
| `spam.likely_threshold` | number | `0.75` | Flag as likely spam |
| `priority.high_threshold` | number | `0.8` | High priority threshold |
| `priority.medium_threshold` | number | `0.4` | Medium priority threshold |
| `performance.max_processing_ms` | number | `2000` | Max acceptable processing time |
| `session.ttl_seconds` | number | `600` | Session expiry time |
| `ui.show_confidence_scores` | boolean | `true` | Show confidence in extension |
| `ui.show_diagnostics` | boolean | `false` | Show diagnostic info |
| `privacy.log_email_content` | boolean | `false` | Log full email bodies |
| `learning.min_feedback_count` | number | `3` | Min feedback before pattern creation |
| `learning.pattern_decay_days` | number | `90` | Days before pattern confidence decays |

### Extension Configuration (extension/config.json)

```json
{
  "backend_url": "http://127.0.0.1:8765",
  "api_version": "v1",
  "auto_categorize": true,
  "auto_spam_threshold": 0.9,
  "show_confidence_scores": true,
  "ui": {
    "show_priority_badge": true,
    "show_category_tag": true,
    "show_action_panel": true,
    "max_action_items_displayed": 5,
    "theme": "auto"
  },
  "notifications": {
    "on_high_priority": true,
    "on_spam_detected": false,
    "on_action_extracted": true
  },
  "performance": {
    "debounce_ms": 300,
    "batch_size": 10,
    "cache_ttl_ms": 60000
  }
}
```

---

## Error Codes

### Error Response Format
```json
{
  "status": "error",
  "error_type": "string (error_code)",
  "message": "string (human-readable)",
  "details": {
    "field": "additional context"
  },
  "recovery_suggestion": "string (what user can do)"
}
```

### Error Code Registry (IMMUTABLE)

| Error Code | HTTP Status | Description | Recovery |
|------------|-------------|-------------|----------|
| `client_version_incompatible` | 400 | Extension version too old/new | Update extension |
| `invalid_request` | 400 | Malformed request payload | Check request format |
| `missing_required_field` | 400 | Required field missing | Include all required fields |
| `invalid_field_value` | 400 | Field value invalid | Check field constraints |
| `email_not_found` | 404 | Email ID doesn't exist | Verify email ID |
| `category_not_found` | 404 | Category ID doesn't exist | Check category ID |
| `analysis_not_found` | 404 | Analysis ID doesn't exist | Re-analyze email |
| `session_expired` | 410 | Session/transient expired | Re-submit request |
| `ollama_connection_failed` | 503 | Can't reach Ollama | Check Ollama is running |
| `ollama_timeout` | 504 | Ollama response too slow | Retry or check Ollama |
| `db_unavailable` | 503 | Database locked/corrupted | Check database health |
| `db_write_failed` | 500 | Database write failed | Check disk space |
| `embedding_generation_failed` | 500 | Embedding creation failed | Check embedding model |
| `classification_failed` | 500 | Analysis pipeline failed | Check logs |
| `internal_error` | 500 | Unexpected error | Check logs, report issue |
| `rate_limit_exceeded` | 429 | Too many requests | Slow down requests |

---

## File & Folder Structure

### Project Structure (IMMUTABLE)

```
thunderbird-spamsmartai/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # FastAPI app entry point
│   │   ├── api/                 # API controllers
│   │   │   ├── __init__.py
│   │   │   ├── v1/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── email.py     # /api/v1/email/*
│   │   │   │   ├── categories.py
│   │   │   │   ├── patterns.py
│   │   │   │   ├── stats.py
│   │   │   │   ├── senders.py
│   │   │   │   └── actions.py
│   │   ├── core/                # Core utilities
│   │   │   ├── __init__.py
│   │   │   ├── config.py        # Configuration management
│   │   │   ├── constants.py     # Constants from this doc
│   │   │   ├── database.py      # Database connection
│   │   │   ├── logging.py       # Logging setup
│   │   │   └── security.py      # Security utilities
│   │   ├── models/              # SQLAlchemy models
│   │   │   ├── __init__.py
│   │   │   ├── email.py
│   │   │   ├── classification.py
│   │   │   ├── feedback.py
│   │   │   ├── pattern.py
│   │   │   ├── category.py
│   │   │   ├── sender.py
│   │   │   └── action_item.py
│   │   ├── schemas/             # Pydantic schemas (API contracts)
│   │   │   ├── __init__.py
│   │   │   ├── email.py
│   │   │   ├── classification.py
│   │   │   ├── feedback.py
│   │   │   └── common.py
│   │   ├── services/            # Business logic
│   │   │   ├── __init__.py
│   │   │   ├── email_service.py
│   │   │   ├── classification_service.py
│   │   │   ├── feedback_service.py
│   │   │   ├── pattern_service.py
│   │   │   └── sender_service.py
│   │   └── ml/                  # ML layer
│   │       ├── __init__.py
│   │       ├── ollama_client.py      # Ollama wrapper
│   │       ├── embedding_generator.py
│   │       ├── pattern_matcher.py
│   │       ├── spam_detector.py
│   │       ├── priority_scorer.py
│   │       ├── action_extractor.py
│   │       └── reply_generator.py
│   ├── tests/
│   │   ├── unit/
│   │   ├── integration/
│   │   └── conftest.py
│   ├── alembic/                 # Database migrations
│   │   ├── versions/
│   │   └── env.py
│   ├── requirements.txt
│   └── requirements-dev.txt
├── extension/
│   ├── manifest.json            # Thunderbird extension manifest
│   ├── src/
│   │   ├── background/
│   │   │   ├── background.js    # Background script (main)
│   │   │   └── message_handler.js
│   │   ├── content/
│   │   │   └── message_panel.js
│   │   ├── ui/
│   │   │   ├── panel.html
│   │   │   ├── panel.js
│   │   │   ├── settings.html
│   │   │   └── settings.js
│   │   ├── api/
│   │   │   └── backend_client.js  # API client
│   │   ├── utils/
│   │   │   ├── constants.js       # Constants from this doc
│   │   │   └── helpers.js
│   │   └── styles/
│   │       └── panel.css
│   ├── icons/
│   │   ├── icon-16.png
│   │   ├── icon-32.png
│   │   ├── icon-48.png
│   │   └── icon-128.png
│   ├── _locales/
│   │   └── en/
│   │       └── messages.json
│   └── config.json
├── database/
│   ├── schemas/
│   │   └── schema.sql           # Complete DDL from this doc
│   └── migrations/
│       └── README.md
├── planning/
│   ├── MASTER-PLAN.md           # System constitution
│   ├── SYSTEM-CONSTANTS.md      # This document
│   ├── decisions.md             # Architecture decisions
│   ├── issues.md                # Known issues
│   └── SESSION-HANDOFF-latest.md
├── docs/
│   ├── api/
│   │   └── openapi.yaml
│   ├── user-guide.md
│   └── developer-guide.md
├── tests/
│   └── e2e/
│       └── test_full_flow.py
├── config/
│   ├── backend.yaml
│   └── backend.example.yaml
├── data/                        # Created at runtime
│   ├── spamsmartai.db
│   └── logs/
├── README.md
├── claude.md
└── .gitignore
```

---

## Environment Variables

### Backend Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `SPAMSMARTAI_ENV` | `development` | Environment: development / production / test |
| `SPAMSMARTAI_DB_PATH` | `./data/spamsmartai.db` | SQLite database path |
| `SPAMSMARTAI_LOG_LEVEL` | `INFO` | Logging level: DEBUG / INFO / WARNING / ERROR |
| `SPAMSMARTAI_LOG_PATH` | `./data/logs` | Log file directory |
| `SPAMSMARTAI_HOST` | `127.0.0.1` | Backend server host |
| `SPAMSMARTAI_PORT` | `8765` | Backend server port |
| `SPAMSMARTAI_OLLAMA_HOST` | `http://localhost:11434` | Ollama API URL |
| `SPAMSMARTAI_OLLAMA_MODEL` | `llama3.2` | Ollama model name |
| `SPAMSMARTAI_EMBEDDING_MODEL` | `all-MiniLM-L6-v2` | Sentence transformer model |
| `SPAMSMARTAI_CONFIG_PATH` | `./config/backend.yaml` | Config file path |

### Extension Environment Variables

Extension uses `config.json` file, no environment variables.

---

## Version Compatibility Matrix

### Backend API Version: v1

| Extension Version | Backend Version | Compatible | Notes |
|-------------------|-----------------|------------|-------|
| 1.0.x | 1.0.x | ✅ Yes | Initial release |
| 1.1.x | 1.0.x | ✅ Yes | Extension backward compatible |
| 1.0.x | 1.1.x | ✅ Yes | Backend backward compatible |
| 2.0.x | 1.x.x | ❌ No | Major version bump required |

### Breaking Changes Policy

**Major version bump required for:**
- Removing API endpoints
- Removing required fields
- Changing field types
- Changing enum values
- Changing database schema (non-additive)

**Minor version bump allowed for:**
- Adding new API endpoints
- Adding optional fields
- Adding new enum values
- Adding database columns (with defaults)

---

## Naming Conventions

### Python Code
```python
# Files: snake_case
email_service.py
classification_service.py

# Classes: PascalCase
class EmailService:
class ClassificationResult:

# Functions/Methods: snake_case
def analyze_email():
def get_classification_by_id():

# Constants: UPPER_SNAKE_CASE
MAX_PROCESSING_TIME_MS = 2000
SPAM_THRESHOLD = 0.75

# Private: _leading_underscore
def _internal_helper():
```

### JavaScript Code
```javascript
// Files: camelCase
backendClient.js
messageHandler.js

// Classes: PascalCase
class BackendClient {}
class MessageHandler {}

// Functions: camelCase
function analyzeEmail() {}
function getClassification() {}

// Constants: UPPER_SNAKE_CASE
const MAX_RETRIES = 3;
const API_VERSION = "v1";

// Private: #leading_hash (ES2022)
#internalMethod() {}
```

### SQL
```sql
-- Tables: lowercase, plural
emails
classifications
categories

-- Columns: lowercase, snake_case
email_id
created_at
priority_level

-- Indexes: idx_{table}_{column(s)}
idx_emails_from_domain
idx_classifications_email_id
```

---

## Change Management

### Deprecation Process

**Step 1: Mark as Deprecated**
```python
# Code
@deprecated(version="1.2.0", replacement="new_field_name")
def old_function():
    pass

# API Response
{
  "old_field": "value",  # DEPRECATED: Use new_field. Will be removed in v2.0
  "new_field": "value"
}
```

**Step 2: Add to Deprecation Log**
Update `planning/decisions.md`:
```markdown
## Deprecations

### v1.2.0 (2025-11-XX)
- **Deprecated:** `old_field` in `/api/v1/email/analyze` response
- **Replacement:** `new_field`
- **Removal Date:** v2.0.0 (estimated 2026-01-XX)
- **Migration:** Extension should check for `new_field` first, fall back to `old_field`
```

**Step 3: Remove in Major Version**
Only remove deprecated items in major version bumps (v2.0.0).

---

## Document Status

**This document is IMMUTABLE by default.**

To change this document:
1. Propose change in `planning/decisions.md`
2. Document migration impact
3. Update version compatibility matrix
4. Create migration scripts (database, API, extension)
5. Update MASTER-PLAN.md with change date

**Last Updated:** 2025-11-21
**Version:** 1.0
**Status:** Active

---

**END OF SYSTEM CONSTANTS**

**⚠️ Any deviation from this document must be explicitly documented and approved.**
