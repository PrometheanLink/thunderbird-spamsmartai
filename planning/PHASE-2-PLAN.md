# Phase 2: Core Intelligence - Implementation Plan

**Date:** 2025-11-21
**Status:** Planning Complete, Ready to Execute
**Estimated Duration:** 3-4 hours focused work

---

## Phase 2 Goal

Transform the rule-based Phase 1 system into an **AI-powered, learning system** that:
- Uses local Ollama LLM for intelligent classification
- Generates embeddings for semantic similarity
- Learns from user feedback to improve over time
- Maintains sender reputation tracking
- Provides robust spam detection with pattern recognition

---

## Prerequisites

### System Requirements
- ✅ Phase 1 complete and tested
- ✅ Backend running on port 8765
- ✅ Database schema in place
- ⏳ **Ollama needs to be installed** (currently missing)
- ⏳ Ollama models need to be downloaded

### Installation Check
```bash
# Check if Ollama is installed
which ollama

# If not installed, need to install it
curl https://ollama.ai/install.sh | sh

# Download required model
ollama pull llama3.2

# Verify Ollama is running
curl http://localhost:11434/api/tags
```

---

## Phase 2 Components

### 1. **Ollama Integration** ⭐ CRITICAL
**Priority:** P0 - Nothing else works without this
**Files to Create/Modify:**
- `/backend/app/ml/ollama_client.py` - NEW
- `/backend/app/ml/__init__.py` - UPDATE

**Implementation:**
```python
# ollama_client.py
class OllamaClient:
    """Wrapper for Ollama API with error handling"""

    def __init__(self, host: str, model: str, timeout: int):
        self.host = host
        self.model = model
        self.timeout = timeout

    async def classify_email(self, email_data: dict) -> dict:
        """
        Classify email using LLM
        Returns: {category, confidence, spam_score, priority, reasoning}
        """
        # Build prompt from email data
        # Call Ollama API
        # Parse response with defensive JSON extraction
        # Return structured result
        pass

    async def health_check(self) -> bool:
        """Check if Ollama is reachable"""
        pass
```

**Key Requirements:**
- ✅ Timeout handling (30s default)
- ✅ Fallback to rules if Ollama fails
- ✅ Defensive JSON parsing (from Gravco lessons)
- ✅ Proper error logging
- ✅ Set `used_fallback_rules: true` when failing

---

### 2. **Embedding Generation** ⭐ CRITICAL
**Priority:** P0 - Needed for similarity matching
**Files to Create:**
- `/backend/app/ml/embedding_generator.py` - NEW

**Implementation:**
```python
# embedding_generator.py
from sentence_transformers import SentenceTransformer

class EmbeddingGenerator:
    """Generate embeddings for emails"""

    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model = SentenceTransformer(model_name)

    def generate_embedding(self, text: str) -> bytes:
        """
        Generate embedding vector from text
        Returns: Pickled numpy array as bytes
        """
        # Combine subject + body
        # Generate embedding
        # Pickle to bytes for storage
        pass

    def similarity(self, embedding1: bytes, embedding2: bytes) -> float:
        """Calculate cosine similarity between embeddings"""
        pass
```

**Key Requirements:**
- ✅ Store embeddings as BLOB in database
- ✅ Generate on email analysis
- ✅ Cache model in memory (don't reload)
- ✅ Handle long texts (truncate if needed)

---

### 3. **Feedback System** ⭐ HIGH PRIORITY
**Priority:** P1 - Core learning mechanism
**Files to Create:**
- `/backend/app/models/feedback.py` - NEW
- `/backend/app/schemas/feedback.py` - NEW
- `/backend/app/services/feedback_service.py` - NEW
- `/backend/app/api/v1/feedback.py` - NEW

**Database Model:**
```python
# models/feedback.py
class Feedback(Base):
    __tablename__ = "feedback"

    id = Column(String, primary_key=True)  # fbk_xxx
    email_id = Column(String, ForeignKey("emails.id"))
    analysis_id = Column(String, ForeignKey("classifications.analysis_id"))

    # Corrections
    corrected_category_id = Column(String, ForeignKey("categories.id"))
    corrected_spam = Column(Boolean)
    corrected_priority_level = Column(String)

    # Notes
    notes = Column(Text)

    # Audit
    created_at = Column(DateTime, default=datetime.utcnow)
```

**API Endpoint:**
```python
# api/v1/feedback.py
@router.post("/api/v1/email/feedback")
async def submit_feedback(request: FeedbackRequest):
    """Accept user corrections and update patterns"""
    # 1. Validate feedback
    # 2. Store feedback record
    # 3. Update patterns (see Pattern Service)
    # 4. Adjust sender reputation
    # 5. Return success
    pass
```

**Key Requirements:**
- ✅ Append-only (never delete feedback)
- ✅ Trigger pattern updates
- ✅ Return updated pattern IDs
- ✅ Match SYSTEM-CONSTANTS.md API contract exactly

---

### 4. **Pattern Learning** ⭐ HIGH PRIORITY
**Priority:** P1 - Makes system intelligent
**Files to Create:**
- `/backend/app/models/pattern.py` - NEW
- `/backend/app/services/pattern_service.py` - NEW

**Database Model:**
```python
# models/pattern.py
class Pattern(Base):
    __tablename__ = "patterns"

    id = Column(String, primary_key=True)  # pat_xxx
    type = Column(String, nullable=False)  # sender_domain | subject_keyword | etc
    pattern_data = Column(Text, nullable=False)  # JSON

    # Predictions
    category_id = Column(String, ForeignKey("categories.id"))
    spam_indicator = Column(Boolean, default=False)
    priority_indicator = Column(String)

    # Learning metrics
    confidence_weight = Column(Float, default=0.5)
    match_count = Column(Integer, default=0)
    correct_count = Column(Integer, default=0)
    incorrect_count = Column(Integer, default=0)

    last_matched = Column(DateTime)
```

**Pattern Service Logic:**
```python
# services/pattern_service.py
class PatternService:

    async def extract_patterns(self, email, feedback):
        """Extract patterns from corrected classification"""
        # 1. Sender domain pattern
        # 2. Subject keywords
        # 3. Body themes
        # Return list of patterns
        pass

    async def update_pattern_weights(self, pattern_id, was_correct: bool):
        """Adjust pattern confidence based on accuracy"""
        if was_correct:
            weight = min(weight + 0.05, 0.95)
            correct_count += 1
        else:
            weight = max(weight - 0.03, 0.3)
            incorrect_count += 1
        pass

    async def match_patterns(self, email) -> List[Pattern]:
        """Find patterns matching this email"""
        # Check sender domain
        # Check subject keywords
        # Return matched patterns sorted by confidence
        pass
```

**Key Requirements:**
- ✅ Start patterns at 0.5 confidence
- ✅ Increment on correct: +0.05 (max 0.95)
- ✅ Decrement on incorrect: -0.03 (min 0.3)
- ✅ Track match/correct/incorrect counts
- ✅ Use patterns in classification scoring

---

### 5. **Sender Reputation** ⭐ MEDIUM PRIORITY
**Priority:** P2 - Enhances accuracy
**Files to Create:**
- `/backend/app/services/sender_service.py` - NEW

**Service Logic:**
```python
# services/sender_service.py
class SenderService:

    async def track_sender(self, email, classification, feedback=None):
        """Create or update sender record"""
        # Get or create sender
        # Update counts (email_count, spam_count)
        # Calculate spam_rate = spam_count / email_count
        # Update avg_priority_score
        # Update first_seen / last_seen
        pass

    async def get_sender_reputation(self, email_address) -> float:
        """Get sender reputation score (0.0 - 1.0)"""
        # High spam_rate = low reputation
        # High priority emails = high reputation
        # is_trusted = maximum reputation
        # is_blocked = minimum reputation
        pass
```

**Key Requirements:**
- ✅ Create sender on first email
- ✅ Update stats on every email
- ✅ Use reputation in priority scoring
- ✅ Track spam_rate accurately

---

### 6. **Enhanced Classification Service**
**Priority:** P0 - Ties everything together
**Files to Modify:**
- `/backend/app/api/v1/email.py` - UPDATE
- `/backend/app/services/classification_service.py` - NEW

**New Classification Flow:**
```python
# services/classification_service.py
class ClassificationService:

    def __init__(self):
        self.ollama = OllamaClient(...)
        self.embeddings = EmbeddingGenerator()
        self.patterns = PatternService()
        self.senders = SenderService()

    async def classify_email(self, email_data: dict):
        """Full classification pipeline"""

        # 1. Generate embedding
        embedding = self.embeddings.generate_embedding(email_data)

        # 2. Find similar emails (top 5)
        similar = await self.find_similar_emails(embedding)

        # 3. Match learned patterns
        patterns = await self.patterns.match_patterns(email_data)

        # 4. Get sender reputation
        sender_rep = await self.senders.get_sender_reputation(email_data['from'])

        # 5. Call Ollama for AI classification
        try:
            llm_result = await self.ollama.classify_email(email_data)
        except Exception as e:
            logger.warning(f"Ollama failed: {e}")
            llm_result = None
            used_fallback_rules = True

        # 6. Combine all signals
        final_classification = self.combine_signals(
            llm_result=llm_result,
            patterns=patterns,
            similar_emails=similar,
            sender_reputation=sender_rep
        )

        # 7. Store email + classification
        # 8. Track sender
        # 9. Return result

        return final_classification
```

**Key Requirements:**
- ✅ Graceful degradation (Ollama fails → rules)
- ✅ Combine multiple signals intelligently
- ✅ Set flags properly (used_fallback_rules, partial_results)
- ✅ Log timing for diagnostics

---

## Implementation Order

### Stage 1: Foundation (1-2 hours)
1. ✅ **Install Ollama** + download llama3.2 model
2. ✅ **Create Ollama client** with health check
3. ✅ **Test Ollama** with simple classification
4. ✅ **Create Embedding generator**
5. ✅ **Test embeddings** on sample text

### Stage 2: Data Models (30 mins)
6. ✅ **Create Feedback model**
7. ✅ **Create Pattern model**
8. ✅ **Run migration/recreate DB** to add new tables

### Stage 3: Services (1-2 hours)
9. ✅ **Create Pattern service** with extraction logic
10. ✅ **Create Sender service** with reputation tracking
11. ✅ **Create Feedback service** to tie it all together
12. ✅ **Update Classification service** with full pipeline

### Stage 4: API & Testing (30 mins)
13. ✅ **Add feedback endpoint** to API
14. ✅ **Update email analysis** to use new pipeline
15. ✅ **Test end-to-end** with real emails
16. ✅ **Test feedback** → pattern learning cycle

---

## Testing Plan

### Unit Tests
```bash
# Test Ollama client
pytest backend/tests/unit/test_ollama_client.py

# Test embedding generation
pytest backend/tests/unit/test_embeddings.py

# Test pattern matching
pytest backend/tests/unit/test_pattern_service.py
```

### Integration Tests
```bash
# Test full classification pipeline
curl -X POST http://127.0.0.1:8765/api/v1/email/analyze \
  -H "Content-Type: application/json" \
  -d @test_email.json

# Test feedback submission
curl -X POST http://127.0.0.1:8765/api/v1/email/feedback \
  -H "Content-Type: application/json" \
  -d @test_feedback.json

# Verify pattern was created
SELECT * FROM patterns ORDER BY created_at DESC LIMIT 1;

# Send similar email, verify it uses learned pattern
```

### End-to-End Test
1. Send email with "invoice" subject
2. System classifies as Finance (via Ollama)
3. User corrects to Personal via feedback
4. Pattern created: subject contains "invoice" → Personal
5. Send another email with "invoice"
6. System now classifies as Personal (using learned pattern)
7. ✅ Learning verified!

---

## Success Criteria

### Phase 2 is complete when:
- ✅ Ollama is integrated and classifying emails
- ✅ Embeddings are generated and stored
- ✅ Feedback endpoint accepts corrections
- ✅ Patterns are extracted and applied
- ✅ Sender reputation is tracked
- ✅ Classification combines all signals
- ✅ System learns from user feedback
- ✅ Graceful degradation works (Ollama down → rules)
- ✅ All endpoints match SYSTEM-CONSTANTS.md specification
- ✅ End-to-end test passes (see above)

---

## Risk Mitigation

### Risk 1: Ollama Not Available
**Mitigation:** Implement robust fallback to rule-based classification
**Status:** Already planned in design

### Risk 2: Embedding Generation Too Slow
**Mitigation:**
- Use async/background processing
- Cache embeddings
- Use smaller model if needed (all-MiniLM-L6-v2 is already small)

### Risk 3: Pattern Matching Too Aggressive
**Mitigation:**
- Start with conservative confidence (0.5)
- Require multiple matches before high confidence
- Allow patterns to decay over time (future)

### Risk 4: JSON Parsing from Ollama
**Mitigation:** Use defensive regex extraction (Gravco pattern)
**Code:**
```python
json_pattern = r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}'
match = re.search(json_pattern, llm_response, re.DOTALL)
```

---

## Performance Targets

| Operation | Target | Notes |
|-----------|--------|-------|
| Ollama classification | < 1.5s | With 30s timeout |
| Embedding generation | < 500ms | all-MiniLM-L6-v2 is fast |
| Pattern matching | < 100ms | Database indexed |
| Similarity search | < 200ms | BLOB unpickling + cosine |
| **Total analysis** | **< 2.5s** | Including all steps |

---

## File Checklist

### New Files to Create (10 files)
- [ ] `/backend/app/ml/ollama_client.py`
- [ ] `/backend/app/ml/embedding_generator.py`
- [ ] `/backend/app/models/feedback.py`
- [ ] `/backend/app/models/pattern.py`
- [ ] `/backend/app/schemas/feedback.py`
- [ ] `/backend/app/services/classification_service.py`
- [ ] `/backend/app/services/feedback_service.py`
- [ ] `/backend/app/services/pattern_service.py`
- [ ] `/backend/app/services/sender_service.py`
- [ ] `/backend/app/api/v1/feedback.py`

### Files to Modify (2 files)
- [ ] `/backend/app/api/v1/email.py` - Use ClassificationService
- [ ] `/backend/app/main.py` - Add feedback router

---

## Next Steps

### Immediate Actions
1. **Verify Ollama status** - Is it installed?
2. If not, **install Ollama** and download model
3. **Start with Stage 1** (Ollama + Embeddings)
4. Work through stages systematically

### Before Starting
- ✅ Phase 1 complete
- ✅ Database recreated with indexes
- ✅ Backend running and tested
- ⏳ **Check Ollama installation**

---

**Ready to begin Phase 2 implementation!**

**Estimated completion:** 3-4 hours of focused work
**Complexity:** Medium-High (ML integration, learning logic)
**Risk:** Low (good fallbacks, well-planned)

