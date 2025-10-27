# Installation Guide

## Prerequisites

- Python 3.9 or higher
- pip (Python package manager)
- ~100MB disk space

## Step-by-Step Installation

### 1. Clone or Download Project

If you have the files locally, navigate to the project directory:

```bash
cd feminist-lm-tool
```

### 2. Quick Install (Recommended)

Use the provided script:

```bash
chmod +x run.sh
./run.sh
```

This script will:
- Create a virtual environment
- Install all dependencies
- Create config file from template
- Start the server

### 3. Manual Installation

If you prefer manual setup:

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create config file
cp config.yaml.example config.yaml

# (Optional) Edit config.yaml to add Anthropic API key
nano config.yaml

# Run the server
python main.py
```

### 4. Verify Installation

Once running, you should see:

```
✓ Database initialized with WAL mode
✓ API key configured: True/False
INFO:     Uvicorn running on http://0.0.0.0:8000
```

Visit http://localhost:8000 in your browser.

## First Steps

### Upload Sample Dataset

1. Click "Upload JSONL" button
2. Select `sample_dataset.jsonl`
3. You should see "✓ Uploaded 10 entries"
4. The first entry will load automatically

### Try the Interface

- Navigate: Click "Next" or press `n` key
- Edit: Type in the right column text area
- Auto-save: Wait 2 seconds after typing
- Status: Click status buttons to mark entries
- Search: Type keywords like "gender" or "tech"

### Test AI Suggestions (Optional)

1. Get an Anthropic API key from https://console.anthropic.com/
2. Edit `config.yaml`:
   ```yaml
   anthropic_api_key: "sk-ant-your-key-here"
   ```
3. Restart the server
4. Click "✨ Suggest Rewrite" button on any entry

## Common Installation Issues

### "python3: command not found"

Install Python 3:
- **macOS**: `brew install python3`
- **Ubuntu/Debian**: `sudo apt install python3 python3-pip`
- **Windows**: Download from python.org

### "pip: command not found"

Install pip:
```bash
python3 -m ensurepip --upgrade
```

### "Permission denied" when running run.sh

Make it executable:
```bash
chmod +x run.sh
```

### Port 8000 already in use

Change the port in `main.py` (last line):
```python
uvicorn.run(app, host="0.0.0.0", port=8001)  # Use 8001 instead
```

### Virtual environment activation fails

**On Windows**, use:
```bash
venv\Scripts\activate
```

**On macOS/Linux**, use:
```bash
source venv/bin/activate
```

## Verifying Everything Works

After starting the server, check these endpoints:

1. **Main UI**: http://localhost:8000
   - Should show welcome message

2. **Health Check**: http://localhost:8000/health
   - Should return: `{"status":"healthy","database":"connected","ai":true/false}`

3. **Stats**: http://localhost:8000/api/stats
   - Should return: `{"total":0,"by_status":{},"completed":0,"remaining":0}`

## Next Steps

1. **Upload a dataset**: Use `sample_dataset.jsonl` or download one from HuggingFace
2. **Read the framework**: See `FRAMEWORK.md` for annotation guidelines
3. **Invite collaborators**: Share your local IP or set up Tailscale (see DEPLOY.md)
4. **Start annotating**: Begin rewriting responses with a feminist lens

## For Raspberry Pi Deployment

See [DEPLOY.md](DEPLOY.md) for:
- Systemd service setup
- Tailscale configuration
- Backup strategies
- Power management
- Troubleshooting

## Updating

To update to a new version:

```bash
source venv/bin/activate
pip install --upgrade -r requirements.txt
```

Restart the server if it's running.

## Uninstalling

To completely remove:

```bash
# Deactivate virtual environment
deactivate

# Remove project directory
cd ..
rm -rf feminist-lm-tool
```

**Note**: This will delete all your annotation work. Export your dataset first!

## Getting Help

If you encounter issues:

1. Check the troubleshooting section above
2. Check `DEPLOY.md` for more detailed troubleshooting
3. Look at the server logs for error messages
4. Verify your Python version: `python3 --version` (should be 3.9+)

## System Requirements

**Minimum**:
- Python 3.9+
- 512MB RAM
- 100MB disk space

**Recommended**:
- Python 3.11+
- 1GB RAM
- 500MB disk space (for larger datasets)

**For Raspberry Pi**:
- Raspberry Pi 4 or 5
- 2GB+ RAM recommended
- MicroSD card with 8GB+ space

---

**You're ready to start creating feminist datasets!** 🌱
