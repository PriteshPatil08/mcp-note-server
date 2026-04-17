# mcp-note-server

A lightweight [Model Context Protocol (MCP)](https://modelcontextprotocol.io) server for saving, retrieving, and searching notes — backed by SQLite.

Works with Claude Code and any MCP-compatible AI client.

## Features

- Save notes with title, content, and tags
- List, retrieve, and search notes by keyword
- Delete notes by ID
- SQLite backend — zero infrastructure, single file
- Configurable DB path via `NOTE_STORE_DB_PATH` env var
- Supports both `stdio` (local) and `SSE` (network) transports
- Docker-ready

## Installation

```bash
pip install mcp-note-server
```

## Claude Code Configuration

Add this to your `~/.claude.json` under `mcpServers` for global access:

```json
{
  "mcpServers": {
    "note-store": {
      "type": "stdio",
      "command": "mcp-note-server"
    }
  }
}
```

Or via the Claude Code CLI:

```bash
claude mcp add note-store mcp-note-server
```

## Docker

Build and run as a networked SSE server:

```bash
docker build -t mcp-note-server .
docker run -p 8000:8000 -v /your/data:/data mcp-note-server
```

Then point your MCP client at `http://localhost:8000/sse`.

To persist notes, mount a local directory to `/data` — the DB lives at `/data/notes.db`.

## Available Tools

| Tool | Description |
|---|---|
| `save_note` | Save a note with title, content, and tags |
| `list_notes` | List all notes with ID, title, tags, and date |
| `get_note` | Retrieve full content of a note by ID |
| `search_notes` | Search notes by keyword across title, content, and tags |
| `delete_note` | Delete a note by ID |
