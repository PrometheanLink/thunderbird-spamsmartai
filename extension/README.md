# Thunderbird SpamSmartAI - Extension

Thunderbird MailExtension for AI-powered email management.

## Features (Phase 1)

✅ **Email Interception** - Automatically analyzes new incoming emails
✅ **Classification Display** - Shows category, spam status, and priority
✅ **Backend Integration** - Communicates with local FastAPI backend
✅ **Clean UI** - Modern, responsive panel interface

## Installation

### Load as Temporary Add-on (Development)

1. **Start Backend First**
   ```bash
   cd ../backend
   source venv/bin/activate
   python -m app.main
   ```
   Verify backend is running: http://127.0.0.1:8765/health

2. **Open Thunderbird** (version 115 or later)

3. **Navigate to Add-ons**
   - Go to `Tools` → `Add-ons and Themes`
   - OR press `Ctrl+Shift+A` (Linux/Windows) / `Cmd+Shift+A` (Mac)

4. **Open Debug Add-ons**
   - Click the gear icon ⚙️ in the top right
   - Select `Debug Add-ons`

5. **Load Extension**
   - Click `Load Temporary Add-on...`
   - Navigate to the `extension/` folder
   - Select `manifest.json`
   - Click `Open`

6. **Verify Installation**
   - Extension should appear in the list
   - Check console for "SpamSmartAI background script loaded" message

## Usage

### Viewing Classifications

1. **Receive or select an email**
2. **Click the SpamSmartAI icon** in the message header
   - OR use the message display action button
3. **View results:**
   - 📁 Category classification
   - 🛡️ Spam detection status
   - ⭐ Priority level
   - 🔍 Diagnostics (collapsible)

### Backend Connection

- **Green dot**: Backend connected
- **Red dot**: Backend offline
- **Yellow dot**: Checking connection

If backend is offline:
1. Check backend is running: `curl http://127.0.0.1:8765/health`
2. Check firewall isn't blocking port 8765
3. Restart extension

## Development

### File Structure

```
extension/
├── manifest.json          # Extension manifest
├── src/
│   ├── background/
│   │   └── background.js  # Email interception & analysis
│   ├── api/
│   │   └── backend_client.js  # API client
│   ├── ui/
│   │   ├── panel.html     # UI layout
│   │   ├── panel.css      # Styles
│   │   └── panel.js       # UI logic
│   └── utils/
│       └── constants.js   # Shared constants
├── icons/                 # Extension icons
└── README.md             # This file
```

### Testing

1. **Load extension in Thunderbird**
2. **Send yourself a test email** with keywords like:
   - "invoice" → Should categorize as Finance
   - "newsletter" → Should categorize as Newsletters
   - "urgent" → Should mark as high priority
   - "viagra" → Should mark as spam

3. **Check console logs:**
   - Open Thunderbird Developer Tools: `Ctrl+Shift+I`
   - Check Console tab for analysis logs

4. **Verify in panel:**
   - Select the test email
   - Click SpamSmartAI icon
   - Verify classification results

### Debugging

**Extension won't load:**
- Check manifest.json syntax: Use a JSON validator
- Check Thunderbird version: Must be 115+
- Check console for errors

**Backend connection fails:**
```bash
# Test backend manually
curl http://127.0.0.1:8765/health

# Check if port is open
lsof -i :8765

# View backend logs
cd ../backend
tail -f data/logs/app.log
```

**No analysis for emails:**
- Check background script console logs
- Verify `onNewMailReceived` listener is registered
- Check storage: `messenger.storage.local.get()`

## Phase 1 Limitations

- ❌ **No action extraction** (Phase 3)
- ❌ **No auto-reply suggestions** (Phase 3)
- ❌ **No feedback mechanism** (Phase 2)
- ⚠️ **Rule-based classification only** (ML in Phase 2)

## Architecture

### Data Flow

```
New Email
  ↓
Background Script (background.js)
  ↓
Extract email data
  ↓
Backend API (backend_client.js)
  ↓
POST /api/v1/email/analyze
  ↓
Store result in local storage
  ↓
Panel UI (panel.js)
  ↓
Display results
```

### API Communication

All API calls go through `backend_client.js`:
- `healthCheck()` - Check backend status
- `analyzeEmail(emailData)` - Analyze email
- `submitFeedback(feedbackData)` - Submit feedback (Phase 2)

### Storage

Analysis results stored in `messenger.storage.local`:
- Key format: `analysis_{messageId}`
- Cached for quick panel display
- Persists across Thunderbird restarts

## Browser Console

To view extension logs:
1. Open Thunderbird
2. Press `Ctrl+Shift+I` (Linux/Windows) or `Cmd+Opt+I` (Mac)
3. Go to Console tab
4. Look for messages prefixed with:
   - `✅` Success
   - `📧` Email processing
   - `🔍` Analysis
   - `❌` Errors

## Permissions

The extension requests these permissions:

- `messagesRead` - Read email content for analysis
- `accountsRead` - Identify email accounts
- `storage` - Store analysis results locally
- `http://127.0.0.1:8765/*` - Connect to local backend

**Privacy Note:** All data stays local. No external connections.

## Known Issues (Phase 1)

1. **Icons missing** - Create icon files (see `icons/ICONS-README.txt`)
2. **HTML body not extracted** - Only plain text body analyzed
3. **No threading support** - Each email analyzed independently
4. **No tag application** - Classifications displayed but not applied to emails

## Roadmap

**Phase 2:**
- Ollama ML integration
- Feedback mechanism
- Pattern learning
- Sender reputation

**Phase 3:**
- Action extraction
- Auto-reply suggestions
- Task integration
- Advanced UI features

## Support

For issues or questions:
1. Check console logs
2. Verify backend is running
3. Review MASTER-PLAN.md
4. Check SYSTEM-CONSTANTS.md for contracts

## License

TBD
