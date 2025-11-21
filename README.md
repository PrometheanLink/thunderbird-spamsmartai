# Thunderbird SpamSmartAI

Intelligent email management for Thunderbird using local AI with continuous learning.

## Project Status
🚧 **In Development** - Phase 1 & 2 Complete (Foundation + Core Intelligence)

### Completed Features
✅ **Phase 1**: FastAPI backend, SQLite database, Thunderbird extension, REST API
✅ **Phase 2**: Ollama LLM integration, pattern learning, sender reputation, feedback system

## Quick Links
- [Development Guide](./claude.md) - Comprehensive guide for AI-assisted development
- [Planning Documents](./planning/) - Project planning and specifications
- [Backend](./backend/) - Python FastAPI service
- [Extension](./extension/) - Thunderbird MailExtension

## Overview
SpamSmartAI is a Thunderbird extension that uses local AI (Ollama) to:
- Intelligently categorize emails based on context
- Detect and filter spam with advanced learning
- Score email priority
- Extract actionable items (meetings, tasks, deadlines)
- Suggest draft responses
- **Learn from your feedback** to improve over time

## Key Features
✨ **Smart Categorization** - Context-aware sorting, not just keyword matching
🛡️ **Advanced Spam Detection** - Beyond traditional filters
🧠 **Continuous Learning** - Gets better as you use it
🔒 **Privacy First** - Everything runs locally, no data leaves your machine
⚡ **Fast & Efficient** - Optimized for real-time processing

## Architecture
- **Backend**: Python + FastAPI + Ollama + SQLite
- **Extension**: JavaScript + Thunderbird MailExtension API
- **AI**: Local LLM (Llama, Mistral, etc.) via Ollama
- **Learning**: Feedback-driven pattern recognition

## Prerequisites
- Python 3.11+
- Node.js 18+
- Ollama installed and running
- Thunderbird 115+

## Project Structure
```
thunderbird-spamsmartai/
├── planning/          Project documentation and specs
├── backend/           Python FastAPI service
├── extension/         Thunderbird extension
├── database/          Schema and migrations
├── docs/              User & developer docs
├── tests/             Test suites
├── config/            Configuration files
└── claude.md          AI development guide
```

## Getting Started
See [claude.md](./claude.md) for detailed setup instructions.

## Development Philosophy
- Start simple, iterate based on real use
- Privacy and security first
- Learn from user feedback
- No over-engineering
- Local-first, always

## License
TBD

## Author
Prometheus - PrometheanLink Internal Projects
