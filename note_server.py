import os
import sys
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from mcp.server.fastmcp import FastMCP

DB_PATH = Path(os.environ.get("NOTE_STORE_DB_PATH", Path(__file__).parent / "notes.db"))

mcp = FastMCP("Note Store")


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            title      TEXT NOT NULL,
            content    TEXT NOT NULL,
            tags       TEXT,
            created_at TEXT
        )
    """)
    conn.commit()
    conn.close()


@mcp.tool()
def save_note(title: str, content: str, tags: str = "") -> str:
    """Save a new note. Tags are comma-separated e.g. 'work,python'"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.execute(
        "INSERT INTO notes (title, content, tags, created_at) VALUES (?, ?, ?, ?)",
        (title, content, tags, datetime.now(timezone.utc).isoformat())
    )
    conn.commit()
    conn.close()
    return f"Note saved with ID {cursor.lastrowid}"


@mcp.tool()
def list_notes() -> str:
    """List all saved notes with their ID, title, tags and date."""
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute(
        "SELECT id, title, tags, created_at FROM notes ORDER BY created_at DESC"
    ).fetchall()
    conn.close()
    if not rows:
        return "No notes found."
    return "\n".join(
        f"[{r[0]}] {r[1]} | tags: {r[2]} | {r[3]}" for r in rows
    )


@mcp.tool()
def get_note(id: int) -> str:
    """Get the full content of a note by its ID."""
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute(
        "SELECT id, title, content, tags, created_at FROM notes WHERE id = ?",
        (id,)
    ).fetchone()
    conn.close()
    if not row:
        return f"No note found with ID {id}."
    return f"[{row[0]}] {row[1]}\n\nContent:\n{row[2]}\n\nTags: {row[3]}\nCreated: {row[4]}"


@mcp.tool()
def search_notes(query: str) -> str:
    """Search notes by keyword across title, content and tags."""
    conn = sqlite3.connect(DB_PATH)
    pattern = f"%{query}%"
    rows = conn.execute(
        "SELECT id, title, tags FROM notes WHERE title LIKE ? OR content LIKE ? OR tags LIKE ?",
        (pattern, pattern, pattern)
    ).fetchall()
    conn.close()
    if not rows:
        return f"No notes found matching '{query}'."
    return "\n".join(
        f"[{r[0]}] {r[1]} | tags: {r[2]}" for r in rows
    )


@mcp.tool()
def delete_note(id: int) -> str:
    """Delete a note by its ID."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.execute("DELETE FROM notes WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    if cursor.rowcount == 0:
        return f"No note found with ID {id}."
    return f"Note {id} deleted."


if __name__ == "__main__":
    init_db()
    transport = "sse" if "--transport" in sys.argv and "sse" in sys.argv else "stdio"
    mcp.run(transport=transport)
