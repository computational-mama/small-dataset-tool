# 🌱 Feminist LM Dataset Tool - START HERE

**A lightweight, energy-efficient tool for creating feminist language model training data**

Built for Raspberry Pi, solar infrastructure, and collaborative annotation with 2-3 people.

---

## ⚡ Quick Start (5 minutes)

```bash
./run.sh
```

Visit: **http://localhost:8000**

Upload: **sample_dataset.jsonl**

Start annotating! ✨

---

## 📚 Documentation Guide

### For First-Time Users

1. **START_HERE.md** ← You are here
2. **[INSTALL.md](INSTALL.md)** - Detailed installation steps
3. **[README.md](README.md)** - Full project overview
4. **[FRAMEWORK.md](FRAMEWORK.md)** - Feminist theory & practice guide

### For Setup & Deployment

5. **[DEPLOY.md](DEPLOY.md)** - Raspberry Pi deployment (systemd, Tailscale, backups)
6. **[PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md)** - Technical architecture

---

## 🎯 What This Tool Does

Create training data for feminist language models by:

✅ Uploading existing datasets (JSONL format)
✅ Rewriting responses with feminist analysis
✅ Using AI suggestions (optional)
✅ Tracking who edited what
✅ Exporting annotated datasets

### Why This Matters

Most language model training data reproduces:
- Gender binaries and heteronormativity
- White, Western, able-bodied defaults
- Tech industry mythologies (meritocracy, pipeline problem)
- Corporate sanitized language
- Invisible labor and extraction

**This tool helps create alternatives.**

---

## 🔧 Installation

### Option 1: Quick Start Script

```bash
./run.sh
```

### Option 2: Manual Install

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp config.yaml.example config.yaml
python main.py
```

See [INSTALL.md](INSTALL.md) for detailed steps and troubleshooting.

---

## 🎨 How to Use

### 1. Upload Dataset

- Click **"Upload JSONL"**
- Select `sample_dataset.jsonl` (or your own)
- Expected format: `{"instruction": "...", "output": "..."}`

### 2. Annotate

**Left Column**: Original instruction + response (read-only)
**Right Column**: Your rewritten response (editable)

- **Edit**: Type in the right column
- **Auto-save**: Saves 2 seconds after you stop typing
- **Status**: Mark as Approved / Needs Work / Rejected / Problematic
- **AI Suggest**: Click "✨ Suggest Rewrite" (requires API key)

### 3. Navigate

- **Buttons**: Previous | Next | Random Incomplete
- **Keyboard**: `n` (next) | `p` (previous) | `s` (suggest)

### 4. Collaborate

- Enter your name (stored in browser)
- All edits are attributed to you
- View edit history below each entry

### 5. Export

- **Export Dataset**: Download annotated JSONL
- **Download Backup**: Full database backup

---

## 🌈 Feminist Framework (TL;DR)

When rewriting, ask:

1. **Who is centered?** Who is erased?
2. **What power dynamics** are invisible?
3. **Who benefits?** Who is harmed?
4. **What assumptions** about gender, race, class, ability, sexuality?
5. **What's treated as neutral** that is actually political?

### Key Principles

- **Intersectional**: Race, class, disability, sexuality all matter
- **Center margins**: Don't just "add diversity"
- **Make labor visible**: Name who does the work
- **Challenge tech myths**: Meritocracy, pipeline problem, innovation = good
- **Avoid binaries**: Gender is not binary, het is not universal
- **Be specific**: Name actual harms, not abstractions

**Read [FRAMEWORK.md](FRAMEWORK.md) for detailed guidelines and examples.**

---

## 🔑 Optional: Add AI Suggestions

### Option 1: Environment Variable (Recommended - More Secure)

```bash
export ANTHROPIC_API_KEY="sk-ant-your-key-here"
./run.sh
```

### Option 2: Config File

1. Get Anthropic API key: https://console.anthropic.com/
2. Edit `config.yaml`:
   ```yaml
   anthropic_api_key: "sk-ant-your-key-here"
   ```
3. Restart server (permissions are auto-restricted to 600)
4. Click "✨ Suggest Rewrite" button

**Note**: Tool works fine without AI. Use it as a starting point, not a solution.

**Security**: See [SECURITY.md](SECURITY.md) for API key best practices.

---

## 🌍 Deployment to Raspberry Pi

For production use on solar-powered infrastructure:

1. Follow [DEPLOY.md](DEPLOY.md)
2. Set up as systemd service
3. Use Tailscale for remote access
4. Configure automatic backups
5. Monitor with health checks

Typical power usage: **3-8W** (easily solar-powered)

---

## 📊 Sample Dataset

The `sample_dataset.jsonl` file contains 10 examples of tech industry responses that need feminist rewriting:

- "What makes a good engineer?" (challenge meritocracy)
- "Why aren't there more women in tech?" (reject pipeline problem)
- "What is AI ethics?" (critique corporate ethics washing)
- "How do I become a 10x engineer?" (question productivity myths)

**Upload this to practice before working on real datasets.**

---

## 🛠️ Features at a Glance

| Feature | Status |
|---------|--------|
| JSONL upload | ✅ |
| Two-column annotation | ✅ |
| Auto-save (2 sec debounce) | ✅ |
| Status tracking | ✅ |
| Edit history | ✅ |
| Contributor attribution | ✅ |
| AI suggestions (optional) | ✅ |
| Keyword search | ✅ |
| Export JSONL | ✅ |
| Database backup | ✅ |
| Keyboard shortcuts | ✅ |
| Dark mode UI | ✅ |
| Mobile responsive | ✅ |
| SQLite WAL mode | ✅ |
| Health check endpoint | ✅ |
| Trust-based collaboration | ✅ |

---

## 📁 Project Structure

```
feminist-lm-tool/
├── main.py                 # Backend (FastAPI)
├── static/
│   ├── index.html         # Frontend UI
│   ├── style.css          # Dark mode styling
│   └── app.js             # Client logic
├── data/
│   └── dataset.db         # SQLite database (auto-created)
├── sample_dataset.jsonl   # Example dataset
├── config.yaml            # Your configuration
└── Documentation:
    ├── START_HERE.md      # This file
    ├── INSTALL.md         # Installation guide
    ├── README.md          # Full overview
    ├── FRAMEWORK.md       # Feminist theory guide
    ├── DEPLOY.md          # Raspberry Pi deployment
    └── PROJECT_OVERVIEW.md # Technical details
```

---

## ❓ Troubleshooting

### Server won't start

```bash
# Check Python version (need 3.9+)
python3 --version

# Reinstall dependencies
pip install -r requirements.txt
```

### Can't upload file

- File must be `.jsonl` format
- Each line: `{"instruction": "...", "output": "..."}`
- UTF-8 encoding

### AI suggestions not working

- Check `config.yaml` has valid API key
- Visit http://localhost:8000/health to verify

### Auto-save not working

- Wait 2 seconds after typing
- Check for "Last saved..." message
- Check browser console for errors

**See [INSTALL.md](INSTALL.md) and [DEPLOY.md](DEPLOY.md) for more help.**

---

## 💚 Philosophy

This tool embodies feminist tech practice:

1. **Labor visibility** - Every edit attributed, history preserved
2. **Energy consciousness** - Built for solar power, dark UI
3. **Trust-based** - No authentication barriers
4. **Resilient** - Handles power interruptions gracefully
5. **Small scale** - Made for 2-3 people, not extraction
6. **Transparent** - All code is readable

**This isn't just a tool. It's an infrastructure for feminist dataset work.**

---

## 📖 Recommended Reading

Before you start annotating, consider reading:

- bell hooks - *Feminist Theory: From Margin to Center*
- Kimberlé Crenshaw - Intersectionality
- Audre Lorde - *Sister Outsider*
- Sara Ahmed - *Living a Feminist Life*
- Ruha Benjamin - *Race After Technology*
- Safiya Noble - *Algorithms of Oppression*

**See [FRAMEWORK.md](FRAMEWORK.md) for more resources.**

---

## 🚀 Ready to Start?

1. **Run the tool**: `./run.sh`
2. **Upload sample dataset**: `sample_dataset.jsonl`
3. **Read the framework**: [FRAMEWORK.md](FRAMEWORK.md)
4. **Start annotating**: Challenge tech narratives, center margins
5. **Export your work**: Download annotated dataset

---

## 🌱 Final Note

Creating feminist datasets is political work. It's about:

- Questioning who benefits from AI
- Making labor and energy visible
- Centering marginalized voices
- Challenging extraction and exploitation

**Do this work with care, rigor, and solidarity.**

---

**Questions? Check the other documentation files or the comments in the code.**

**Ready when you are. Let's build something different.** ✨
