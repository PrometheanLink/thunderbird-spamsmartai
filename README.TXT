Skip to content
Chat history
You said:
I am going to build a python based email ai powered intelligent learning email management system | # Thunderbird SpamSmartAI - Development Guide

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



### Feedback Learning System

sql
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



## Database Schema

### Core Tables
- emails - Email metadata and embeddings
- categories - User-defined categories (hierarchical)
- classifications - AI predictions with confidence
- feedback - User corrections and notes
- patterns - Learned classification patterns
- senders - Sender reputation and history
- action_items - Extracted tasks/meetings

## API Endpoints

### Email Processing
- POST /api/v1/email/analyze - Analyze new email
- POST /api/v1/email/feedback - Submit user feedback
- GET /api/v1/email/{id}/classification - Get classification

### Categories
- GET /api/v1/categories - List all categories
- POST /api/v1/categories - Create category
- PUT /api/v1/categories/{id} - Update category

### Learning
- GET /api/v1/patterns - View learned patterns
- POST /api/v1/patterns/retrain - Trigger retraining
- GET /api/v1/stats - Learning statistics

### Configuration
- GET /api/v1/config - Get settings
- PUT /api/v1/config - Update settings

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

### Backend Config (config/backend.yaml)

yaml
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



### Extension Config (extension/config.json)

json
{
  "backend_url": "http://localhost:8765",
  "auto_categorize": true,
  "auto_spam_threshold": 0.9,
  "show_confidence_scores": true
}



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
   

bash
   cd backend
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   python -m app.main



3. **Extension Setup:**
   

bash
   cd extension
   npm install
   npm run build
   # Load in Thunderbird: Tools → Add-ons → Debug Add-ons → Load Temporary Add-on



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

This is a personal project for Prometheus = Walter. Future: potential open source release. | And I want to build into it the same kind of planning and resilience that was baked into the troubleshooting revealed into the code when I was forced to rebuild the voice to product plugin twice. Summary of project  lessons I want to bake into (the resilience of the code aspect - many fail-safes) # Gravco Voice Control - Critical Project Documentation

**⚠️ WARNING: This codebase is FRAGILE. Read this entire document before making ANY changes.**

This document was created after 3 intensive 18-hour days of building, breaking, and rebuilding this voice-to-product system. Every detail here matters.

---

## Table of Contents
1. [Architecture Overview](#architecture-overview)
2. [Critical Data Flow](#critical-data-flow)
3. [The Voice Upload Pipeline (Step-by-Step)](#the-voice-upload-pipeline)
4. [Frontend-Backend Communication](#frontend-backend-communication)
5. [What Works and WHY](#what-works-and-why)
6. [What BREAKS It (Critical Pitfalls)](#what-breaks-it)
7. [Key Files and Their Roles](#key-files-and-their-roles)
8. [Code-Specific Implementation Details](#code-specific-implementation-details)
9. [Known Issues and Limitations](#known-issues-and-limitations)
10. [Testing Checklist](#testing-checklist)

---

## Architecture Overview

### The Two Rendering Paths (CRITICAL DISTINCTION)

This plugin has **TWO COMPLETELY DIFFERENT** ways the voice upload interface can be rendered:

#### Path 1: Direct Template Loading (NOT USED)
- **File:** piedmont-product-manager.php lines 472-532
- **Function:** handle_product_manager_page()
- **Trigger:** template_redirect hook
- **Loads:** templates/voice-upload.php directly
- **Problem:** Uses exit; at line 512, which bypasses wp_footer()
- **Result:** wp_localize_script() never runs, scripts don't enqueue properly
- **Status:** ⛔ THIS PATH DOES NOT WORK for the shortcode-based voice upload

#### Path 2: Shortcode Rendering (CURRENTLY WORKING ✅)
- **File:** includes/class-shortcode-handler.php
- **Shortcode:** [piedmont_product_manager]
- **Function:** render_product_manager() lines 22-69
- **Trigger:** WordPress shortcode on a page
- **Renders:** Inline HTML within shortcode method
- **Loads scripts via:** wp_enqueue_scripts hook (line 16)
- **Result:** Proper WordPress rendering, wp_footer() runs, scripts enqueue correctly
- **Status:** ✅ THIS IS THE WORKING PATH

**⚠️ CRITICAL:** Do NOT try to "fix" the template loading path. The shortcode path is the correct implementation.

---

## Critical Data Flow

### Complete Voice Upload Flow (Every Step Matters)

1. USER RECORDS VOICE
   ↓
2. JAVASCRIPT CONVERTS TO BASE64
   ↓
3. AJAX REQUEST WITH BASE64 DATA
   ↓
4. PHP VALIDATES & DECODES BASE64
   ↓
5. WHISPER TRANSCRIPTION
   ↓
6. GPT-4 PARSING
   ↓
7. STORE IN TRANSIENT + RETURN DATA
   ↓
8. FRONTEND DISPLAYS PREVIEW
   ↓
9. USER CONFIRMS
   ↓
10. CREATE WOOCOMMERCE PRODUCT



**Each step has critical failure points documented below.**

---

## The Voice Upload Pipeline

### Step 1: Page Load and Script Initialization

**WHERE:** includes/class-shortcode-handler.php

**Lines 509-564:** maybe_enqueue_assets() and enqueue_assets()

php
public function maybe_enqueue_assets() {
    global $post;
    if (is_a($post, 'WP_Post') && has_shortcode($post->post_content, 'piedmont_product_manager')) {
        $this->enqueue_assets();
    }
}



**CRITICAL:** This checks for the shortcode BEFORE enqueueing. If you change the shortcode name, update it here too.

**Lines 558-562:** Script localization - THE MOST CRITICAL PART

php
wp_localize_script('ppm-voice-recorder', 'ppm_voice', array(
    'ajax_url' => admin_url('admin-ajax.php'),  // NOTE: ajax_url NOT ajaxurl
    'nonce' => wp_create_nonce('ppm_voice_nonce'),
    'max_duration' => 120
));



**⚠️ FRAGILE POINT #1:** The property name is ajax_url (with underscore), but the old code expected ajaxurl (no underscore). The shortcode JavaScript handles BOTH:

javascript
// Line 422 of class-shortcode-handler.php
url: ppm_voice ? ppm_voice.ajax_url : pbu_ajax.ajaxurl,



This fallback is intentional. Don't "clean it up" or you'll break it.

### Step 2: Voice Recording

**WHERE:** includes/class-shortcode-handler.php lines 356-404

**MediaRecorder API Usage:**

javascript
const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
mediaRecorder = new MediaRecorder(stream);

audioChunks = [];
mediaRecorder.ondataavailable = event => {
    audioChunks.push(event.data);
};



**⚠️ FRAGILE POINT #2:** The audioChunks array is MODULE-SCOPED. If you wrap this code in a different scope, the chunks won't be accessible when uploading.

**Line 367:** Creates audio blob as audio/webm

javascript
const audioBlob = new Blob(audioChunks, { type: 'audio/webm' });



**⚠️ FRAGILE POINT #3:** The MIME type MUST be in the whitelist at includes/voice/class-pbu-voice-ajax.php:164

### Step 3: Convert to Base64 and Upload

**WHERE:** includes/class-shortcode-handler.php lines 413-457

**Lines 414-418:** Base64 conversion

javascript
const audioBlob = new Blob(audioChunks, { type: 'audio/webm' });
const reader = new FileReader();

reader.onloadend = function() {
    const base64Audio = reader.result.split(',')[1];  // CRITICAL: Split to remove data URL prefix



**⚠️ FRAGILE POINT #4:** The split(',')[1] is ESSENTIAL. It removes the data:audio/webm;base64, prefix. The backend expects pure base64, but it also has fallback handling.

**Lines 421-457:** AJAX request to backend

javascript
$.ajax({
    url: ppm_voice ? ppm_voice.ajax_url : pbu_ajax.ajaxurl,
    type: 'POST',
    data: {
        action: 'ppm_upload_voice',  // CRITICAL: Must match backend handler
        nonce: ppm_voice ? ppm_voice.nonce : pbu_ajax.nonce,
        audio_data: base64Audio,
        audio_type: 'audio/webm'
    },



**⚠️ FRAGILE POINT #5:** The action name ppm_upload_voice MUST match the WordPress AJAX hook registration in piedmont-product-manager.php:147

### Step 4: Backend Receives Audio

**WHERE:** piedmont-product-manager.php lines 145-156

php
// AJAX handlers - Voice (NEW)
if (PPM_VOICE_ENABLED) {
    add_action('wp_ajax_ppm_upload_voice', [$this, 'handle_voice_upload']);
    add_action('wp_ajax_ppm_confirm_voice', [$this, 'handle_voice_confirm']);
    add_action('wp_ajax_ppm_preview_voice', [$this, 'get_voice_preview']);

    // Backward compatibility
    add_action('wp_ajax_pbu_upload_voice', [$this, 'handle_voice_upload']);
    add_action('wp_ajax_pbu_confirm_voice', [$this, 'handle_voice_confirm']);
    add_action('wp_ajax_pbu_preview_voice', [$this, 'get_voice_preview']);
}



**⚠️ FRAGILE POINT #6:** Both ppm_* and pbu_* prefixes are registered for backward compatibility. Don't remove the pbu_* versions or old JavaScript will break.

**Lines 246-253:** Handler instantiation

php
public function handle_voice_upload() {
    if (!PPM_VOICE_ENABLED || !class_exists('PBU_Voice_Ajax')) {
        wp_send_json_error(['message' => __('Voice upload not available', 'piedmont-product-manager')]);
        return;
    }
    $ajax = new PBU_Voice_Ajax();  // CRITICAL: Fresh instance each time
    $ajax->handle_voice_upload();
}



**⚠️ FRAGILE POINT #7:** A NEW instance of PBU_Voice_Ajax is created each time. Don't try to "optimize" by storing it as a class property - the session state needs to be fresh.

### Step 5: Base64 Validation and Decoding

**WHERE:** includes/voice/class-pbu-voice-ajax.php lines 113-169

**Lines 124-145:** Retrieve and validate base64 data

php
$base64_data = isset($_POST['audio_data']) ? $_POST['audio_data'] : '';
if (empty($base64_data)) {
    wp_send_json_error(array('message' => __('No audio data received', 'piedmont-product-manager')));
}

// CRITICAL: Handle data URLs
if (strpos($base64_data, 'data:') === 0) {
    $parts = explode(',', $base64_data, 2);
    $base64_data = isset($parts[1]) ? $parts[1] : '';
    if (empty($base64_data)) {
        return new WP_Error('invalid_base64', __('Invalid audio data format', 'piedmont-product-manager'));
    }
}



**⚠️ FRAGILE POINT #8:** The code handles BOTH formats:
- Pure base64: JVBERi0xLj...
- Data URL: data:audio/webm;base64,JVBERi0xLj...

The frontend sends pure base64 (after split(',')), but this fallback exists for safety. Don't remove it.

**Lines 146-152:** Base64 validation

php
// Remove whitespace and validate base64
$base64_data = preg_replace('/\s+/', '', $base64_data);

// Validate it's actually base64
if (!preg_match('/^[a-zA-Z0-9\/\r\n+]*={0,2}$/', $base64_data)) {
    return new WP_Error('invalid_base64', __('Invalid base64 encoding', 'piedmont-product-manager'));
}



**⚠️ FRAGILE POINT #9:** The regex /^[a-zA-Z0-9\/\r\n+]*={0,2}$/ is intentionally permissive - it allows newlines and padding. Don't "tighten" it or valid data will be rejected.

**Lines 157-160:** Create audio data structure

php
$audio_data = array(
    'data' => $validated_data,
    'type' => isset($_POST['audio_type']) ? sanitize_text_field($_POST['audio_type']) : 'audio/webm',
    'size' => strlen(base64_decode($validated_data))
);



**⚠️ FRAGILE POINT #10:** The 'type' defaults to 'audio/webm' if not provided, but must be in the whitelist.

### Step 6: OpenAI Whisper Transcription

**WHERE:** includes/voice/class-pbu-voice-handler.php lines 40-50

php
// Transcribe audio
$transcriber = new PBU_Voice_Transcriber();
$transcript = $transcriber->transcribe($audio_data);

if (is_wp_error($transcript)) {
    error_log('Transcription failed: ' . $transcript->get_error_message());
    return $transcript;
}

error_log('[VOICE DEBUG] Transcript: ' . $transcript);



**WHERE:** includes/voice/class-pbu-voice-transcriber.php lines 27-101

**Lines 42-51:** Save audio to temporary file

php
$temp_file = tempnam(sys_get_temp_dir(), 'voice_');
$audio_file = $temp_file . '.webm';
rename($temp_file, $audio_file);

$audio_binary = base64_decode($audio_data['data']);
if (file_put_contents($audio_file, $audio_binary) === false) {
    return new WP_Error('file_write_error', __('Failed to write audio file', 'piedmont-product-manager'));
}



**⚠️ FRAGILE POINT #11:** The temporary file extension MUST match the audio type. The code uses .webm hardcoded, but should ideally derive from $audio_data['type'].

**Lines 58-81:** OpenAI API call

php
try {
    $client = OpenAI::client($api_key);

    $response = $client->audio()->transcribe([
        'model' => 'whisper-1',
        'file' => fopen($audio_file, 'r'),
        'response_format' => 'text',
    ]);

    $transcript = is_string($response) ? $response : $response->text;



**⚠️ FRAGILE POINT #12:** The OpenAI client library can return EITHER a string OR an object with a ->text property. The code handles both, don't "simplify" it.

**Lines 88-93:** Cleanup

php
} catch (\Throwable $e) {
    error_log('Whisper transcription error: ' . $e->getMessage());
    @unlink($audio_file);
    return new WP_Error('transcription_error', sprintf(__('Transcription failed: %s', 'piedmont-product-manager'), $e->getMessage()));
}



**⚠️ FRAGILE POINT #13:** The catch block uses \Throwable not Exception. This is CRITICAL because the OpenAI library can throw PHP Errors, not just Exceptions. Don't change it to Exception.

### Step 7: GPT-4 Product Parsing

**WHERE:** includes/voice/class-pbu-voice-handler.php lines 52-65

php
// Parse transcript to product data
$parser = new PBU_Voice_Parser();
$product_data = $parser->parse_transcript($transcript);

if (is_wp_error($product_data)) {
    error_log('Parsing failed: ' . $product_data->get_error_message());
    return $product_data;
}



**WHERE:** includes/voice/class-pbu-voice-parser.php lines 27-194

**Lines 45-94:** GPT-4 prompt construction

php
$system_prompt = "You are a product data extraction assistant. Extract product information from voice transcriptions and return it as JSON.

Required fields:
- name (string): Product name
- regular_price (number): Price in USD
- description (string): Product description
- stock_quantity (integer): Available stock
- categories (array of strings): Product categories
- sku (string, optional): Product SKU

Return ONLY valid JSON, no other text.";

$user_prompt = "Extract product data from this transcription:\n\n" . $transcript;



**⚠️ FRAGILE POINT #14:** The GPT prompt is VERY specific. Changes to this prompt can drastically affect parsing accuracy. The current prompt works ~80% of the time but struggles with prices.

**Lines 96-117:** OpenAI GPT-4 call

php
$response = $client->chat()->create([
    'model' => 'gpt-4o-mini',
    'messages' => [
        ['role' => 'system', 'content' => $system_prompt],
        ['role' => 'user', 'content' => $user_prompt],
    ],
    'temperature' => 0.3,
    'max_tokens' => 500,
]);

$content = $response->choices[0]->message->content;



**⚠️ FRAGILE POINT #15:** The temperature is set to 0.3 for consistency. Don't increase it or responses become unpredictable. Don't decrease it below 0.2 or it becomes too rigid.

**Lines 125-157:** JSON parsing and validation

php
// Try to extract JSON from response
$json_pattern = '/\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}/s';
if (preg_match($json_pattern, $content, $matches)) {
    $json_str = $matches[0];
    $parsed = json_decode($json_str, true);



**⚠️ FRAGILE POINT #16:** The regex extracts JSON from GPT's response because sometimes GPT adds explanatory text. Don't remove this - GPT doesn't always return pure JSON despite being told to.

**Lines 159-184:** Price parsing fallbacks

php
// Validate and normalize data
if (isset($parsed['regular_price'])) {
    // Remove currency symbols and convert to float
    $price = $parsed['regular_price'];
    if (is_string($price)) {
        $price = preg_replace('/[^0-9.]/', '', $price);
    }
    $parsed['regular_price'] = floatval($price);
}



**⚠️ FRAGILE POINT #17:** Price parsing has multiple fallbacks because GPT can return prices in many formats: "$5", "5.00", "5 dollars", etc. All are normalized to float.

### Step 8: Store in Transient and Return Response

**WHERE:** includes/voice/class-pbu-voice-ajax.php lines 190-209

**Lines 190-191:** Store in transient (security measure)

php
set_transient('ppm_voice_session_' . $user_id . '_' . $session_key, $result, 600);



**⚠️ FRAGILE POINT #18:** The transient key format is CRITICAL: ppm_voice_session_{user_id}_{session_key}. The confirm handler expects this exact format. Don't change it.

**Lines 193-209:** Format response for frontend

php
$product_data = isset($result['parsed_data']) ? $result['parsed_data'] : array();

// Return data in format expected by shortcode frontend
wp_send_json_success(array(
    'session_key' => $session_key,
    'transcript' => isset($result['transcript']) ? $result['transcript'] : '',
    'product' => array(
        'name' => isset($product_data['name']) ? $product_data['name'] : '',
        'price' => isset($product_data['regular_price']) ? $product_data['regular_price'] : '0.00',
        'stock' => isset($product_data['stock_quantity']) ? $product_data['stock_quantity'] : '0',
        'description' => isset($product_data['description']) ? $product_data['description'] : '',
        'category' => isset($product_data['categories']) ? implode(', ', $product_data['categories']) : '',
        'sku' => isset($product_data['sku']) ? $product_data['sku'] : ''
    ),
    'message' => __('Voice processed successfully', 'piedmont-product-manager')
));



**⚠️ FRAGILE POINT #19:** The response structure MUST match what the frontend expects:
- response.data.transcript - Used at line 432 of shortcode handler
- response.data.product - Used at line 435
- response.data.session_key - Used at line 449 (stored for later)

**⚠️ FRAGILE POINT #20:** Note that parsed_data['regular_price'] is mapped to product['price'] (no "regular_" prefix). The frontend expects price, not regular_price.

### Step 9: Frontend Displays Preview

**WHERE:** includes/class-shortcode-handler.php lines 430-450

**Lines 432-433:** Display transcript

javascript
if (response.success) {
    $('#ppm-transcript-text').text(response.data.transcript);



**Lines 435-449:** Display product preview

javascript
if (response.data.product) {
    $('#ppm-product-preview').show();
    var product = response.data.product;
    $('#ppm-product-details').html(`
        <table>
            <tr><td>Product Name:</td><td>${product.name || 'Unknown'}</td></tr>
            <tr><td>Price:</td><td>$${product.price || '0.00'}</td></tr>
            <tr><td>Stock:</td><td>${product.stock || '0'}</td></tr>
            <tr><td>Description:</td><td>${product.description || ''}</td></tr>
        </table>
    `);

    // Store product data and session key for confirmation
    $('#ppm-confirm-product').data('product', product);
    $('#ppm-confirm-product').data('session_key', response.data.session_key);
}



**⚠️ FRAGILE POINT #21:** Lines 448-449 store BOTH the product data AND the session_key on the button using jQuery's .data() method. BOTH are required for product creation. Don't store only one.

### Step 10: User Confirms and Product is Created

**WHERE:** includes/class-shortcode-handler.php lines 464-492

**Lines 465-471:** Retrieve stored data from button

javascript
$('#ppm-confirm-product').on('click', function() {
    var productData = $(this).data('product');
    var sessionKey = $(this).data('session_key');
    if (!productData || !sessionKey) {
        alert('Missing product data or session key');
        return;
    }



**⚠️ FRAGILE POINT #22:** The validation checks for BOTH. If you add session_key to the response but forget to store it on the button (line 449), this will fail with the alert.

**Lines 475-483:** AJAX request to create product

javascript
$.ajax({
    url: ppm_voice ? ppm_voice.ajax_url : pbu_ajax.ajaxurl,
    type: 'POST',
    data: {
        action: 'ppm_confirm_voice',
        nonce: ppm_voice ? ppm_voice.nonce : pbu_ajax.nonce,
        session_key: sessionKey,  // CRITICAL: Must be sent
        voice_data: JSON.stringify(productData)
    },



**⚠️ FRAGILE POINT #23:** Both session_key and voice_data are sent. The backend retrieves the original parsed data using the session_key (from the transient), NOT from voice_data. The voice_data is redundant but kept for backward compatibility.

**WHERE:** includes/voice/class-pbu-voice-ajax.php lines 212-291

**Lines 224-237:** Retrieve session data

php
$session_key = isset($_POST['session_key']) ? sanitize_text_field($_POST['session_key']) : '';

if (empty($session_key)) {
    wp_send_json_error(array(
        'message' => __('Session key missing. Please process the voice recording again.', 'piedmont-product-manager')
    ));
}

// Retrieve original data from transient
$session_data = get_transient('ppm_voice_session_' . $user_id . '_' . $session_key);
if (!$session_data) {
    wp_send_json_error(array(
        'message' => __('Session expired. Please process the voice recording again.', 'piedmont-product-manager')
    ));
}



**⚠️ FRAGILE POINT #24:** The transient expires after 10 minutes (600 seconds, set at line 191). If a user waits too long, their session expires. Don't reduce this timeout.

**Lines 239-258:** Call handler to create product

php
$result = $this->handler->create_product_from_voice($session_data);

if (is_wp_error($result)) {
    wp_send_json_error(array(
        'message' => $result->get_error_message()
    ));
}

// Delete transient after successful creation (prevent replay)
delete_transient('ppm_voice_session_' . $user_id . '_' . $session_key);

wp_send_json_success(array(
    'product_id' => $result['product_id'],
    'message' => __('Product created successfully!', 'piedmont-product-manager'),
    'redirect_url' => isset($result['edit_url']) ? $result['edit_url'] : ''
));



**⚠️ FRAGILE POINT #25:** The transient is deleted AFTER successful creation (line 250). This prevents replay attacks where the same session_key is used twice. Don't move this deletion before the product creation.

---

## What Works and WHY

### 1. Shortcode-Based Rendering

**WHY IT WORKS:**
- WordPress processes the shortcode during normal page rendering
- wp_head() and wp_footer() both run
- wp_enqueue_scripts hook fires properly
- Scripts are enqueued with dependencies tracked
- wp_localize_script() outputs the ppm_voice config correctly

**Code:** includes/class-shortcode-handler.php:15-17

php
public function __construct() {
    add_shortcode('piedmont_product_manager', array($this, 'render_product_manager'));
    add_action('wp_enqueue_scripts', array($this, 'maybe_enqueue_assets'));
}



### 2. Fallback Variable Names (ppm_voice vs pbu_ajax)

**WHY IT WORKS:**
The JavaScript uses a ternary operator to check for either variable:

javascript
url: ppm_voice ? ppm_voice.ajax_url : pbu_ajax.ajaxurl,
nonce: ppm_voice ? ppm_voice.nonce : pbu_ajax.nonce,



This provides backward compatibility if:
- Old code still expects pbu_ajax
- New code creates ppm_voice
- Either one works

**Don't remove this fallback** - it's intentional redundancy.

### 3. Base64 Data URL Handling

**WHY IT WORKS:**
The backend accepts BOTH formats:
- Pure base64: JVBERi0xLjQ...
- Data URL: data:audio/webm;base64,JVBERi0xLjQ...

**Code:** includes/voice/class-pbu-voice-ajax.php:130-136

php
if (strpos($base64_data, 'data:') === 0) {
    $parts = explode(',', $base64_data, 2);
    $base64_data = isset($parts[1]) ? $parts[1] : '';
}



This makes the system robust against:
- Different JavaScript implementations
- Browser inconsistencies
- Developer errors in the frontend

### 4. Session Key Security Pattern

**WHY IT WORKS:**
Instead of passing all product data in the URL or as POST data multiple times, the system:

1. Processes voice → Stores in transient → Returns session_key
2. Frontend stores session_key
3. When creating product → Sends session_key → Backend retrieves original data

**Benefits:**
- Data isn't transmitted multiple times
- Users can't tamper with product data between preview and creation
- Transient expires (10 min) for security
- Session key is single-use (deleted after product creation)

**Code Flow:**
1. Store: includes/voice/class-pbu-voice-ajax.php:191
2. Retrieve: includes/voice/class-pbu-voice-ajax.php:233
3. Delete: includes/voice/class-pbu-voice-ajax.php:250

### 5. Throwable Exception Catching

**WHY IT WORKS:**

php
} catch (\Throwable $e) {



PHP 7+ introduced Throwable as the base interface for both Exception and Error. The OpenAI library can throw:
- Exception for application errors
- Error for PHP runtime errors (like undefined properties)

Using \Throwable catches BOTH, making the system more resilient.

**Code:** includes/voice/class-pbu-voice-transcriber.php:88

---

## What BREAKS It

### Critical Failure Scenarios

#### 1. ❌ Changing the Shortcode Name Without Updating Enqueue Check

**What breaks:**

php
// DON'T do this:
add_shortcode('new_voice_upload', array($this, 'render_product_manager'));



**Why it breaks:**
The enqueue check at line 512 looks for the OLD name:

php
if (has_shortcode($post->post_content, 'piedmont_product_manager')) {



**Result:** Scripts don't enqueue, ppm_voice is undefined, JavaScript errors.

**Fix:** Update BOTH places or use a constant for the shortcode name.

#### 2. ❌ "Simplifying" the Property Name Check

**What breaks:**

javascript
// DON'T "simplify" to this:
url: ppm_voice.ajax_url,
nonce: ppm_voice.nonce,



**Why it breaks:**
If ppm_voice is undefined, this causes:

Uncaught TypeError: Cannot read property 'ajax_url' of undefined



The original ternary operator handles this:

javascript
url: ppm_voice ? ppm_voice.ajax_url : pbu_ajax.ajaxurl,



**Result:** The entire script fails to load, voice upload is completely broken.

#### 3. ❌ Removing the Backward Compatibility AJAX Actions

**What breaks:**

php
// DON'T remove these:
add_action('wp_ajax_pbu_upload_voice', [$this, 'handle_voice_upload']);
add_action('wp_ajax_pbu_confirm_voice', [$this, 'handle_voice_confirm']);



**Why it breaks:**
If old JavaScript is still cached in a user's browser, it will call pbu_upload_voice, not ppm_upload_voice.

**Result:** AJAX requests return 0 (no handler registered).

**Symptom:** User reports "nothing happens" when clicking Process Voice.

#### 4. ❌ Changing Exception to Throwable

**What breaks:**

php
// DON'T change to this:
} catch (Exception $e) {



**Why it breaks:**
OpenAI library can throw PHP Error objects (not Exception), like:

Error: Undefined property: stdClass::$text



**Result:** Uncaught error, white screen, transcription completely fails.

**Current correct code:** includes/voice/class-pbu-voice-transcriber.php:88

php
} catch (\Throwable $e) {



#### 5. ❌ Forgetting to Store session_key on the Button

**What breaks:**

javascript
// DON'T forget this line:
$('#ppm-confirm-product').data('session_key', response.data.session_key);



**Why it breaks:**
When user clicks "Create Product", the button retrieves:

javascript
var sessionKey = $(this).data('session_key');
if (!productData || !sessionKey) {
    alert('Missing product data or session key');
    return;
}



**Result:** Alert "Missing product data or session key", product creation fails.

**Symptom:** User sees preview, clicks Create Product, gets error message.

#### 6. ❌ Moving Transient Deletion Before Product Creation

**What breaks:**

php
// DON'T do this:
delete_transient('ppm_voice_session_' . $user_id . '_' . $session_key);
$result = $this->handler->create_product_from_voice($session_data);



**Why it breaks:**
If product creation fails (WooCommerce error, database error, etc.), the transient is already deleted. User can't retry.

**Current correct order:** includes/voice/class-pbu-voice-ajax.php:239-250

php
$result = $this->handler->create_product_from_voice($session_data);

if (is_wp_error($result)) {
    wp_send_json_error(array('message' => $result->get_error_message()));
}

// Delete AFTER success
delete_transient('ppm_voice_session_' . $user_id . '_' . $session_key);



#### 7. ❌ Reducing Transient Timeout

**What breaks:**

php
// DON'T reduce this:
set_transient('ppm_voice_session_' . $user_id . '_' . $session_key, $result, 60); // 1 minute



**Why it breaks:**
Users might:
- Review the transcript
- Check the product details
- Discuss with someone
- Then click "Create Product"

60 seconds is too short. 600 seconds (10 minutes) gives reasonable time.

**Result:** "Session expired" error even for normal usage patterns.

#### 8. ❌ Using wp_localize_script with the Wrong Script Handle

**What breaks:**

php
// DON'T do this:
wp_localize_script('ppm-voice-upload', 'ppm_voice', array(...));  // Wrong handle!



**Current correct handle:** 'ppm-voice-recorder' at line 551

**Why it breaks:**
wp_localize_script() attaches data to a specific script handle. If the handle doesn't match the enqueued script, the data isn't output.

**Result:** ppm_voice is not defined in JavaScript console.

**How to verify the handle:**

php
// Line 550: Script is enqueued with handle 'ppm-voice-recorder'
wp_enqueue_script('ppm-voice-recorder', PPM_PLUGIN_URL . 'assets/js/voice-recorder.js', ...);

// Line 558: Localize must use the SAME handle
wp_localize_script('ppm-voice-recorder', 'ppm_voice', array(...));



#### 9. ❌ Tightening the Base64 Regex

**What breaks:**

php
// DON'T "improve" this regex:
if (!preg_match('/^[a-zA-Z0-9\/+]+={0,2}$/', $base64_data)) {  // Removed \r\n



**Why it breaks:**
Some base64 encoders insert newlines every 76 characters (MIME format). The original regex allows this:

php
if (!preg_match('/^[a-zA-Z0-9\/\r\n+]*={0,2}$/', $base64_data)) {



**Result:** Valid base64 data is rejected as "invalid encoding".

**Symptom:** Random failures depending on audio length (longer audio = more newlines).

#### 10. ❌ Hardcoding AJAX URL Instead of Using the Variable

**What breaks:**

javascript
// DON'T do this:
url: '/wp-admin/admin-ajax.php',  // Hardcoded!



**Why it breaks:**
WordPress might not be installed at the root. Common scenarios:
- Subdirectory: example.com/wordpress/
- Subdomain: blog.example.com/
- Custom admin path plugins

**Current correct code:**

javascript
url: ppm_voice ? ppm_voice.ajax_url : pbu_ajax.ajaxurl,



This uses WordPress's own admin_url('admin-ajax.php') which handles all scenarios.

#### 11. ❌ Removing the JSON Extraction Regex

**What breaks:**

php
// DON'T remove this:
$json_pattern = '/\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}/s';
if (preg_match($json_pattern, $content, $matches)) {
    $json_str = $matches[0];



**Why it breaks:**
Despite instructions to return ONLY JSON, GPT-4 sometimes responds:

Here's the extracted product data:
{
  "name": "Organic Tomatoes",
  ...
}



The regex extracts just the JSON part.

**Result:** json_decode() fails on the full response, parsing fails, no product preview.

#### 12. ❌ Changing Temperature Above 0.5

**What breaks:**

php
// DON'T increase this:
'temperature' => 0.8,  // Too high!



**Why it breaks:**
Higher temperature = more creative/random responses. GPT might:
- Add extra fields not in the schema
- Format numbers as strings: "5 dollars" instead of 5
- Return completely invalid JSON
- Get creative with category names

**Current value:** 0.3 (line 106) - provides consistency while allowing some flexibility.

**Result:** Inconsistent parsing, price extraction fails more often.

#### 13. ❌ Using Module-Scoped Variables Without Proper Initialization

**What breaks in the shortcode inline JavaScript:**

javascript
let mediaRecorder;
let audioChunks = [];
let startTime;
let timerInterval;

// Later...
$('#ppm-record-btn').on('click', async function() {
    audioChunks = [];  // Reset REQUIRED
    // ...
});



**Why resetting is critical:**
If a user:
1. Records first audio
2. Clicks "Record Again"
3. Records second audio

Without audioChunks = [] at the start, the second recording APPENDS to the first, creating corrupted audio.

**Current correct pattern:** Line 361

javascript
audioChunks = [];
mediaRecorder.ondataavailable = event => {
    audioChunks.push(event.data);
};



#### 14. ❌ Not Checking for Empty audioChunks

**What breaks:**

javascript
// DON'T remove this check:
if (audioChunks.length === 0) return;  // Line 408



**Why it breaks:**
If the user clicks "Process Voice" without recording, or if the MediaRecorder fails, audioChunks is empty.

Without the check:

javascript
const audioBlob = new Blob(audioChunks, { type: 'audio/webm' });  // Empty blob
const base64Audio = reader.result.split(',')[1];  // Invalid data



**Result:** Backend receives invalid base64, validation fails, confusing error message.

#### 15. ❌ Adding exit; After template_redirect

**What breaks (why the direct template path doesn't work):**

php
public function handle_product_manager_page() {
    // ... code ...
    include $template;
    exit;  // THIS BREAKS wp_footer()
}



**Why it breaks:**
1. template_redirect hook fires early in WordPress loading
2. Code includes template
3. exit; stops PHP execution
4. WordPress never reaches wp_footer()
5. Enqueued scripts never output
6. No JavaScript runs

**Current working solution:** Don't use this path. Use shortcode rendering instead.

**Symptom:** Blank page or page with HTML but no JavaScript functionality.

---

## Key Files and Their Roles

### Main Plugin File
**File:** piedmont-product-manager.php

**Role:** Bootstrap, dependency checks, hook registration

**Critical Lines:**
- 24-42: Constants definition
- 145-156: AJAX action registration
- 246-253: Voice upload handler
- 262-274: Voice confirmation handler

**Dependencies Registered:**

php
if (!function_exists('dokan_is_user_seller'))  // Line 69
if (!class_exists('WooCommerce'))              // Line 77
if (!class_exists('OpenAI\Client'))            // Line 100-107



### Shortcode Handler (THE WORKING PATH)
**File:** includes/class-shortcode-handler.php

**Role:** Render UI, enqueue scripts, handle JavaScript

**Critical Lines:**
- 15: Shortcode registration
- 16: Enqueue hook registration
- 22-69: Main render function
- 308-502: Voice interface HTML and JavaScript
- 509-564: Asset enqueueing and localization

**Key Methods:**

php
render_product_manager()     // Lines 22-69 - Main entry point
render_voice_interface()     // Lines 308-502 - Voice UI
maybe_enqueue_assets()       // Lines 509-515 - Conditional enqueue
enqueue_assets()             // Lines 520-564 - Asset loading



### Voice AJAX Handler
**File:** includes/voice/class-pbu-voice-ajax.php

**Role:** Handle AJAX requests, validate input, coordinate processing

**Critical Lines:**
- 113-209: handle_voice_upload() - Main upload handler
- 124-145: Base64 validation
- 157-169: Audio data structure creation
- 177-187: Processing and error handling
- 190-209: Response formatting

**Security Features:**
- Nonce verification (line 116)
- Permission checks (line 120)
- Input sanitization (line 124-145)
- Transient storage (line 191)

### Voice Handler (Orchestrator)
**File:** includes/voice/class-pbu-voice-handler.php

**Role:** Coordinate transcription → parsing → product creation

**Critical Lines:**
- 40-65: handle_voice_upload() - Main flow
- 42-44: Transcription call
- 52-54: Parsing call
- 67-74: prepare_voice_product() - Data formatting

**Flow:**

php
handle_voice_upload() {
    transcribe()
    parse_transcript()
    prepare_voice_product()
}

create_product_from_voice() {
    validate()
    create_woocommerce_product()
}



### Voice Transcriber (OpenAI Whisper)
**File:** includes/voice/class-pbu-voice-transcriber.php

**Role:** Convert audio to text using OpenAI Whisper

**Critical Lines:**
- 42-51: Temporary file creation
- 58-81: OpenAI API call
- 88-93: Error handling with \Throwable

**API Call:**

php
$response = $client->audio()->transcribe([
    'model' => 'whisper-1',
    'file' => fopen($audio_file, 'r'),
    'response_format' => 'text',
]);



### Voice Parser (GPT-4 Extraction)
**File:** includes/voice/class-pbu-voice-parser.php

**Role:** Extract structured product data from transcript

**Critical Lines:**
- 45-94: GPT prompt construction
- 96-117: OpenAI API call
- 125-157: JSON extraction and validation
- 159-184: Data normalization (prices, categories, etc.)

**Prompt Template:**

php
$system_prompt = "You are a product data extraction assistant...";
$user_prompt = "Extract product data from this transcription:\n\n" . $transcript;



---

## Code-Specific Implementation Details

### The jQuery Data Storage Pattern

**Pattern Used:**

javascript
// Store multiple pieces of data on a DOM element
$('#ppm-confirm-product').data('product', product);
$('#ppm-confirm-product').data('session_key', response.data.session_key);

// Retrieve later
var productData = $(this).data('product');
var sessionKey = $(this).data('session_key');



**Why This Pattern:**
- Keeps data associated with the UI element
- No global variables needed
- Data survives page interactions (accordion open/close, etc.)
- Easy to clear when resetting the form

**Alternative (DON'T USE):**

javascript
// Global variables - harder to manage
var globalProduct = null;
var globalSessionKey = null;



### The Transient Security Pattern

**Pattern Used:**

php
// 1. Generate unique key
$session_key = wp_generate_password(32, false);

// 2. Store data with user-specific key
set_transient('ppm_voice_session_' . $user_id . '_' . $session_key, $result, 600);

// 3. Return only the key to frontend
wp_send_json_success(array('session_key' => $session_key));

// 4. Later, retrieve with key
$session_data = get_transient('ppm_voice_session_' . $user_id . '_' . $session_key);

// 5. Delete after use (single-use token)
delete_transient('ppm_voice_session_' . $user_id . '_' . $session_key);



**Security Benefits:**
1. **User Isolation:** Key includes $user_id, users can't access each other's sessions
2. **Time-Limited:** Auto-expires after 10 minutes
3. **Single-Use:** Deleted after product creation
4. **Tamper-Proof:** User can't modify product data in transit

**Pattern Location:**
- Store: includes/voice/class-pbu-voice-ajax.php:191
- Retrieve: includes/voice/class-pbu-voice-ajax.php:233
- Delete: includes/voice/class-pbu-voice-ajax.php:250

### The Fallback Property Name Pattern

**Pattern Used:**

javascript
url: ppm_voice ? ppm_voice.ajax_url : pbu_ajax.ajaxurl,
nonce: ppm_voice ? ppm_voice.nonce : pbu_ajax.nonce,



**Why Two Different Property Names:**
- ppm_voice uses ajax_url (with underscore)
- pbu_ajax uses ajaxurl (no underscore)

This inconsistency is INTENTIONAL for backward compatibility. The old code used ajaxurl, the new code uses ajax_url to match WordPress conventions.

**Pattern Location:**
- includes/class-shortcode-handler.php:422, 426

### The Multi-Format Base64 Acceptance Pattern

**Pattern Used:**

php
// Accept both formats
if (strpos($base64_data, 'data:') === 0) {
    // Strip data URL prefix if present
    $parts = explode(',', $base64_data, 2);
    $base64_data = isset($parts[1]) ? $parts[1] : '';
}

// Then validate as base64
if (!preg_match('/^[a-zA-Z0-9\/\r\n+]*={0,2}$/', $base64_data)) {
    return new WP_Error('invalid_base64', ...);
}



**Formats Accepted:**
1. Pure base64: JVBERi0xLjQ...
2. Data URL: data:audio/webm;base64,JVBERi0xLjQ...

**Pattern Location:**
- includes/voice/class-pbu-voice-ajax.php:130-145

### The JSON Extraction Pattern (GPT Response Handling)

**Pattern Used:**

php
// Extract JSON even if GPT adds extra text
$json_pattern = '/\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}/s';
if (preg_match($json_pattern, $content, $matches)) {
    $json_str = $matches[0];
    $parsed = json_decode($json_str, true);

    if (json_last_error() === JSON_ERROR_NONE) {
        // Valid JSON extracted
    }
}



**Handles Responses Like:**

Here's the product data you requested:
{
  "name": "Organic Tomatoes",
  "price": 5.99,
  ...
}
Hope this helps!



**Pattern Location:**
- includes/voice/class-pbu-voice-parser.php:125-132

### The Price Normalization Pattern

**Pattern Used:**

php
if (isset($parsed['regular_price'])) {
    $price = $parsed['regular_price'];
    if (is_string($price)) {
        // Remove currency symbols, commas, spaces
        $price = preg_replace('/[^0-9.]/', '', $price);
    }
    $parsed['regular_price'] = floatval($price);
}



**Input Examples Handled:**
- "$5.99" → 5.99
- "5.99 USD" → 5.99
- "5,999.00" → 5999.00
- 5.99 → 5.99 (already correct)

**Pattern Location:**
- includes/voice/class-pbu-voice-parser.php:159-166

---

## Known Issues and Limitations

### 1. Price Extraction is ~80% Accurate

**Issue:** GPT-4o-mini sometimes misses prices in voice transcripts.

**Examples That Fail:**
- "It costs five dollars" → Price not recognized
- "Priced at 5 bucks" → Price not recognized
- "Five per pound" → Sometimes works, sometimes doesn't

**Examples That Work:**
- "$5" → Works
- "5 dollars" → Works
- "$5.99 per pound" → Works
- "Five point nine nine" → Works

**Temporary Workaround:** Users can edit the product after creation to fix the price.

**Future Fix:** Improve the GPT prompt with more price pattern examples.

**Code Location:** includes/voice/class-pbu-voice-parser.php:45-94 (prompt)

### 2. Debug Logging Not Integrated

**Issue:** Voice uploads don't appear in the debug log at /wp-admin/options-general.php?page=ppm-voice-debug

**Reason:** The AJAX handler doesn't call PBU_Voice_Debug_Logger::log_attempt()

**Impact:** No historical record of voice uploads for debugging.

**Fix Required:** Add logging call in includes/voice/class-pbu-voice-ajax.php:177

php
// After processing, before response
if (class_exists('PBU_Voice_Debug_Logger')) {
    PBU_Voice_Debug_Logger::log_attempt(array(
        'user_id' => get_current_user_id(),
        'transcript' => $result['transcript'],
        'parsed_data' => $result['parsed_data'],
        'status' => 'success',
        'audio_file_path' => '', // Would need to save the temp file
    ));
}



### 3. Dokan Dependencies Throughout

**Issue:** Code checks for Dokan functions everywhere:

php
if (!function_exists('dokan_is_user_seller') || !dokan_is_user_seller(get_current_user_id())) {
    wp_die(__('You do not have permission to access this page', 'piedmont-product-manager'));
}



**Locations:**
- piedmont-product-manager.php:497
- includes/voice/class-pbu-voice-ajax.php:120, 208
- templates/voice-upload.php:1
- templates/bulk-upload.php:1

**For Gravco (Non-Dokan) Version:** Replace all with:

php
if (!current_user_can('edit_products')) {
    wp_die(__('You do not have permission to access this page', 'gravco-voice-control'));
}



### 4. No Category Mapping for Voice Products

**Issue:** GPT extracts categories as strings (e.g., "Vegetables"), but they're not mapped to existing WooCommerce categories.

**Current Behavior:** Categories are stored in parsed_data but not applied to the product.

**Impact:** Products created without categories.

**Fix Required:** Use the existing PBU_Category_Mapper class:

php
// In includes/voice/class-pbu-voice-handler.php
$category_mapper = new PBU_Category_Mapper();
$category_ids = array();
foreach ($parsed_data['categories'] as $category_name) {
    $category_id = $category_mapper->get_or_create_category($category_name);
    if ($category_id) {
        $category_ids[] = $category_id;
    }
}



### 5. Audio Files Not Retained for Debugging

**Issue:** Temporary audio files are deleted immediately after transcription.

**Code:** includes/voice/class-pbu-voice-transcriber.php:97

php
@unlink($audio_file);  // Deleted after transcription



**Impact:** Can't re-transcribe if something goes wrong, can't debug audio quality issues.

**Potential Fix:** Save audio files with session_key for later retrieval:

php
$audio_dir = PPM_PLUGIN_PATH . 'voice-recordings/';
if (!file_exists($audio_dir)) {
    mkdir($audio_dir, 0755, true);
}
$saved_file = $audio_dir . $session_key . '.webm';
copy($audio_file, $saved_file);



### 6. No Undo/Revert Functionality

**Issue:** Once a product is created, the transient is deleted. User can't "go back" to fix the transcript before creating.

**Current Flow:**

Record → Transcribe → Preview → Create (transient deleted)



**User Request:** "The transcript was wrong, can I fix it and re-create?"

**Answer:** No, they have to record again.

**Potential Fix:** Add an "Edit Transcript" button that:
1. Loads transcript into editable field
2. Calls GPT with edited transcript
3. Shows new preview
4. Keeps same session_key

### 7. No Multi-Product Voice Upload

**Issue:** User can only create one product per recording.

**User Request:** "I want to say 'I have tomatoes for $5 and lettuce for $3' and create both products"

**Current Behavior:** GPT extracts data for one product only.

**GPT Prompt Would Need:** "Extract ALL products mentioned and return an array of products"

**Frontend Would Need:** Display multiple product previews, let user select which to create.

**Complexity:** High - requires significant refactoring.

---

## Testing Checklist

### Complete End-to-End Test

Run through this EVERY time you make changes:

#### 1. ✅ Page Load Test
- [ ] Navigate to page with [piedmont_product_manager] shortcode
- [ ] Add ?mode=voice to URL
- [ ] Voice interface displays
- [ ] No JavaScript errors in console
- [ ] Check: ppm_voice is defined in console
  

javascript
  console.log(ppm_voice);
  // Should output: {ajax_url: "...", nonce: "...", max_duration: 120}



#### 2. ✅ Recording Test
- [ ] Click "Start Recording"
- [ ] Browser prompts for microphone permission (first time)
- [ ] "Recording..." indicator shows
- [ ] Timer counts up
- [ ] Click "Stop Recording"
- [ ] Audio player appears with playback control
- [ ] Play audio to verify it recorded correctly

#### 3. ✅ Transcription Test
- [ ] Click "Process Voice"
- [ ] Message shows "Sending to OpenAI for transcription..."
- [ ] Check Network tab: Request to admin-ajax.php with action ppm_upload_voice
- [ ] Response status: 200 OK
- [ ] Response body: success: true with transcript and product data
- [ ] Transcript displays on page
- [ ] Product preview shows with:
  - [ ] Product name
  - [ ] Price (even if $0.00)
  - [ ] Stock quantity
  - [ ] Description

#### 4. ✅ Product Creation Test
- [ ] Click "Create Product" button
- [ ] Button text changes to "Creating product..."
- [ ] Button is disabled during creation
- [ ] Network tab: Request to admin-ajax.php with action ppm_confirm_voice
- [ ] Request includes session_key in POST data
- [ ] Response: success: true with product_id
- [ ] Alert: "Product created successfully!"
- [ ] Navigate to WooCommerce → Products
- [ ] Verify product exists with correct:
  - [ ] Name
  - [ ] Price (verify manually if it extracted correctly)
  - [ ] Stock quantity
  - [ ] Description
  - [ ] Status (draft or published based on settings)

#### 5. ✅ Error Handling Tests

**Test Invalid Audio:**
- [ ] Click "Process Voice" without recording
- [ ] Should show error or fail gracefully

**Test Network Failure:**
- [ ] Disconnect internet
- [ ] Try to process voice
- [ ] Should show "Failed to process voice" error

**Test Session Expiry:**
- [ ] Record and process voice
- [ ] Wait 11 minutes (transient expires at 10 minutes)
- [ ] Click "Create Product"
- [ ] Should show "Session expired" error

**Test Double-Submit Protection:**
- [ ] Create a product
- [ ] Click "Create Product" again immediately
- [ ] Should show error (transient already deleted)

---

## Debugging Guide

### When Voice Upload Doesn't Work

**Symptom:** Button does nothing when clicked

**Check:**

javascript
// 1. Is ppm_voice defined?
console.log(ppm_voice);

// 2. Is the AJAX handler registered?
// Check via wp-cli or wp-admin:
do_action('wp_ajax_ppm_upload_voice');

// 3. Is the button click handler attached?
jQuery('#ppm-process-voice').off().length  // Should be > 0

// 4. Are there JavaScript errors?
// Check console for red errors



**Symptom:** Stuck at "Sending to OpenAI for transcription..."

**Check:**

javascript
// 1. Check Network tab
// Look for admin-ajax.php request
// Check its status and response

// 2. Check PHP error log
// Look for OpenAI API errors, base64 validation errors

// 3. Verify API key
// Check Settings → Piedmont Product Manager
// Make sure OpenAI API key is set



**Symptom:** "Failed to create product: Session key missing"

**Check:**

javascript
// 1. Verify session_key is in response
console.log(response.data.session_key);

// 2. Verify it's stored on button
console.log(jQuery('#ppm-confirm-product').data('session_key'));

// 3. Verify it's sent in AJAX request
// Check Network tab → admin-ajax.php → Request payload
// Should have "session_key" parameter



### When Price Extraction Fails

**Problem:** Price is $0.00 even though mentioned in voice

**Debug Steps:**

php
// 1. Check the transcript
// Go to debug log or check error_log output
// Does transcript include the price?

// 2. Check GPT response
// Add this to includes/voice/class-pbu-voice-parser.php:119
error_log('GPT response: ' . $content);
// Check what GPT actually returned

// 3. Check JSON parsing
// Add this after line 132:
error_log('Parsed JSON: ' . print_r($parsed, true));



**Improve Price Extraction:**

Edit the GPT prompt in includes/voice/class-pbu-voice-parser.php:45-94

Add more examples:

php
$system_prompt = "You are a product data extraction assistant. Extract product information from voice transcriptions and return it as JSON.

CRITICAL: Pay special attention to price mentions. Prices can be stated as:
- \"five dollars\" = 5.00
- \"five bucks\" = 5.00
- \"five per pound\" = 5.00
- \"five point nine nine\" = 5.99
- \"costs five\" = 5.00

Required fields:
- name (string): Product name
- regular_price (number): Price in USD (extract from phrases like 'costs', 'priced at', 'per pound', 'dollars', 'bucks')
...



### When Transient Expires Too Quickly

**Problem:** Users getting "Session expired" frequently

**Check:**

php
// Current timeout
// includes/voice/class-pbu-voice-ajax.php:191
set_transient('ppm_voice_session_' . $user_id . '_' . $session_key, $result, 600);

// Increase if needed (but don't go over 1 hour for security)
set_transient('ppm_voice_session_' . $user_id . '_' . $session_key, $result, 1800); // 30 minutes



---

## Adapting for Gravco (Non-Dokan)

### Step-by-Step Adaptation Guide

#### 1. Find and Replace Dokan Permission Checks

**Search for:**

php
dokan_is_user_seller(get_current_user_id())



**Replace with:**

php
current_user_can('edit_products')



**Files to Update:**
- piedmont-product-manager.php:497, 507
- includes/voice/class-pbu-voice-ajax.php:120, 208
- templates/voice-upload.php:1
- templates/bulk-upload.php:1

#### 2. Remove Dokan Menu Integration

**File:** piedmont-product-manager.php

**Remove lines 126-127:**

php
add_filter('dokan_get_dashboard_nav', [$this, 'add_product_manager_menu'], 20);
add_filter('dokan_query_var_filter', [$this, 'add_query_vars']);



**Remove method at lines 264-280:**

php
public function add_product_manager_menu($menu) { ... }



#### 3. Create Standard WordPress Admin Page

**Add new method:**

php
public function add_admin_menu() {
    add_menu_page(
        __('Gravco Voice Control', 'gravco-voice-control'),
        __('Voice Control', 'gravco-voice-control'),
        'edit_products',  // Capability required
        'gravco-voice-control',
        array($this, 'render_admin_page'),
        'dashicons-microphone',
        56
    );
}



**Register in __construct:**

php
add_action('admin_menu', array($this, 'add_admin_menu'));



#### 4. Update Text Domain

**Search and replace:**
- Old: 'piedmont-product-manager'
- New: 'gravco-voice-control'

**Files:** ALL .php files

#### 5. Rebrand Constants

**File:** Main plugin file

**Update:**

php
define('GVC_VERSION', '1.0.0');
define('GVC_PLUGIN_FILE', __FILE__);
define('GVC_PLUGIN_PATH', plugin_dir_path(__FILE__));
define('GVC_PLUGIN_URL', plugin_dir_url(__FILE__));



#### 6. Update Plugin Header

**File:** Main plugin file (top)

**Change to:**

php
/**
 * Plugin Name: Gravco Voice Control
 * Plugin URI: https://gravco.com/voice-control
 * Description: Voice-to-product for WooCommerce using OpenAI
 * Version: 1.0.0
 * Author: [Your Name]
 * Text Domain: gravco-voice-control
 */



#### 7. Simplify Permissions

Remove vendor-specific checks and use standard WooCommerce capabilities:

- edit_products - Can create/edit products
- manage_woocommerce - Admin level
- edit_shop_orders - Can view orders (if needed)

#### 8. Update Shortcode

**File:** includes/class-shortcode-handler.php:15

**Change:**

php
add_shortcode('gravco_voice_control', array($this, 'render_product_manager'));



**Update check at line 512:**

php
if (has_shortcode($post->post_content, 'gravco_voice_control')) {



---

## Final Warning

**This system is fragile because:**

1. **It relies on precise data flow** - Each step must receive data in the exact format the next step expects
2. **Multiple layers of compatibility** - JavaScript ↔ PHP ↔ OpenAI API ↔ WooCommerce
3. **External API dependencies** - OpenAI can change their response format
4. **Browser API variations** - MediaRecorder behaves differently across browsers
5. **Timing-sensitive operations** - Transients expire, sessions timeout, AJAX can fail

**Before making ANY change:**
1. Read this document's section on that code
2. Check if there's a "FRAGILE POINT" warning
3. Test the COMPLETE end-to-end flow after the change
4. Don't "clean up" code that looks redundant - it's probably there for a reason

**When debugging:**
1. Start from the symptom
2. Check the browser console first
3. Then check Network tab
4. Then check PHP error log
5. Follow the data flow through each file

**When it breaks:**
1. Don't panic
2. Check git history: git log --oneline
3. Compare working vs broken code: git diff <commit-hash>
4. Refer back to this document for that specific section

---

## Success Metrics

**The system is working correctly when:**

✅ User can record voice → See transcript → See product preview → Create product

✅ All tests in the Testing Checklist pass

✅ Products appear in WooCommerce with correct data

✅ No JavaScript errors in console

✅ AJAX requests return status 200

✅ OpenAI API calls complete successfully

**This took 3 days to get right. Don't break it lightly.**

---

**Document Version:** 1.0
**Created:** November 19, 2025
**Last Updated:** November 19, 2025
**Status:** Working System - Fragile but Functional | Main Goal: Write the applicaiton specifications taking hte lessons learned into consideration for the ReadMe I will provide the desinging engineer AI. Thank oyu  iknow its a lot to injest.
ChatGPT said:

Here’s a README / application spec you can hand to a “designing engineer AI” that:

    Describes Thunderbird SpamSmartAI.

    Bakes in the Gravco/voice-to-product resilience lessons as explicit design constraints and guardrails.

    Is written as a controlling document: “this is the contract; don’t be clever with it.”

You can drop this straight into planning/README.md or MASTER-PLAN.md.
Thunderbird SpamSmartAI – Application Specification & Resilience Guide

    Project Codename: thunderbird-spamsmartai
    Owner: PrometheanLink (Walter)
    Primary Goal: Local, learning, AI-powered email management for Thunderbird with strong resilience and explicit contracts between components.

1. Purpose & Scope

Thunderbird SpamSmartAI is an intelligent email management system that:

    Runs entirely locally (no remote APIs).

    Integrates with Thunderbird as a MailExtension.

    Uses a Python/FastAPI backend + Ollama + embeddings to:

        Categorize emails.

        Detect spam.

        Rank priority.

        Extract actionable items.

        Suggest replies.

    Continuously improves via user feedback on classifications & suggestions.

This document is the authoritative spec for how the system is structured and how its pieces communicate.

If implementation choices conflict with this document, this document wins.
2. Core Design Principles (Lessons Baked In)

These come directly from painful experience with fragile, multi-step voice-to-product pipelines:

    Single Active Path per Responsibility

        Avoid “two ways of doing the same thing” unless strictly necessary.

        If you must have two, label them clearly and mark one as NOT USED to prevent confusion.

    Explicit Contracts Between Components

        Every endpoint, payload, and field name is part of a contract.

        Once used, do not arbitrarily rename/remove fields; instead:

            Add new fields.

            Deprecate old ones with clear comments.

    Backward Compatibility Fallbacks

        Where feasible, support both new_field and oldField for a transition period.

        Extension code may check both to avoid breaking cached versions.

    Defensive Parsing & Tolerant Input

        Emails and models are messy. API code must:

            Tolerate extra fields.

            Tolerate missing fields (with sensible defaults).

            Tolerate model output that includes explanatory text around JSON.

        Never assume “the model will always do exactly what I asked.”

    Session / Job ID Pattern

        For long-running operations (analysis, retraining), return a job ID or session ID.

        Store authoritative results server-side and let clients fetch them with that ID.

        Do not send the entire state back and forth for each step.

    No Silent Failures

        Errors must:

            Be logged with cause and context.

            Return a graceful but explicit message to the extension.

        Prefer “degraded but useful” behavior over total failure (e.g., fall back to simple rules if ML is down).

    Observability & Debuggability

        Provide clear logs for:

            Email analysis attempts.

            Feedback submissions.

            Model errors.

        Provide a simple internal /api/v1/stats and /api/v1/health endpoints for quick status.

    Testable End-to-End

        Define a test checklist (similar to the voice plugin doc).

        After any structural change, run the full end-to-end flow, not just unit tests.

3. High-Level Architecture

Thunderbird (MailExtension)
    ↓
Local HTTP API (FastAPI, Python)
    ↓
ML & Rules Engine (Ollama + Embeddings + Pattern Store)
    ↓
Local SQLite DB (Encrypted optional)

3.1 Components

    Extension (extension/):

        Thunderbird MailExtension.

        UI and UX.

        Sends email metadata/content to backend.

        Receives classification, scores, and suggestions.

    Backend (backend/):

        FastAPI app.

        Business logic, email processing pipeline, feedback learning.

        Talks to Ollama and embedding model.

        Persists data to SQLite via SQLAlchemy.

    ML Layer (backend/app/ml/):

        Encapsulates:

            Embedding generation.

            Model calling (Ollama).

            Pattern-based rules and heuristic overlays.

        Hides model quirks behind a stable internal API.

    Database (database/):

        SQLite schema & migrations.

        Tables: emails, classifications, feedback, patterns, categories, senders, action_items.

4. Data Flow – Email Processing
4.1 Processing Pipeline

Goal: Provide a clear, single, primary path for email analysis.

1. New Email arrives in Thunderbird
2. Extension extracts: id, account, folder, sender, subject, body, headers
3. Extension calls: POST /api/v1/email/analyze
4. Backend:
   a. Validates payload (never trusts extension blindly)
   b. Writes/updates email record + embeddings
   c. Runs ML pipeline:
      - Embedding similarity against prior emails & patterns
      - Spam model / rules
      - Category model
      - Priority scoring
      - Action extraction & response suggestion
   d. Stores classification & scores
   e. Returns classification result to extension (with analysis_id)
5. Extension:
   a. Updates UI (tags, badges, suggestions)
   b. Offers user controls for feedback (correct/incorrect, move, note)
6. User feedback:
   a. Extension calls POST /api/v1/email/feedback
   b. Backend updates patterns & stats

4.2 API Contract – POST /api/v1/email/analyze

Request JSON (extension → backend):

{
  "client_version": "1.0.0",
  "email": {
    "client_email_id": "thunderbird-msg-key-123",  // Thunderbird’s ID
    "account_id": "account-1",
    "folder": "INBOX",
    "from": "sender@example.com",
    "to": ["me@example.com"],
    "cc": [],
    "subject": "Monthly invoice attached",
    "body_plain": "Hi Walter, here is your invoice...",
    "body_html": "<p>Hi Walter, here is your invoice...</p>",
    "timestamp": "2025-11-21T04:02:00Z",
    "headers": {
      "Message-ID": "<xyz@example.com>",
      "In-Reply-To": "<abc@example.com>"
    },
    "thread_id_hint": "<xyz@example.com>"  // Optional threading hint
  },
  "requested_outputs": {
    "categorization": true,
    "spam_score": true,
    "priority": true,
    "actions": true,
    "auto_reply_suggestion": true
  }
}

Response JSON (backend → extension):

{
  "analysis_id": "anl_a73f9c79e2",            // server-side ID for this analysis
  "email_id": "eml_1a2b3c4d",                 // backend email id
  "version": "1.0.0",                         // backend API version
  "results": {
    "category": {
      "id": "cat_finance",
      "name": "Finance / Billing",
      "confidence": 0.92
    },
    "spam": {
      "is_spam": false,
      "score": 0.08,
      "reason": "Low similarity to known spam; trusted sender domain"
    },
    "priority": {
      "level": "high",                        // high | medium | low
      "score": 0.89,
      "factors": ["from_frequent_contact", "contains_invoice", "thread_active"]
    },
    "actions": [
      {
        "type": "task",
        "description": "Pay invoice",
        "due": "2025-11-25T00:00:00Z",
        "confidence": 0.78
      },
      {
        "type": "follow_up",
        "description": "Reply to confirm receipt",
        "confidence": 0.67
      }
    ],
    "auto_reply": {
      "suggested": true,
      "subject": "Re: Monthly invoice attached",
      "body": "Hi [Name],\n\nThanks for sending this over. I’ve received the invoice and will review it shortly.\n\nBest,\nWalter",
      "confidence": 0.74
    }
  },
  "flags": {
    "used_fallback_rules": false,             // true if ML failed and rules were used
    "partial_results": false                  // true if some parts failed (e.g., actions)
  },
  "diagnostics": {
    "processing_ms": 850,
    "model_used": "ollama:llama3.2",
    "embedding_model": "all-MiniLM-L6-v2"
  }
}

    Resilience Lesson Applied:

        Always return a structured result, even if some parts are missing.

        Use flags.partial_results and results.<section> may be null instead of failing the whole request.

5. Feedback Learning System
5.1 Feedback Flow

User corrects a classification in Thunderbird
   ↓
Extension calls POST /api/v1/email/feedback
   ↓
Backend logs feedback and updates patterns & stats
   ↓
Future similar emails use updated knowledge

5.2 API Contract – POST /api/v1/email/feedback

Request JSON:

{
  "email_id": "eml_1a2b3c4d",            // backend id; extension can obtain from analyze response
  "client_email_id": "thunderbird-msg-key-123",
  "analysis_id": "anl_a73f9c79e2",
  "feedback": {
    "category_corrected_to": "cat_personal",
    "spam_corrected_to": false,
    "priority_corrected_to": "low",
    "actions_adjusted": [
      {
        "action_id": "act_987",
        "change": "removed"
      }
    ],
    "auto_reply_used": false,
    "notes": "Sender is my cousin; these invoices are not urgent."
  },
  "timestamp": "2025-11-21T04:05:00Z"
}

Response JSON:

{
  "status": "ok",
  "updated_pattern_ids": ["pat_123", "pat_456"],
  "diagnostics": {
    "processing_ms": 120
  }
}

    Resilience Lesson Applied:
    The backend owns learning. The extension just reports what the user did. No client-side assumptions about how learning is implemented.

6. Database Schema – Overview

Not full DDL here, but what each table is responsible for.

    emails

        Metadata and text for each email.

        Fields: id, client_email_id, account_id, folder, from, subject, body_plain, body_html, timestamp, thread_id, embedding_vector (stored in separate table or binary blob), etc.

    categories

        User-defined and system categories.

        id, name, parent_id, color, created_at, updated_at.

    classifications

        One record per email per analysis version.

        id, email_id, analysis_id, category_id, spam_score, priority_score, priority_level, actions_json, auto_reply_json, created_at.

    feedback

        Corrections from user.

        id, email_id, analysis_id, correct_category_id, correct_spam, correct_priority_level, notes, created_at.

    patterns

        Learned rules and heuristics (e.g., sender reputation, keyword themes).

        id, type (sender_domain / subject_keyword / body_theme / schedule_pattern / custom_rule),

        pattern (JSON or text), weight, confidence, last_updated.

    senders

        Sender reputation and history.

        id, email, domain, spam_rate, avg_priority, last_seen, trusted (bool).

    action_items

        Persisted extracted tasks/meetings for external task integration (future).

        id, email_id, type (task/meeting/follow_up), description, due, status.

7. Configuration
7.1 Backend Config – config/backend.yaml

ollama:
  host: http://localhost:11434
  model: llama3.2
  timeout: 30   # seconds

database:
  path: ./data/spamsmartai.db
  encrypted: false       # future: true + key handling

server:
  host: 127.0.0.1
  port: 8765

ml:
  embedding_model: all-MiniLM-L6-v2
  confidence_threshold: 0.75
  spam_auto_block_threshold: 0.98
  priority_levels:
    high: 0.8
    medium: 0.4

    Resilience Lesson Applied:
    Keep config in one place; don’t hardcode these values in multiple modules.

7.2 Extension Config – extension/config.json

{
  "backend_url": "http://127.0.0.1:8765",
  "auto_categorize": true,
  "auto_spam_threshold": 0.9,
  "show_confidence_scores": true,
  "ui": {
    "show_priority_badge": true,
    "show_action_panel": true,
    "max_action_items_displayed": 5
  }
}

8. Resilience & Fail-Safes (Critical Points)

This section is the “⚠️ fragile points, but by design we guard them” – inspired by the Gravco doc.
8.1 Single Primary Flow for Email Analysis

    Rule: There is one primary API for analysis: POST /api/v1/email/analyze.

    Do not create alternate paths (e.g., separate spam-only endpoint) unless:

        They are clearly marked as specialized, and

        The main extension path always uses the primary.

8.2 Backend / Extension Version Contract

    Extension always sends client_version.

    Backend responds with version.

    If versions are incompatible, backend responds with:

{
  "error": "client_version_incompatible",
  "min_supported_client_version": "1.0.0",
  "message": "Please update Thunderbird SpamSmartAI extension."
}

    The extension must handle this gracefully and show a user-friendly message.

8.3 JSON Output from Models

    LLM output is not trusted.

    ML layer must:

        Attempt to extract the first valid JSON object using a regex like the Gravco pattern.

        If JSON is invalid:

            Log error with raw LLM output.

            Return partial or rule-based results to the caller with flags.used_fallback_rules = true.

8.4 Long-Running Operations

    For retraining/pattern rebuilds or batch analysis:

        Use POST /api/v1/patterns/retrain → returns job_id.

        Client polls GET /api/v1/jobs/{job_id}.

        Do not block a single HTTP request for more than 30 seconds.

8.5 Failure Modes & Fallbacks

For each of these, the extension must degrade gracefully:

    Backend not reachable

        Show “AI analysis unavailable (backend offline)”.

        Don’t block Thunderbird; user can still read email.

    Ollama not running

        Backend logs detailed error.

        Returns flags.used_fallback_rules = true.

        Use simple heuristics: sender reputation + basic keyword matches.

    Embedding model missing

        Skip similarity search.

        Note in diagnostics: "embedding_model_available": false.

    DB locked / corrupted

        Return a clear error to extension: "internal_error": "db_unavailable".

        Extension: show minimal error and disable writes until resolved.

9. Testing & Acceptance Criteria

Like the voice plugin, there should be a repeatable checklist after any significant change.
9.1 End-to-End Test – Single Email

    Receive new email in Thunderbird.

    Verify:

        Priority badge shows.

        Category tag shows.

        Spam indicator (if applicable).

    Open email:

        Classification panel shows category, spam score, priority, actions.

        Notice if auto-reply suggestion appears when appropriate.

    Provide feedback:

        Change category.

        Mark spam/non-spam.

        Confirm that:

            /api/v1/email/feedback was called.

            No JS errors in extension console.

    Send another similar email:

        Classification should be closer to corrected behavior (high-level acceptance; exact ML behavior not pinned).

9.2 Backend Unit Tests

    Services:

        Email ingestion (validate payloads, sanitize inputs).

        Classification pipeline (with stubbed model output).

        Feedback processing + pattern weight updates.

    ML:

        JSON extraction from intentionally messy model output.

        Threshold behavior ( e.g., near boundary 0.74 vs 0.76).

    Database:

        Migration scripts run cleanly on empty DB.

        DB upgrade path from one version to the next.

9.3 Integration Tests

    Spin up FastAPI with test DB.

    Call POST /api/v1/email/analyze with sample email set.

    Assert:

        Valid JSON.

        Required fields present.

        Flags behave as expected under simulated failures (e.g., simulated Ollama timeout).

10. Security & Privacy Model

    Local Only:

        No external API calls from backend for email content.

        Allowed outbound calls: Ollama (localhost), optional update check (no email data).

    Data at Rest:

        SQLite DB path configurable.

        Optional encryption layer (future).

    Least Privilege:

        Thunderbird extension requests only:

            Email read access.

            Local http://127.0.0.1:{port} access.

        No analytics, no tracking.

    Logging:

        Logs must not contain full email bodies by default.

        Can log:

            Hashes or IDs.

            Sender domain only (no full addresses if privacy mode is strict).

        Debug logs with content only when explicitly enabled in config.

11. Extension UI Specification
11.1 Message List

    Priority Badge:

        ⭐ High, • Medium, no badge Low.

        Hover tooltip: “SpamSmartAI priority: High (0.89)”

    Category Tag:

        Color-coded label pulled from backend category color.

        Text: “Finance”, “Personal”, “Projects”, etc.

    Spam Indicator:

        Icon or color when spam.is_spam == true.

11.2 Message Detail Panel

    Panel sections:

        Classification Summary

            Category name + confidence.

            Spam score + reason.

            Priority level + factors.

        Actions & Tasks

            List of extracted action items.

            Checkbox to “Mark as done” (local only, stored in action_items).

        Feedback Controls

            Buttons:

                “Correct category…” (dropdown).

                “Not spam” / “Mark spam”.

                “Lower priority” / “Raise priority”.

                “Add note to AI”.

            All feedback triggers POST /api/v1/email/feedback.

        Auto-Reply Suggestion

            Button: “Insert Suggested Reply” → copies suggestion into Thunderbird’s reply composer.

            Editing always allowed; nothing is sent without user review.

12. Development Phases (Implementation Roadmap)
Phase 1 – Foundation (MVP)

Implement FastAPI skeleton (/health, /config, /email/analyze stub).

Implement DB schema + migrations (emails, classifications, categories, senders).

Integrate basic embeddings (no Ollama yet, simple rule-based classification).

Build Thunderbird extension skeleton:

    Background script.

    Minimal UI panel.

    Communication with backend /health and /config.

    E2E path: extension → backend → trivial classification → extension shows badge.

Phase 2 – Core Intelligence

Integrate Ollama for categorization/spam/prioritization.

Implement embeddings for similarity + patterns.

Implement feedback API & pattern update logic.

Implement senders table & basic reputation logic.

    Add basic action extraction (tasks, meetings) via ML.

Phase 3 – UX & Advanced Features

Full action panel UI.

Auto-reply suggestions.

Settings UI in extension for:

    thresholds,

    category management,

    privacy options.

    Stats dashboard (/api/v1/stats + simple HTML page or JSON for external dashboards).

Phase 4 – Hardening & Polish

Robust error messaging, logging, and diagnostics.

E2E test suite for common flows and failure scenarios.

Export/import of patterns and configuration.

    Multi-account support validation & edge cases.

13. Notes to the Designing Engineer (AI)

    Don’t get clever with contracts.
    Field names, endpoints, and flows defined here are intentional. Redundancy or “ugly” patterns usually exist for resilience, not by accident.

    Every ML call is untrusted.
    Wrap model calls in adapters that:

        Handle timeouts.

        Catch exceptions.

        Validate JSON.

        Provide deterministic, minimal outputs to the rest of the system.

    Prefer additive changes.
    When evolving features, prefer:

        Adding new fields, not breaking old ones.

        Keeping old endpoints while introducing versioned ones (/api/v2/...) when necessary.

    Think in end-to-end flows.
    After any change, mentally or actually walk through:

    email arrives → extension → backend → ML → DB → extension → user feedback → backend update

    and make sure each step still connects.

If you’d like, in a next step I can:

    Extract just the “Resilience Rules & Anti-Foot-Guns” as a short separate doc you can reuse for other projects.

    Or generate matching FastAPI route stubs + Pydantic models based directly on these contracts.


