"""
Feminist Language Model Dataset Creation Tool
Lightweight, resilient annotation tool for Raspberry Pi infrastructure
"""

import sqlite3
import json
import os
import signal
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional
from contextlib import contextmanager

import yaml
from fastapi import FastAPI, UploadFile, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from pydantic import BaseModel
import anthropic


# Configuration
CONFIG_PATH = "config.yaml"
DB_PATH = "data/dataset.db"
FEMINIST_SYSTEM_PROMPT = """You are helping create training data for a feminist language model. Rewrite the response to:
- Challenge gender binaries and heteronormativity
- Use intersectional analysis (consider race, class, disability, etc.)
- Critique tech industry extraction and exploitation
- Center marginalized voices and experiences
- Avoid corporate sanitized language
- Be specific and actionable, not abstract
- Acknowledge power dynamics and positionality

Draw on theorists like: bell hooks, Kimberlé Crenshaw, Audre Lorde, Sara Ahmed, Ruha Benjamin, Safiya Noble.

Keep the rewrite clear and educational, suitable for training a language model."""


# Pydantic models
class Entry(BaseModel):
    instruction: str
    original_response: Optional[str] = ""
    rewritten_response: Optional[str] = ""
    status: str = "needs-work"
    source: Optional[str] = ""


class SaveEntry(BaseModel):
    id: int
    rewritten_response: Optional[str] = ""
    status: Optional[str] = None
    contributor: Optional[str] = "anonymous"


class SuggestRewrite(BaseModel):
    instruction: str
    original_response: str


# Database setup
def init_db():
    """Initialize SQLite database with WAL mode for crash safety"""
    Path("data").mkdir(exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")

    # Create tables
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS entries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            instruction TEXT NOT NULL,
            original_response TEXT,
            rewritten_response TEXT,
            status TEXT DEFAULT 'needs-work',
            source TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS edit_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            entry_id INTEGER,
            contributor TEXT,
            action TEXT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (entry_id) REFERENCES entries(id)
        );

        CREATE INDEX IF NOT EXISTS idx_status ON entries(status);
        CREATE INDEX IF NOT EXISTS idx_entry_id ON edit_history(entry_id);
    """)

    conn.commit()
    conn.close()


@contextmanager
def get_db():
    """Context manager for database connections with retry logic"""
    max_attempts = 3
    attempt = 0

    while attempt < max_attempts:
        try:
            conn = sqlite3.connect(DB_PATH, timeout=10.0)
            conn.row_factory = sqlite3.Row
            yield conn
            conn.commit()
            conn.close()
            break
        except sqlite3.OperationalError as e:
            attempt += 1
            if attempt >= max_attempts:
                raise HTTPException(status_code=503, detail="Database locked, please try again")
            import time
            time.sleep(0.1 * (2 ** attempt))  # Exponential backoff


# Load config
def load_config():
    """Load configuration from YAML file"""
    if os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH) as f:
            return yaml.safe_load(f)
    return {}


def get_api_key():
    """Get API key from environment variable or config file (env takes precedence)"""
    # Try environment variable first (more secure)
    env_key = os.getenv("ANTHROPIC_API_KEY")
    if env_key:
        return env_key

    # Fall back to config file
    config = load_config()
    return config.get("anthropic_api_key")


# Initialize Anthropic client if API key available
anthropic_client = None
api_key = get_api_key()

if api_key:
    anthropic_client = anthropic.Anthropic(api_key=api_key)
    print(f"✓ API key loaded from {'environment' if os.getenv('ANTHROPIC_API_KEY') else 'config file'}")


# FastAPI app
app = FastAPI(title="Feminist LM Dataset Tool")


# Graceful shutdown handler
def signal_handler(sig, frame):
    print("\nShutting down gracefully...")
    sys.exit(0)


signal.signal(signal.SIGTERM, signal_handler)
signal.signal(signal.SIGINT, signal_handler)


# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    init_db()
    print("✓ Database initialized with WAL mode")


# Health check
@app.get("/health")
async def health_check():
    """Health check endpoint for monitoring"""
    try:
        with get_db() as conn:
            conn.execute("SELECT 1")
        return {"status": "healthy", "database": "connected", "ai": bool(anthropic_client)}
    except Exception as e:
        return JSONResponse(
            status_code=503,
            content={"status": "unhealthy", "error": str(e)}
        )


# Upload JSONL dataset
@app.post("/api/upload")
async def upload_dataset(file: UploadFile):
    """Upload JSONL dataset file"""
    if not file.filename.endswith('.jsonl'):
        raise HTTPException(status_code=400, detail="File must be JSONL format")

    content = await file.read()
    lines = content.decode('utf-8').strip().split('\n')

    entries_added = 0
    with get_db() as conn:
        for line in lines:
            if not line.strip():
                continue
            try:
                data = json.loads(line)
                conn.execute(
                    """INSERT INTO entries (instruction, original_response, source, status)
                       VALUES (?, ?, ?, 'needs-work')""",
                    (data.get('instruction', ''), data.get('output', ''), file.filename)
                )
                entries_added += 1
            except json.JSONDecodeError:
                continue

    return {"message": f"Uploaded {entries_added} entries", "count": entries_added}


# Get statistics
@app.get("/api/stats")
async def get_stats():
    """Get dataset statistics"""
    with get_db() as conn:
        total = conn.execute("SELECT COUNT(*) FROM entries").fetchone()[0]

        status_counts = {}
        for row in conn.execute("SELECT status, COUNT(*) as count FROM entries GROUP BY status"):
            status_counts[row['status']] = row['count']

    return {
        "total": total,
        "by_status": status_counts,
        "completed": status_counts.get('approved', 0),
        "remaining": total - status_counts.get('approved', 0)
    }


# Get entry by navigation
@app.get("/api/entry/{nav}")
async def get_entry(nav: str, current_id: Optional[int] = None):
    """
    Get entry by navigation type:
    - first: first entry
    - last: last entry
    - next: next after current_id
    - previous: previous before current_id
    - random: random incomplete entry
    - {id}: specific entry by ID
    """
    with get_db() as conn:
        if nav == "first":
            row = conn.execute("SELECT * FROM entries ORDER BY id LIMIT 1").fetchone()
        elif nav == "last":
            row = conn.execute("SELECT * FROM entries ORDER BY id DESC LIMIT 1").fetchone()
        elif nav == "next" and current_id:
            row = conn.execute(
                "SELECT * FROM entries WHERE id > ? ORDER BY id LIMIT 1",
                (current_id,)
            ).fetchone()
        elif nav == "previous" and current_id:
            row = conn.execute(
                "SELECT * FROM entries WHERE id < ? ORDER BY id DESC LIMIT 1",
                (current_id,)
            ).fetchone()
        elif nav == "random":
            row = conn.execute(
                "SELECT * FROM entries WHERE status != 'approved' ORDER BY RANDOM() LIMIT 1"
            ).fetchone()
        else:
            # Try to parse as ID
            try:
                entry_id = int(nav)
                row = conn.execute("SELECT * FROM entries WHERE id = ?", (entry_id,)).fetchone()
            except ValueError:
                raise HTTPException(status_code=400, detail="Invalid navigation parameter")

        if not row:
            raise HTTPException(status_code=404, detail="No entry found")

        # Get edit history
        history = conn.execute(
            "SELECT * FROM edit_history WHERE entry_id = ? ORDER BY timestamp DESC LIMIT 10",
            (row['id'],)
        ).fetchall()

        return {
            "id": row['id'],
            "instruction": row['instruction'],
            "original_response": row['original_response'] or "",
            "rewritten_response": row['rewritten_response'] or "",
            "status": row['status'],
            "source": row['source'] or "",
            "created_at": row['created_at'],
            "updated_at": row['updated_at'],
            "history": [dict(h) for h in history]
        }


# Save entry
@app.post("/api/entry/save")
async def save_entry(data: SaveEntry):
    """Save entry updates with auto-save"""
    with get_db() as conn:
        # Update entry
        updates = []
        params = []

        if data.rewritten_response is not None:
            updates.append("rewritten_response = ?")
            params.append(data.rewritten_response)

        if data.status:
            updates.append("status = ?")
            params.append(data.status)

        updates.append("updated_at = ?")
        params.append(datetime.now().isoformat())

        params.append(data.id)

        conn.execute(
            f"UPDATE entries SET {', '.join(updates)} WHERE id = ?",
            params
        )

        # Log to history
        action = f"Updated: status={data.status}" if data.status else "Edited response"
        conn.execute(
            "INSERT INTO edit_history (entry_id, contributor, action) VALUES (?, ?, ?)",
            (data.id, data.contributor, action)
        )

    return {"success": True, "saved_at": datetime.now().isoformat()}


# Add new entry
@app.post("/api/entry/new")
async def add_entry(entry: Entry):
    """Add new entry manually"""
    with get_db() as conn:
        cursor = conn.execute(
            """INSERT INTO entries (instruction, original_response, status, source)
               VALUES (?, ?, ?, 'manual')""",
            (entry.instruction, entry.original_response, entry.status)
        )
        new_id = cursor.lastrowid

    return {"id": new_id, "message": "Entry created"}


# AI suggestion
@app.post("/api/suggest")
async def suggest_rewrite(data: SuggestRewrite):
    """Get AI rewrite suggestion using Anthropic API"""
    if not anthropic_client:
        raise HTTPException(
            status_code=503,
            detail="Anthropic API not configured. Add your API key to config.yaml"
        )

    try:
        message = anthropic_client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=1024,
            system=FEMINIST_SYSTEM_PROMPT,
            messages=[{
                "role": "user",
                "content": f"Original instruction: {data.instruction}\n\nOriginal response: {data.original_response}\n\nPlease rewrite the response following feminist principles."
            }]
        )

        suggestion = message.content[0].text
        return {"suggestion": suggestion}

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"AI suggestion failed: {str(e)}"
        )


# Export dataset
@app.get("/api/export")
async def export_dataset():
    """Export dataset as JSONL"""
    with get_db() as conn:
        rows = conn.execute("""
            SELECT id, instruction, original_response, rewritten_response, status, source,
                   (SELECT contributor FROM edit_history
                    WHERE entry_id = entries.id
                    ORDER BY timestamp DESC LIMIT 1) as last_contributor
            FROM entries
            ORDER BY id
        """).fetchall()

    def generate():
        for row in rows:
            entry = {
                "instruction": row['instruction'],
                "output": row['rewritten_response'] or row['original_response'],
                "original_output": row['original_response'],
                "status": row['status'],
                "contributor": row['last_contributor'],
                "source": row['source']
            }
            yield json.dumps(entry) + "\n"

    return StreamingResponse(
        generate(),
        media_type="application/x-ndjson",
        headers={"Content-Disposition": f"attachment; filename=dataset_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jsonl"}
    )


# Backup database
@app.get("/api/backup")
async def backup_database():
    """Download full database backup as JSON"""
    with get_db() as conn:
        entries = conn.execute("SELECT * FROM entries ORDER BY id").fetchall()
        history = conn.execute("SELECT * FROM edit_history ORDER BY entry_id, timestamp").fetchall()

    backup_data = {
        "exported_at": datetime.now().isoformat(),
        "entries": [dict(e) for e in entries],
        "history": [dict(h) for h in history]
    }

    return JSONResponse(
        content=backup_data,
        headers={"Content-Disposition": f"attachment; filename=backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"}
    )


# Search entries
@app.get("/api/search")
async def search_entries(q: str):
    """Search entries by keyword"""
    with get_db() as conn:
        rows = conn.execute(
            """SELECT id, instruction, status FROM entries
               WHERE instruction LIKE ? OR original_response LIKE ? OR rewritten_response LIKE ?
               LIMIT 100""",
            (f"%{q}%", f"%{q}%", f"%{q}%")
        ).fetchall()

    return {"results": [dict(r) for r in rows]}


# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")


# Serve index.html at root
@app.get("/")
async def read_root():
    return FileResponse("static/index.html")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
