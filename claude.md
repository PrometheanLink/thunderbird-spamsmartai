# Thunderbird SpamSmartAI - Development Guide

## Project Overview
An intelligent email management system for Thunderbird using local AI (Ollama) with continuous learning from user feedback.

## Core Features
1. **Smart Categorization** - Context-aware email sorting
2. **Spam Detection** - Advanced filtering with user corrections
3. **Feedback Learning** - System improves from every user interaction
4. **Priority Scoring** - Intelligent importance ranking
5. **Action Extraction** - Detect tasks, meetings, deadlines
6. **Auto-Response Suggestions** - Draft replies for review

## Architecture

### Components
```
thunderbird-spamsmartai/
├── planning/           # Project documentation, roadmap, design docs
├── backend/            # Python FastAPI service
│   ├── app/
│   │   ├── api/       # API endpoints
│   │   ├── core/      # Configuration, utilities
│   │   ├── models/    # Database models
│   │   ├── services/  # Business logic
│   │   └── ml/        # AI/ML integration (Ollama, embeddings)
│   └── tests/         # Backend tests
├── extension/          # Thunderbird MailExtension
│   ├── src/
│   │   ├── background/  # Background scripts
│   │   ├── content/     # Content scripts
│   │   ├── ui/          # UI components
│   │   └── api/         # API client for backend
│   ├── icons/           # Extension icons
│   └── _locales/        # Internationalization
├── database/
│   ├── schemas/         # Database schema definitions
│   └── migrations/      # Migration scripts
├── docs/                # User and developer documentation
├── tests/
│   └── integration/     # End-to-end tests
└── config/              # Configuration files
```

### Technology Stack

**Backend:**
- Python 3.11+
- FastAPI - Modern web framework
- SQLAlchemy - ORM for database
- SQLite - Local database
- Ollama - Local LLM inference
- Sentence-Transformers - Email embeddings
- Pydantic - Data validation

**Extension:**
- JavaScript ES6+
- Thunderbird MailExtension API
- WebExtension APIs

**AI/ML:**
- Ollama (Llama 3, Mistral, etc.)
- Sentence-BERT for semantic similarity
- Custom feedback learning pipeline

## Data Flow

### Email Processing Pipeline
```
1. New Email → Thunderbird
2. Extension intercepts → Sends to Backend API
3. Backend:
   a. Extract features (sender, subject, body, thread)
   b. Generate embedding
   c. Query learned patterns
   d. Run Ollama inference
   e. Combine: AI + patterns + similarity
   f. Return: category, spam score, priority, actions
4. Extension:
   a. Display suggestions in UI
   b. Apply auto-actions (if confidence high)
   c. Wait for user feedback
5. User Feedback:
   a. Correct/Incorrect → Backend
   b. Backend updates patterns
   c. Reinforcement learning cycle
```

### Feedback Learning System
```sql
-- When user corrects a classification:
1. Store feedback (email_id, correct_category, notes)
2. Extract patterns:
   - Sender domain/address patterns
   - Subject line keywords
   - Body content themes
   - Time patterns
   - Thread context
3. Update pattern weights:
   - Increase confidence for correct patterns
   - Decrease for incorrect patterns
4. Regenerate embeddings for pattern matching
5. Next similar email uses updated knowledge
```

## Database Schema

### Core Tables
- `emails` - Email metadata and embeddings
- `categories` - User-defined categories (hierarchical)
- `classifications` - AI predictions with confidence
- `feedback` - User corrections and notes
- `patterns` - Learned classification patterns
- `senders` - Sender reputation and history
- `action_items` - Extracted tasks/meetings

## API Endpoints

### Email Processing
- `POST /api/v1/email/analyze` - Analyze new email
- `POST /api/v1/email/feedback` - Submit user feedback
- `GET /api/v1/email/{id}/classification` - Get classification

### Categories
- `GET /api/v1/categories` - List all categories
- `POST /api/v1/categories` - Create category
- `PUT /api/v1/categories/{id}` - Update category

### Learning
- `GET /api/v1/patterns` - View learned patterns
- `POST /api/v1/patterns/retrain` - Trigger retraining
- `GET /api/v1/stats` - Learning statistics

### Configuration
- `GET /api/v1/config` - Get settings
- `PUT /api/v1/config` - Update settings

## Extension UI Components

### Message List Integration
- Priority badge (⭐ High, Medium, Low)
- Category tag (color-coded)
- Quick actions bar

### Message Detail View
- Classification panel
- Feedback buttons (✓ ✗ 🗑️ 📝)
- Suggested actions
- Draft response preview

### Settings Panel
- Category management
- AI model selection
- Auto-action thresholds
- Privacy settings

## Development Phases

### Phase 1: Foundation (MVP)
- [x] Project structure
- [ ] Database schema
- [ ] FastAPI backend skeleton
- [ ] Ollama integration
- [ ] Basic email analysis
- [ ] Thunderbird extension skeleton
- [ ] Extension ↔ Backend communication

### Phase 2: Core Features
- [ ] Smart categorization
- [ ] Spam detection
- [ ] Feedback UI
- [ ] Pattern learning engine
- [ ] Basic auto-actions

### Phase 3: Advanced Features
- [ ] Priority scoring
- [ ] Action extraction
- [ ] Draft responses
- [ ] Batch processing
- [ ] Performance optimization

### Phase 4: Polish
- [ ] User documentation
- [ ] Settings UI
- [ ] Statistics dashboard
- [ ] Export/import patterns
- [ ] Multi-account support

## Configuration

### Backend Config (`config/backend.yaml`)
```yaml
ollama:
  host: http://localhost:11434
  model: llama3.2
  timeout: 30

database:
  path: ./data/spamsmartai.db

server:
  host: localhost
  port: 8765

ml:
  embedding_model: all-MiniLM-L6-v2
  confidence_threshold: 0.75
  batch_size: 10
```

### Extension Config (`extension/config.json`)
```json
{
  "backend_url": "http://localhost:8765",
  "auto_categorize": true,
  "auto_spam_threshold": 0.9,
  "show_confidence_scores": true
}
```

## Security Considerations

- All processing local (no external API calls)
- Email content never leaves machine
- SQLite database encrypted at rest (optional)
- Extension permissions: minimal required
- No tracking or telemetry

## Performance Targets

- Email analysis: < 2 seconds
- Feedback processing: < 500ms
- Pattern update: < 1 second
- Extension UI: < 100ms response

## Testing Strategy

### Backend Tests
- Unit tests for each service
- Integration tests for API
- ML pipeline tests
- Database migration tests

### Extension Tests
- MailExtension API mocking
- UI component tests
- Integration with mock backend

### E2E Tests
- Full email processing flow
- Feedback learning validation
- Multi-email batch testing

## Getting Started

1. **Prerequisites:**
   - Python 3.11+
   - Node.js 18+
   - Ollama installed
   - Thunderbird 115+

2. **Backend Setup:**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   python -m app.main
   ```

3. **Extension Setup:**
   ```bash
   cd extension
   npm install
   npm run build
   # Load in Thunderbird: Tools → Add-ons → Debug Add-ons → Load Temporary Add-on
   ```

## Resources

- [Thunderbird MailExtension API](https://webextension-api.thunderbird.net/)
- [Ollama Documentation](https://ollama.ai/docs)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Sentence Transformers](https://www.sbert.net/)

## Notes for AI Development Sessions

- **Read MASTER-PLAN.md first** if it exists in planning/
- **Check SESSION-HANDOFF** for context from previous sessions
- **Update todos** as work progresses
- **Document decisions** in planning/decisions.md
- **Log issues** in planning/issues.md

## Contact & Contribution

This is a personal project for Prometheus. Future: potential open source release.
