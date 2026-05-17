---
title: Indian Music Charts MCP Server
emoji: 🎵
colorFrom: yellow
colorTo: purple
sdk: docker
app_port: 7860
pinned: false
---

# Indian Music Charts MCP Server

A Model Context Protocol server that exposes real-time Indian music chart data — top songs and top albums filtered by regional language genre — powered by Apple's free iTunes RSS APIs.

## Connect

Any MCP client can connect to this server using Streamable HTTP transport:

```json
{
  "mcpServers": {
    "indian-music-charts": {
      "url": "https://<your-space>.hf.space/mcp"
    }
  }
}
```

## Available Tools

| Tool | Description | Example |
|------|-------------|---------|
| `list_genres` | All supported Indian music genres | "What genres are available?" |
| `get_top_songs` | Top songs chart by genre | "Top 10 Telugu songs right now" |
| `get_top_albums` | Top albums chart by genre | "Trending Bollywood albums today" |
| `get_top_songs_all_genres` | Top 5 songs across all genres | "What's trending in Indian music?" |

## Supported Genres

Bollywood, Tamil, Telugu, Punjabi, Marathi, Indian Pop, Devotional & Spiritual, Indian Classical, Carnatic Classical, Hindustani Classical, Punjabi Pop, Sufi & Ghazals

## How It Works — MCP Protocol Flow

All communication happens on a **single endpoint** (`/mcp`). The agent makes 3 sequential POST requests, differentiated by the `method` field:

```
Agent                                         MCP Server (/mcp)
  │                                                  │
  │  Step 1: "initialize"                            │
  │  Who are you? What can you do?                   │
  ├─────────────────────────────────────────────────►│
  │◄─────────────────────────────────────────────────┤  Server name + capabilities
  │                                                  │
  │  Step 2: "tools/list"                            │
  │  Show me your tools and their schemas            │
  ├─────────────────────────────────────────────────►│
  │◄─────────────────────────────────────────────────┤  4 tools + input/output schemas
  │                                                  │
  │  Step 3: "tools/call"                            │
  │  Call get_top_songs with genre="Telugu"           │
  ├─────────────────────────────────────────────────►│
  │◄─────────────────────────────────────────────────┤  Live chart data
  │                                                  │
```

### Step 1: Initialize

Agent asks the server to identify itself.

**Request:**
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "initialize",
  "params": {
    "protocolVersion": "2025-03-26",
    "capabilities": {},
    "clientInfo": { "name": "Claude", "version": "1.0" }
  }
}
```

**Response:**
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "protocolVersion": "2025-03-26",
    "capabilities": {
      "tools": { "listChanged": false }
    },
    "serverInfo": {
      "name": "Indian Music Charts",
      "version": "1.27.1"
    },
    "instructions": "Provides real-time Indian music chart data from iTunes India..."
  }
}
```

The server also returns a `Mcp-Session-Id` header that the agent must include in all subsequent requests.

### Step 2: Discover Tools

Agent asks what tools are available and how to call them.

**Request:**
```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "method": "tools/list",
  "params": {}
}
```

**Response:**
```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "result": {
    "tools": [
      {
        "name": "get_top_songs",
        "description": "Get the current top songs chart for an Indian music genre.",
        "inputSchema": {
          "type": "object",
          "properties": {
            "genre": { "type": "string" },
            "limit": { "type": "integer", "default": 10 }
          },
          "required": ["genre"]
        }
      },
      {
        "name": "get_top_albums",
        "description": "Get the current top albums chart for an Indian music genre.",
        "inputSchema": {
          "type": "object",
          "properties": {
            "genre": { "type": "string" },
            "limit": { "type": "integer", "default": 10 }
          },
          "required": ["genre"]
        }
      },
      {
        "name": "list_genres",
        "description": "List all supported Indian music genres with their iTunes genre IDs.",
        "inputSchema": { "type": "object", "properties": {} }
      },
      {
        "name": "get_top_songs_all_genres",
        "description": "Get top 5 songs from every supported Indian music genre in one call.",
        "inputSchema": { "type": "object", "properties": {} }
      }
    ]
  }
}
```

The agent now knows every tool's name, what it does, and exactly what arguments it accepts. This schema is auto-generated from the Python type hints in `server.py`.

### Step 3: Call a Tool

User asks "What are the top Telugu songs?" — the agent picks the right tool and calls it.

**Request:**
```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "method": "tools/call",
  "params": {
    "name": "get_top_songs",
    "arguments": { "genre": "Telugu", "limit": 3 }
  }
}
```

**Response:**
```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "result": {
    "content": [
      {
        "type": "text",
        "text": "{\"rank\": 1, \"name\": \"Champ Has Arrived\", \"artist\": \"Ghibran\", \"album\": \"BIKER (Original Background Score)\", \"release_date\": \"14 April 2026\", \"artwork_url\": \"https://...\", \"itunes_url\": \"https://...\", \"price\": \"₹ 12.00\"}"
      },
      {
        "type": "text",
        "text": "{\"rank\": 2, \"name\": \"Vachindamma\", \"artist\": \"Sid Sriram\", \"album\": \"Geetha Govindam\", ...}"
      },
      {
        "type": "text",
        "text": "{\"rank\": 3, \"name\": \"Om Namo Bhagavate Vasudevaya\", \"artist\": \"Vijay Prakash\", ...}"
      }
    ]
  }
}
```

The agent reads this structured data and generates a natural language answer for the user.

## Data Source

iTunes India purchase charts — ranked by paid downloads in a rolling ~24 hour window, updated multiple times daily. No API key required.

## Run Locally

```bash
pip install -r requirements.txt
python server.py
```

Server starts on `http://localhost:7860/mcp`
