# Thunderbird SpamSmartAI - MASTER PLAN
## System DNA & Resilience Constitution

**⚠️ READ THIS DOCUMENT BEFORE EVERY SESSION**

**Project Owner:** PrometheanLink (Walter/Prometheus)
**Document Version:** 1.0
**Created:** 2025-11-21
**Status:** Active Development Constitution

---

## Table of Contents
1. [System Vision & Purpose](#system-vision--purpose)
2. [Core Design Principles (Lessons Learned)](#core-design-principles-lessons-learned)
3. [Architecture Overview](#architecture-overview)
4. [Data Flow & Contracts](#data-flow--contracts)
5. [Resilience Patterns & Fail-Safes](#resilience-patterns--fail-safes)
6. [API Contracts (Non-Negotiable)](#api-contracts-non-negotiable)
7. [Database Schema](#database-schema)
8. [Security & Privacy Model](#security--privacy-model)
9. [Testing & Acceptance Criteria](#testing--acceptance-criteria)
10. [Development Phases](#development-phases)
11. [Session Workflow](#session-workflow)
12. [Emergency Recovery Procedures](#emergency-recovery-procedures)

---

## System Vision & Purpose

### What This System Is
Thunderbird SpamSmartAI is an intelligent, **local-first**, **privacy-first** email management system that:
- Runs entirely on the user's machine (no external API calls)
- Integrates with Thunderbird as a MailExtension
- Uses local AI (Ollama) + embeddings to intelligently categorize, filter, and manage emails
- **Continuously learns** from user feedback to improve over time
- Provides smart categorization, spam detection, priority scoring, action extraction, and response suggestions

### What This System Is NOT
- A cloud service
- A data collection system
- A "magical AI" that works without user feedback
- A system that assumes the AI model is always right

### Primary Use Case
**Single-user, local network deployment** where:
- Privacy is paramount
- All processing happens locally
- Email content never leaves the machine
- User feedback is the primary improvement mechanism

---

## Core Design Principles (Lessons Learned)

These principles come from painful experience rebuilding fragile systems. They are **NON-NEGOTIABLE**.

### 1. Single Active Path per Responsibility
**Rule:** Each major operation has ONE primary implementation path.

**Why:** The Gravco voice plugin had two rendering paths (template loading vs. shortcode). One was broken, one worked. This caused days of confusion.

**Application:**
- Email analysis: ONE primary endpoint (`POST /api/v1/email/analyze`)
- Feedback submission: ONE primary endpoint (`POST /api/v1/email/feedback`)
- If alternatives exist (for backward compat), clearly mark one as `DEPRECATED` or `NOT USED`

**Example:**
```python
# ✅ CORRECT - Single path
def analyze_email(email_data):
    return primary_analysis_pipeline(email_data)

# ❌ WRONG - Multiple paths that do "the same thing"
def analyze_email_v1(email_data):
    ...
def analyze_email_v2(email_data):
    ...
# Which one does the extension use? Confusion ensues.
```

### 2. Explicit Contracts Between Components
**Rule:** Every API endpoint, field name, and data structure is a **contract**. Once used, it cannot be arbitrarily changed.

**Why:** The Gravco system broke when variable names changed (`ajax_url` vs `ajaxurl`). Field name changes cascade through the entire system.

**Application:**
- Field names in API responses are **contracts**
- Changing `email_id` to `emailId` breaks the extension
- Instead: Add new fields, deprecate old ones with comments

**Deprecation Pattern:**
```python
# API Response
{
    "email_id": "eml_123",        # ACTIVE
    "emailId": "eml_123",         # DEPRECATED - Will be removed in v2.0
    "analysis_id": "anl_456"      # ACTIVE
}
```

### 3. Backward Compatibility Fallbacks
**Rule:** Support both old and new field names during transitions.

**Why:** JavaScript may be cached in browsers, extensions may not auto-update. The system must handle mismatched versions gracefully.

**Application:**
```javascript
// Extension checks both field names
const emailId = response.data.email_id || response.data.emailId;
const ajaxUrl = config.ajax_url || config.ajaxurl;
```

### 4. Defensive Parsing & Tolerant Input
**Rule:** Never trust input. Not from users, not from the extension, **not even from AI models**.

**Why:** AI models don't always return pure JSON. They add explanations. They hallucinate fields. They format things inconsistently.

**Application:**
```python
# ✅ CORRECT - Extract JSON from messy LLM output
import re
json_pattern = r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}'
match = re.search(json_pattern, llm_response, re.DOTALL)
if match:
    try:
        data = json.loads(match.group(0))
    except json.JSONDecodeError:
        # Fall back to rules
        return rule_based_classification()

# ❌ WRONG - Assume LLM returns pure JSON
data = json.loads(llm_response)  # Will fail when LLM adds text
```

### 5. Session / Job ID Pattern
**Rule:** For multi-step operations, return a session/job ID. Store authoritative data server-side.

**Why:** The Gravco system used this pattern successfully. User can't tamper with data between steps.

**Application:**
```python
# Step 1: Analyze email, store result, return ID
analysis_result = analyze_email(email_data)
session_key = generate_session_key()
store_transient(f"analysis_{session_key}", analysis_result, ttl=600)
return {"session_key": session_key, "preview": analysis_result.preview}

# Step 2: User confirms, retrieve by ID
session_data = get_transient(f"analysis_{session_key}")
create_classification(session_data)
delete_transient(f"analysis_{session_key}")  # Single-use token
```

**Security Benefits:**
- User can't modify `analysis_result` between preview and confirmation
- Time-limited (TTL expires)
- Single-use (deleted after confirmation)

### 6. No Silent Failures
**Rule:** Every error must be logged with context AND returned to the caller.

**Application:**
```python
# ✅ CORRECT
try:
    result = process_email(email)
except OllamaConnectionError as e:
    logger.error(f"Ollama connection failed: {e}", extra={"email_id": email.id})
    return {
        "status": "error",
        "error_type": "ollama_connection_failed",
        "message": "AI service unavailable. Using fallback rules.",
        "used_fallback": True
    }

# ❌ WRONG - Silent failure
try:
    result = process_email(email)
except Exception:
    pass  # What happened? No one knows.
```

### 7. Observability & Debuggability
**Rule:** Provide clear logs, diagnostic endpoints, and debug modes.

**Application:**
- Every API response includes `diagnostics` section:
  ```json
  {
    "diagnostics": {
      "processing_ms": 850,
      "model_used": "ollama:llama3.2",
      "embedding_model": "all-MiniLM-L6-v2",
      "used_fallback_rules": false
    }
  }
  ```
- Health check endpoint: `GET /api/v1/health`
- Stats endpoint: `GET /api/v1/stats`

### 8. Testable End-to-End
**Rule:** After ANY structural change, run the full end-to-end flow.

**Why:** Unit tests pass, but the full pipeline breaks. The Gravco system required a complete testing checklist.

**Application:**
- Maintain a testing checklist (see [Testing Section](#testing--acceptance-criteria))
- After each change, run: New email → Extension → Backend → Classification → Feedback → Verification
- Don't just test the component you changed

### 9. Fail-Safes & Graceful Degradation
**Rule:** System must remain useful even when components fail.

**Failure Scenarios & Responses:**

| Failure | System Response |
|---------|----------------|
| Backend offline | Extension shows "AI unavailable", user can still read email |
| Ollama not running | Backend uses rule-based classification, sets `used_fallback_rules: true` |
| Embedding model missing | Skip similarity search, log warning, continue with other methods |
| Database locked | Return `db_unavailable` error, extension disables writes until resolved |
| LLM returns invalid JSON | Extract with regex, or use rule-based fallback |

### 10. Resilience Over Cleverness
**Rule:** Don't "simplify" patterns that look redundant. They usually exist for good reasons.

**Examples of "Ugly but Necessary" Patterns:**
```python
# ✅ CORRECT - Looks redundant, but handles edge cases
if price_data and isinstance(price_data, (int, float, str)):
    if isinstance(price_data, str):
        price_data = re.sub(r'[^0-9.]', '', price_data)
    price = float(price_data) if price_data else 0.0

# ❌ "Simplified" version breaks on edge cases
price = float(price_data)  # Fails if price_data is "$5.99" or None
```

---

## Architecture Overview

### System Layers

```
┌─────────────────────────────────────────────┐
│       Thunderbird (MailExtension)           │
│  - UI/UX                                    │
│  - Email interception                       │
│  - Feedback collection                      │
└──────────────┬──────────────────────────────┘
               │ HTTP/WebSocket (localhost:8765)
               │ Contract: JSON API v1
┌──────────────▼──────────────────────────────┐
│       FastAPI Backend (Python)              │
│  ┌─────────────────────────────────────┐   │
│  │  API Layer (controllers)            │   │
│  └─────────────┬───────────────────────┘   │
│                │                             │
│  ┌─────────────▼───────────────────────┐   │
│  │  Services Layer                     │   │
│  │  - Email processor                  │   │
│  │  - Feedback handler                 │   │
│  │  - Pattern learner                  │   │
│  └─────────────┬───────────────────────┘   │
│                │                             │
│  ┌─────────────▼───────────────────────┐   │
│  │  ML Layer (Adapters)                │   │
│  │  - Ollama client (wrapped)          │   │
│  │  - Embedding generator              │   │
│  │  - Pattern matcher                  │   │
│  └─────────────┬───────────────────────┘   │
└────────────────┼───────────────────────────┘
                 │
┌────────────────▼───────────────────────────┐
│  External Services (Local Only)            │
│  - Ollama (localhost:11434)                │
│  - Sentence-Transformers                   │
└────────────────────────────────────────────┘
                 │
┌────────────────▼───────────────────────────┐
│  SQLite Database                           │
│  - Email metadata                          │
│  - Classifications                         │
│  - Feedback & patterns                     │
│  - User preferences                        │
└────────────────────────────────────────────┘
```

### Component Responsibilities

**Extension (JavaScript):**
- Intercepts new emails via Thunderbird API
- Extracts email data (sender, subject, body, headers)
- Calls backend API
- Displays results (badges, tags, panels)
- Collects user feedback
- **Does NOT** perform classification logic

**Backend (Python/FastAPI):**
- Validates all input
- Orchestrates the analysis pipeline
- Stores email metadata & embeddings
- Manages feedback learning
- **Owns all business logic**

**ML Layer:**
- Wraps Ollama calls with error handling
- Handles model quirks (invalid JSON, timeouts)
- Provides deterministic output to services layer
- Falls back to rules when models fail

**Database:**
- Single source of truth for all data
- Stores learned patterns & user preferences
- Migration-based schema evolution

---

## Data Flow & Contracts

### Email Processing Pipeline

```
1. New Email Arrives in Thunderbird
   ↓
2. Extension extracts: id, account, folder, sender, subject, body, headers
   ↓
3. Extension → POST /api/v1/email/analyze
   ↓
4. Backend:
   a. Validates payload (never trust extension)
   b. Writes/updates email record
   c. Generates embedding
   d. Queries learned patterns (similarity search)
   e. Runs Ollama classification (with fallback to rules)
   f. Scores priority, detects spam, extracts actions
   g. Stores classification
   h. Returns result (with analysis_id)
   ↓
5. Extension:
   a. Updates UI (badges, tags, panels)
   b. Shows classification & suggestions
   c. Offers feedback controls
   ↓
6. User provides feedback (optional):
   a. Corrects category, spam, priority
   b. Adds notes
   ↓
7. Extension → POST /api/v1/email/feedback
   ↓
8. Backend:
   a. Logs feedback
   b. Updates patterns & weights
   c. Adjusts sender reputation
   ↓
9. Next similar email uses updated knowledge
```

---

## API Contracts (Non-Negotiable)

### Contract 1: POST /api/v1/email/analyze

**Purpose:** Analyze a new email and return classification.

**Request (Extension → Backend):**
```json
{
  "client_version": "1.0.0",
  "email": {
    "client_email_id": "thunderbird-msg-key-12345",
    "account_id": "account-1",
    "folder": "INBOX",
    "from": "sender@example.com",
    "to": ["me@example.com"],
    "cc": [],
    "bcc": [],
    "subject": "Q4 Financial Report",
    "body_plain": "Please find attached...",
    "body_html": "<p>Please find attached...</p>",
    "timestamp": "2025-11-21T10:30:00Z",
    "headers": {
      "Message-ID": "<abc123@example.com>",
      "In-Reply-To": "<xyz789@example.com>",
      "References": "<xyz789@example.com>"
    },
    "thread_id_hint": "thread_xyz789"
  },
  "requested_outputs": {
    "categorization": true,
    "spam_score": true,
    "priority": true,
    "actions": true,
    "auto_reply_suggestion": false
  }
}
```

**Response (Backend → Extension):**
```json
{
  "analysis_id": "anl_a73f9c79e2",
  "email_id": "eml_1a2b3c4d",
  "version": "1.0.0",
  "results": {
    "category": {
      "id": "cat_finance",
      "name": "Finance / Billing",
      "confidence": 0.92,
      "parent_category": null
    },
    "spam": {
      "is_spam": false,
      "score": 0.08,
      "reason": "Low similarity to known spam; trusted sender domain",
      "auto_blocked": false
    },
    "priority": {
      "level": "high",
      "score": 0.89,
      "factors": [
        "from_frequent_contact",
        "contains_financial_keywords",
        "thread_active",
        "sender_reputation_high"
      ]
    },
    "actions": [
      {
        "type": "task",
        "description": "Review Q4 financial report",
        "due": "2025-11-25T00:00:00Z",
        "confidence": 0.78
      }
    ],
    "auto_reply": null
  },
  "flags": {
    "used_fallback_rules": false,
    "partial_results": false,
    "degraded_mode": false
  },
  "diagnostics": {
    "processing_ms": 850,
    "model_used": "ollama:llama3.2",
    "embedding_model": "all-MiniLM-L6-v2",
    "pattern_matches": 5,
    "similar_emails_found": 12
  }
}
```

**Contract Rules:**
1. **Field names are immutable** - `email_id` will always be `email_id`
2. **New fields may be added** - Extension must ignore unknown fields
3. **Fields may be deprecated** but not removed without major version bump
4. **All arrays may be empty** but never null
5. **`flags` and `diagnostics` always present** even if empty

### Contract 2: POST /api/v1/email/feedback

**Purpose:** Submit user corrections to improve future classifications.

**Request (Extension → Backend):**
```json
{
  "email_id": "eml_1a2b3c4d",
  "client_email_id": "thunderbird-msg-key-12345",
  "analysis_id": "anl_a73f9c79e2",
  "feedback": {
    "category_corrected_to": "cat_personal",
    "spam_corrected_to": false,
    "priority_corrected_to": "low",
    "actions_adjusted": [
      {
        "action_id": "act_987",
        "change": "removed",
        "reason": "Not actually a task"
      }
    ],
    "auto_reply_used": false,
    "notes": "Sender is family member; financial keywords misleading."
  },
  "timestamp": "2025-11-21T10:35:00Z"
}
```

**Response (Backend → Extension):**
```json
{
  "status": "ok",
  "feedback_id": "fbk_12345",
  "updated_pattern_ids": ["pat_sender_domain_123", "pat_keyword_finance_456"],
  "diagnostics": {
    "processing_ms": 120,
    "patterns_updated": 2,
    "sender_reputation_adjusted": true
  }
}
```

**Contract Rules:**
1. **All feedback fields are optional** - User may only correct one thing
2. **`notes` field is free-form text** - Backend must sanitize
3. **Feedback is append-only** - Never delete or modify existing feedback records
4. **Backend owns pattern updates** - Extension just reports what user did

---

## Resilience Patterns & Fail-Safes

### Pattern 1: Transient Session Storage (Inspired by Gravco)

**Use Case:** Multi-step operations where user previews before confirming.

**Implementation:**
```python
# Step 1: Generate and store
import secrets
session_key = secrets.token_urlsafe(32)
transient_key = f"analysis_{user_id}_{session_key}"
store_transient(transient_key, analysis_result, ttl=600)  # 10 minutes
return {"session_key": session_key, "preview": preview_data}

# Step 2: Retrieve and consume
session_data = get_transient(transient_key)
if not session_data:
    return error("Session expired. Please analyze again.")
process_confirmation(session_data)
delete_transient(transient_key)  # Single-use
```

**Benefits:**
- User can't tamper with data between steps
- Time-limited (10 minutes)
- Single-use (deleted after confirmation)
- User-isolated (`user_id` in key)

### Pattern 2: Defensive JSON Extraction (Inspired by Gravco)

**Problem:** LLMs don't always return pure JSON despite instructions.

**Solution:**
```python
import re
import json

def extract_json_from_llm_response(response_text):
    """
    Extract first valid JSON object from LLM response.
    Handles cases where LLM adds explanatory text.
    """
    # Pattern matches nested JSON objects
    json_pattern = r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}'
    match = re.search(json_pattern, response_text, re.DOTALL)

    if not match:
        logger.warning("No JSON found in LLM response", extra={"response": response_text})
        return None

    try:
        return json.loads(match.group(0))
    except json.JSONDecodeError as e:
        logger.error("Invalid JSON in LLM response", extra={"error": str(e)})
        return None

# Usage
llm_response = ollama_client.chat(prompt)
parsed_data = extract_json_from_llm_response(llm_response)
if not parsed_data:
    # Fall back to rule-based classification
    return rule_based_classification(email_data)
```

### Pattern 3: Field Name Fallback (Inspired by Gravco)

**Problem:** Field names may change between versions. Cached JavaScript breaks.

**Solution:**
```javascript
// Extension checks multiple possible field names
function getEmailId(response) {
    return response.data.email_id
        || response.data.emailId
        || response.data.id
        || null;
}

function getAnalysisId(response) {
    return response.data.analysis_id
        || response.data.analysisId
        || null;
}
```

### Pattern 4: Graceful Degradation Levels

**Level 0 (Full Functionality):**
- Backend online
- Ollama running
- Embeddings available
- Database healthy

**Level 1 (Degraded - No ML):**
- Backend online
- Ollama down/timeout
- **Fallback:** Use rule-based classification
- **User Impact:** Less accurate, but still useful
- **Flag:** `used_fallback_rules: true`

**Level 2 (Degraded - No Embeddings):**
- Backend online
- Ollama running
- Embeddings unavailable
- **Fallback:** Skip similarity search, use ML + rules
- **User Impact:** Slightly less accurate
- **Flag:** `embedding_model_available: false`

**Level 3 (Critical - Backend Offline):**
- Extension can't reach backend
- **Fallback:** Extension shows "AI unavailable" banner
- **User Impact:** No classification, but email still readable
- **Extension:** Does NOT block Thunderbird

### Pattern 5: Error Taxonomy

**All errors include:**
```json
{
  "status": "error",
  "error_type": "specific_error_code",
  "message": "Human-readable error message",
  "details": {
    "technical_detail": "For logging/debugging"
  },
  "recovery_suggestion": "What user can do"
}
```

**Error Types:**
- `client_version_incompatible` - Extension too old/new
- `invalid_request` - Malformed payload
- `ollama_connection_failed` - Can't reach Ollama
- `ollama_timeout` - Ollama took too long
- `db_unavailable` - Database locked/corrupted
- `internal_error` - Unexpected backend error

---

## Database Schema

### Core Tables

**emails**
```sql
CREATE TABLE emails (
    id TEXT PRIMARY KEY,                    -- eml_xxxxxxxx
    client_email_id TEXT NOT NULL,          -- Thunderbird's message key
    account_id TEXT NOT NULL,
    folder TEXT NOT NULL,
    from_address TEXT NOT NULL,
    from_domain TEXT NOT NULL,              -- Extracted for faster queries
    to_addresses TEXT,                      -- JSON array
    cc_addresses TEXT,                      -- JSON array
    subject TEXT,
    body_plain TEXT,
    body_html TEXT,
    timestamp DATETIME NOT NULL,
    thread_id TEXT,
    headers TEXT,                           -- JSON
    embedding BLOB,                         -- Vector embedding
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_from_domain (from_domain),
    INDEX idx_timestamp (timestamp),
    INDEX idx_thread_id (thread_id)
);
```

**categories**
```sql
CREATE TABLE categories (
    id TEXT PRIMARY KEY,                    -- cat_xxxxxxxx
    name TEXT NOT NULL UNIQUE,
    description TEXT,
    parent_id TEXT,                         -- Hierarchical categories
    color TEXT,                             -- Hex color for UI
    icon TEXT,                              -- Icon name
    auto_apply_rule TEXT,                   -- JSON rule definition
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (parent_id) REFERENCES categories(id)
);
```

**classifications**
```sql
CREATE TABLE classifications (
    id TEXT PRIMARY KEY,                    -- cls_xxxxxxxx
    email_id TEXT NOT NULL,
    analysis_id TEXT NOT NULL UNIQUE,       -- anl_xxxxxxxx
    category_id TEXT,
    category_confidence REAL,
    spam_score REAL NOT NULL,
    is_spam BOOLEAN NOT NULL,
    spam_reason TEXT,
    priority_level TEXT NOT NULL,           -- high / medium / low
    priority_score REAL NOT NULL,
    priority_factors TEXT,                  -- JSON array
    actions TEXT,                           -- JSON array of action objects
    auto_reply_suggestion TEXT,             -- JSON or null
    model_used TEXT,
    used_fallback_rules BOOLEAN DEFAULT FALSE,
    processing_ms INTEGER,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (email_id) REFERENCES emails(id),
    FOREIGN KEY (category_id) REFERENCES categories(id),
    INDEX idx_email_id (email_id),
    INDEX idx_category_id (category_id)
);
```

**feedback**
```sql
CREATE TABLE feedback (
    id TEXT PRIMARY KEY,                    -- fbk_xxxxxxxx
    email_id TEXT NOT NULL,
    analysis_id TEXT NOT NULL,
    user_id TEXT,                           -- Future: multi-user support
    corrected_category_id TEXT,
    corrected_spam BOOLEAN,
    corrected_priority_level TEXT,
    actions_adjusted TEXT,                  -- JSON
    notes TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (email_id) REFERENCES emails(id),
    FOREIGN KEY (corrected_category_id) REFERENCES categories(id),
    INDEX idx_email_id (email_id),
    INDEX idx_created_at (created_at)
);
```

**patterns**
```sql
CREATE TABLE patterns (
    id TEXT PRIMARY KEY,                    -- pat_xxxxxxxx
    type TEXT NOT NULL,                     -- sender_domain / subject_keyword / body_theme / time_pattern
    pattern_data TEXT NOT NULL,             -- JSON representation of the pattern
    category_id TEXT,                       -- Associated category (if applicable)
    spam_indicator BOOLEAN DEFAULT FALSE,
    priority_indicator TEXT,                -- high / medium / low / null
    confidence_weight REAL DEFAULT 0.5,     -- Increases with correct predictions
    match_count INTEGER DEFAULT 0,          -- How many times pattern matched
    correct_count INTEGER DEFAULT 0,        -- How many times it was correct
    last_matched DATETIME,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (category_id) REFERENCES categories(id),
    INDEX idx_type (type),
    INDEX idx_category_id (category_id)
);
```

**senders**
```sql
CREATE TABLE senders (
    id TEXT PRIMARY KEY,                    -- snd_xxxxxxxx
    email_address TEXT NOT NULL UNIQUE,
    domain TEXT NOT NULL,
    display_name TEXT,
    first_seen DATETIME NOT NULL,
    last_seen DATETIME NOT NULL,
    email_count INTEGER DEFAULT 0,
    spam_count INTEGER DEFAULT 0,
    spam_rate REAL DEFAULT 0.0,
    avg_priority_score REAL DEFAULT 0.5,
    is_trusted BOOLEAN DEFAULT FALSE,
    is_blocked BOOLEAN DEFAULT FALSE,
    notes TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_domain (domain),
    INDEX idx_spam_rate (spam_rate)
);
```

**action_items**
```sql
CREATE TABLE action_items (
    id TEXT PRIMARY KEY,                    -- act_xxxxxxxx
    email_id TEXT NOT NULL,
    type TEXT NOT NULL,                     -- task / meeting / follow_up / deadline
    description TEXT NOT NULL,
    due_date DATETIME,
    status TEXT DEFAULT 'pending',          -- pending / completed / dismissed
    confidence REAL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    completed_at DATETIME,
    FOREIGN KEY (email_id) REFERENCES emails(id),
    INDEX idx_email_id (email_id),
    INDEX idx_due_date (due_date),
    INDEX idx_status (status)
);
```

### Migration Strategy
- Use Alembic for database migrations
- Every schema change requires a migration script
- Migrations are tested on a copy of production data before deployment
- Rollback scripts required for every migration

---

## Security & Privacy Model

### Local-Only Architecture
**Rule:** Email content NEVER leaves the machine.

**Allowed Outbound Connections:**
- `http://localhost:11434` (Ollama)
- `http://localhost:8765` (Backend API from extension)
- NONE others (no telemetry, no analytics, no update servers with email data)

### Data Encryption
**At Rest:**
- SQLite database stored in user-controlled location
- Optional encryption (future feature)

**In Transit:**
- localhost:8765 (HTTP is acceptable for localhost)
- Future: Optional HTTPS for localhost with self-signed cert

### Logging Privacy
**Rules:**
- Logs MUST NOT contain full email bodies by default
- Logs MAY contain:
  - Email IDs (hashed or internal IDs)
  - Sender domains (not full addresses)
  - Subject hashes
  - Classification results
- Debug mode (explicitly enabled) MAY log email content, but warns user

**Example Safe Log:**
```
INFO: Email analyzed - email_id=eml_abc123, from_domain=example.com, category=Finance, spam_score=0.08
```

**Example Unsafe Log (only in debug mode):**
```
DEBUG: [PRIVACY MODE OFF] Email body: "Dear Walter, your password is..."
```

### Extension Permissions
**Thunderbird Manifest Permissions:**
```json
{
  "permissions": [
    "messagesRead",              // Read email content
    "accountsRead",              // Identify accounts
    "storage",                   // Store settings locally
    "notifications"              // Show feedback notifications
  ],
  "host_permissions": [
    "http://127.0.0.1:8765/*"   // ONLY localhost backend
  ]
}
```

**No External Hosts** - Extension cannot call external APIs.

---

## Testing & Acceptance Criteria

### End-to-End Test Checklist

**Run this checklist after ANY change to backend or extension:**

#### 1. Fresh Email Analysis
- [ ] Receive new email in Thunderbird
- [ ] Extension intercepts email
- [ ] POST /api/v1/email/analyze called
- [ ] Response includes analysis_id, category, spam_score, priority
- [ ] No JavaScript errors in extension console
- [ ] Backend logs show successful analysis
- [ ] Priority badge appears on email in list
- [ ] Category tag appears with correct color
- [ ] Spam indicator appears if spam_score > threshold

#### 2. Classification Display
- [ ] Open email
- [ ] Classification panel shows:
  - [ ] Category name + confidence
  - [ ] Spam score + reason
  - [ ] Priority level + factors
  - [ ] Extracted actions (if any)
- [ ] Confidence scores match backend response
- [ ] All text is human-readable (no raw JSON)

#### 3. User Feedback
- [ ] Click "Correct category" dropdown
- [ ] Select different category
- [ ] POST /api/v1/email/feedback called
- [ ] Response status: ok
- [ ] No errors in console or logs
- [ ] Verify feedback record in database:
  ```sql
  SELECT * FROM feedback ORDER BY created_at DESC LIMIT 1;
  ```

#### 4. Learning Verification
- [ ] Send another similar email (same sender/subject pattern)
- [ ] Verify classification uses corrected category
- [ ] Check patterns table for updated weights:
  ```sql
  SELECT * FROM patterns ORDER BY updated_at DESC LIMIT 5;
  ```

#### 5. Error Handling
- [ ] Stop Ollama service
- [ ] Analyze new email
- [ ] Verify response has `used_fallback_rules: true`
- [ ] Verify classification still returns (degraded but functional)
- [ ] Extension shows "Running in degraded mode" notice

- [ ] Stop backend service
- [ ] Analyze new email
- [ ] Extension shows "AI unavailable" error
- [ ] Thunderbird remains functional (email readable)

#### 6. Performance
- [ ] Analyze 10 emails in quick succession
- [ ] Verify all complete within 2 seconds each
- [ ] No memory leaks (check backend memory usage)
- [ ] Database size growth is reasonable

### Automated Tests

**Backend Unit Tests:**
```bash
pytest backend/tests/unit/ -v
```

**Backend Integration Tests:**
```bash
pytest backend/tests/integration/ -v
```

**Extension Tests:**
```bash
cd extension && npm test
```

**E2E Tests:**
```bash
pytest tests/e2e/ -v
```

---

## Development Phases

### Phase 1: Foundation (MVP) - 2 weeks
**Goal:** Prove the end-to-end flow works.

**Deliverables:**
- [ ] FastAPI skeleton with `/health`, `/config`, `/email/analyze` stub
- [ ] Database schema + migrations (emails, classifications, categories)
- [ ] Extension skeleton:
  - [ ] Background script intercepts new emails
  - [ ] Minimal UI panel shows "Email received"
  - [ ] Can call backend `/health`
- [ ] Simple rule-based classification (no ML yet)
- [ ] E2E test: Email → Extension → Backend → Basic classification → Extension shows result

**Success Criteria:**
- Extension can send email to backend
- Backend stores email in database
- Backend returns hardcoded classification
- Extension displays classification
- No errors in logs

### Phase 2: Core Intelligence - 3 weeks
**Goal:** Add real AI classification and feedback learning.

**Deliverables:**
- [ ] Ollama integration with error handling
- [ ] Embedding generation (Sentence-BERT)
- [ ] Pattern-based classification
- [ ] Feedback API implementation
- [ ] Pattern update logic (weight adjustments)
- [ ] Sender reputation tracking
- [ ] Spam detection with learning
- [ ] Priority scoring

**Success Criteria:**
- Ollama successfully classifies emails
- User can correct classifications
- Feedback updates patterns in database
- Similar emails use learned patterns
- Spam detection improves with feedback

### Phase 3: Advanced Features - 2 weeks
**Goal:** Action extraction, auto-reply suggestions, rich UI.

**Deliverables:**
- [ ] Action extraction (tasks, meetings, deadlines)
- [ ] Auto-reply suggestion generation
- [ ] Full UI panels in extension:
  - [ ] Classification summary
  - [ ] Actions list
  - [ ] Feedback controls
  - [ ] Settings panel
- [ ] Category management UI
- [ ] Stats dashboard (`/api/v1/stats`)

**Success Criteria:**
- Actions extracted from emails
- Auto-reply suggestions are relevant
- User can manage categories from extension
- Stats dashboard shows learning metrics

### Phase 4: Hardening & Polish - 1 week
**Goal:** Production-ready reliability.

**Deliverables:**
- [ ] Comprehensive error messages
- [ ] Logging improvements
- [ ] Performance optimization
- [ ] Export/import patterns & settings
- [ ] Multi-account testing
- [ ] Documentation (user guide, API docs)
- [ ] Deployment scripts

**Success Criteria:**
- All error scenarios handled gracefully
- Performance targets met (< 2s per email)
- System recovers from all failure modes
- Complete user & developer documentation

---

## Session Workflow

### Start of Session
1. **Read this MASTER-PLAN.md**
2. Check `planning/SESSION-HANDOFF-latest.md` for context
3. Review current phase in [Development Phases](#development-phases)
4. Check `planning/issues.md` for known problems
5. Create todo list for session goals

### During Session
1. **Update todos** as work progresses (use TodoWrite tool)
2. **Document decisions** in `planning/decisions.md`
3. **Log issues** in `planning/issues.md`
4. **Test frequently** - don't wait until end of session
5. **Commit often** with clear messages

### End of Session
1. **Run E2E test checklist**
2. **Update `planning/SESSION-HANDOFF-latest.md`:**
   - What was accomplished
   - What broke and how it was fixed
   - What needs attention next session
3. **Clean up todos** - mark completed items
4. **Commit all changes**
5. **Leave system in working state** (don't leave half-finished features)

---

## Emergency Recovery Procedures

### "Everything is Broken"
1. **Stay calm** - The system has multiple recovery points
2. Check git log: `git log --oneline --graph -20`
3. Identify last working commit: `git log --grep="Working"`
4. Compare current to last working: `git diff <commit-hash>`
5. If needed, revert: `git revert <commit-hash>` (NOT `git reset`)

### "Backend won't start"
1. Check logs: `tail -f backend/logs/app.log`
2. Check dependencies: `pip list | grep -E "fastapi|ollama|sqlalchemy"`
3. Check database: `sqlite3 data/spamsmartai.db ".schema"`
4. Check Ollama: `curl http://localhost:11434/api/tags`
5. Check port: `lsof -i :8765`

### "Extension not loading"
1. Open Thunderbird Add-ons debugger
2. Check for JavaScript errors in console
3. Verify manifest.json is valid
4. Check backend connectivity: `curl http://127.0.0.1:8765/health`
5. Reload extension: Remove & re-add

### "Database corrupted"
1. **Do NOT delete database** - You'll lose learned patterns
2. Backup first: `cp data/spamsmartai.db data/spamsmartai.db.backup`
3. Check integrity: `sqlite3 data/spamsmartai.db "PRAGMA integrity_check;"`
4. If corrupted, attempt recovery:
   ```bash
   sqlite3 data/spamsmartai.db.backup
   .dump | sqlite3 data/spamsmartai_recovered.db
   ```
5. If recovery fails, start fresh but save backup for later analysis

### "Classifications are terrible"
1. Check if Ollama is running: `curl http://localhost:11434/api/tags`
2. Check model is downloaded: `ollama list`
3. Verify embeddings are being generated: Check `emails.embedding` column
4. Check pattern count: `SELECT COUNT(*) FROM patterns;`
5. If patterns are low, system needs more feedback
6. Check feedback is being processed: `SELECT COUNT(*) FROM feedback;`

---

## Key Lessons Summary

**From Gravco Voice Control Project:**

1. ✅ **Single Primary Path** - No ambiguity in flow
2. ✅ **Explicit Contracts** - Field names are sacred
3. ✅ **Backward Compatibility** - Support old & new during transitions
4. ✅ **Defensive Parsing** - Never trust AI output
5. ✅ **Session Key Security** - Store authoritative data server-side
6. ✅ **No Silent Failures** - Log everything with context
7. ✅ **Observability** - Diagnostic endpoints & clear logs
8. ✅ **Testable E2E** - Full flow testing after changes
9. ✅ **Fail-Safes** - Graceful degradation at every level
10. ✅ **Resilience Over Cleverness** - Don't simplify "ugly" patterns

**Applied to Thunderbird SpamSmartAI:**
- Local-first architecture eliminates cloud dependencies
- Feedback learning ensures continuous improvement
- Graceful degradation keeps system useful even when components fail
- Clear contracts between extension and backend prevent integration breakage
- Comprehensive testing checklist prevents regressions

---

## Document Status

**This is a living document.** Update it when:
- Architecture changes
- New patterns are discovered
- New failure modes are encountered
- Lessons are learned from production use

**Version History:**
- 1.0 (2025-11-21): Initial version incorporating Gravco lessons

---

**END OF MASTER PLAN**

**Remember: Read this document at the start of EVERY development session.**
