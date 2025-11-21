# Setup Instructions

## Prerequisites

### System Dependencies
```bash
# Install Python venv (if not already installed)
sudo apt install python3.12-venv

# Install Node.js (for extension development)
# Already available on this system
```

## Backend Setup

### 1. Create Virtual Environment
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Initialize Database
```bash
python -m app.core.init_db
```

### 4. Run Server
```bash
python -m app.main
```

Or:
```bash
uvicorn app.main:app --host 127.0.0.1 --port 8765 --reload
```

### 5. Verify Backend
Open in browser:
- http://127.0.0.1:8765/health
- http://127.0.0.1:8765/docs

## Extension Setup

### 1. Build Extension (if using build system)
```bash
cd extension
npm install
npm run build
```

### 2. Load in Thunderbird
1. Open Thunderbird
2. Go to Tools → Add-ons and Themes
3. Click gear icon → Debug Add-ons
4. Click "Load Temporary Add-on"
5. Navigate to `extension/` folder
6. Select `manifest.json`

## Troubleshooting

### Backend won't start
- Check Python version: `python3 --version` (need 3.11+)
- Check if port 8765 is available: `lsof -i :8765`
- Check database permissions in `data/` folder

### Extension won't load
- Check manifest.json syntax
- Check Thunderbird version (need 115+)
- Check browser console for errors

### Can't connect extension to backend
- Verify backend is running: `curl http://127.0.0.1:8765/health`
- Check CORS settings in backend
- Check extension permissions in manifest.json

## Next Steps

Once both backend and extension are running:
1. Send a test email to yourself
2. Check extension popup/panel for classification results
3. Verify data in database: `sqlite3 backend/data/spamsmartai.db`
