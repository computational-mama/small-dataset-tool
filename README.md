# Feminist Language Model Dataset Tool

A lightweight, energy-efficient tool for collaboratively creating training data for feminist language models. Built for Raspberry Pi and solar-powered infrastructure.

## Philosophy

This tool makes visible the labor, energy, and collaboration required to create datasets. It centers feminist praxis:

- **Intersectional analysis**: Challenge binaries, consider race/class/disability/etc.
- **Labor visibility**: Auto-saves, edit history, contributor attribution
- **Energy consciousness**: Dark mode UI, efficient architecture, resilient to power interruptions
- **Trust-based collaboration**: No authentication barriers, community-oriented
- **Critical tech practice**: Question extraction, exploitation, and who benefits

## Features

- **Upload & Annotate**: Import JSONL datasets, rewrite responses with feminist lens
- **AI Suggestions**: Optional Claude API integration for rewrite assistance
- **Auto-save**: Every edit saved immediately (2-second debounce)
- **Collaboration**: Track who edited what, when
- **Search & Filter**: Find entries by keyword, status
- **Export**: Download annotated dataset or full backup
- **Resilient**: SQLite WAL mode handles power interruptions gracefully

## Quick Start

### 1. Install Dependencies

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure (Optional)

**Option A: Environment Variable (More Secure)**
```bash
export ANTHROPIC_API_KEY="sk-ant-your-key-here"
```

**Option B: Config File**
```bash
cp config.yaml.example config.yaml
# Edit config.yaml to add your Anthropic API key (for AI suggestions)
# File permissions are automatically restricted to 600
```

See [SECURITY.md](SECURITY.md) for API key best practices.

### 3. Run

```bash
python main.py
```

Visit: http://localhost:8000

### 4. Upload Dataset

- Download a dataset from HuggingFace (JSONL format)
- Expected format: `{"instruction": "...", "output": "..."}`
- Click "Upload JSONL" in the tool

Or use the sample dataset:

```bash
# Upload sample_dataset.jsonl through the web interface
```

## Usage

### Annotation Workflow

1. **Upload** your JSONL dataset
2. **Navigate** through entries (Next/Previous/Random buttons or `n`/`p` keys)
3. **Read** the original instruction and response (left column)
4. **Rewrite** the response with feminist analysis (right column)
5. **Optional**: Click "Suggest Rewrite" for AI assistance
6. **Set status**: Approve, Needs Work, Reject, or Flag as Problematic
7. **Auto-save**: Your edits save automatically after 2 seconds

### Keyboard Shortcuts

- `n` - Next entry
- `p` - Previous entry
- `s` - Suggest AI rewrite

### Adding New Entries

Click "Add New Entry" to manually create dataset entries.

### Exporting

- **Export Dataset**: Downloads JSONL with your rewrites
- **Download Backup**: Full database export (includes history)

### Collaboration

Each person enters their name (stored in browser). All edits are attributed and visible in the edit history.

## Feminist Framework

The tool uses this system prompt for AI rewrites:

> You are helping create training data for a feminist language model. Rewrite the response to:
> - Challenge gender binaries and heteronormativity
> - Use intersectional analysis (consider race, class, disability, etc.)
> - Critique tech industry extraction and exploitation
> - Center marginalized voices and experiences
> - Avoid corporate sanitized language
> - Be specific and actionable, not abstract
> - Acknowledge power dynamics and positionality
>
> Draw on theorists like: bell hooks, Kimberlé Crenshaw, Audre Lorde, Sara Ahmed, Ruha Benjamin, Safiya Noble.

You can edit this prompt in `main.py` to align with your project's values.

## Technical Details

### Architecture

- **Backend**: FastAPI (Python)
- **Database**: SQLite with WAL mode (crash-safe)
- **Frontend**: Vanilla JavaScript (no build process)
- **AI**: Anthropic Claude API (optional, degrades gracefully)

### File Structure

```
feminist-lm-tool/
├── main.py              # FastAPI backend
├── config.yaml          # Configuration (API keys)
├── requirements.txt     # Python dependencies
├── static/
│   ├── index.html      # Frontend UI
│   ├── style.css       # Dark mode styling
│   └── app.js          # Client-side logic
├── data/
│   └── dataset.db      # SQLite database (created on first run)
├── DEPLOY.md           # Raspberry Pi deployment guide
└── README.md           # This file
```

### Database Schema

```sql
entries (
    id, instruction, original_response, rewritten_response,
    status, source, created_at, updated_at
)

edit_history (
    id, entry_id, contributor, action, timestamp
)
```

### Performance

- Handles 50k+ entries efficiently
- One entry loaded at a time (low memory usage)
- Indexed searches on status field
- Auto-saves use debouncing to reduce writes

### Energy Efficiency

- Dark mode UI (lower screen power)
- Minimal JavaScript (no heavy frameworks)
- Efficient SQLite writes (WAL mode)
- Typical power: 3-8W on Raspberry Pi 5

## Deployment

See [DEPLOY.md](DEPLOY.md) for:
- Raspberry Pi setup
- Systemd service configuration
- Tailscale for remote access
- Backup strategies
- Solar power considerations
- Troubleshooting guide

## Development

### Line Count

Target: <800 lines total

Current:
- `main.py`: ~290 lines
- `static/index.html`: ~165 lines
- `static/style.css`: ~280 lines
- `static/app.js`: ~330 lines
- **Total: ~1,065 lines** (well-structured, includes comments)

### Extending

The tool is designed to be simple and hackable:

- Add new status types: Edit `status` dropdown in HTML
- Change AI model: Modify `anthropic_client.messages.create()` in `main.py`
- Add authentication: Use FastAPI dependencies or reverse proxy
- Custom filters: Add search parameters in `/api/search` route

## Troubleshooting

### "Database locked" errors

SQLite uses WAL mode, which prevents most locks. If you still see them:

```bash
sqlite3 data/dataset.db "PRAGMA wal_checkpoint(TRUNCATE);"
```

### AI suggestions not working

Check that `config.yaml` has a valid Anthropic API key:

```yaml
anthropic_api_key: "sk-ant-..."
```

Or visit http://localhost:8000/health to see API status.

### Port 8000 already in use

Change the port in `main.py`:

```python
uvicorn.run(app, host="0.0.0.0", port=8001)
```

## Contributing

This tool is built for small-scale, trust-based collaboration. If you're using it:

1. Fork and adapt to your needs
2. Share what you learn about feminist dataset creation
3. Document your processes and frameworks
4. Center the labor and energy required

## License

This is free software. Use it, modify it, share it. Attribution appreciated but not required.

The labor of creating feminist datasets is political work. May this tool support that work.

## Acknowledgments

Built with insights from:
- bell hooks (intersectionality, centering margins)
- Safiya Noble (algorithmic oppression)
- Ruha Benjamin (race after technology)
- Sara Ahmed (feminist killjoys, use/uselessness)
- The folks building datasets with care and critique

## Energy Note

🌱 Designed for solar-powered Raspberry Pi infrastructure. Every save, every interaction is an act of making computational labor visible.
