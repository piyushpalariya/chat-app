# Nexus Real-Time Chat

A full-stack real-time chat application built with **FastAPI**, **WebSockets**, **SQLite**, and **Redis**. Features a vanilla JS frontend served directly by the backend.

---

## Features

### Authentication
- JWT-based login and registration
- Secure password hashing with `bcrypt`
- Token expiry configurable via environment variable

### Messaging
- **Real-time messaging** over WebSockets (token-authenticated)
- **Edit messages** in real-time — edits broadcast instantly to all room members
- **Message history** 
- **Read receipts** 

### Rooms
- Create **public group rooms**
- Create or open **private (DM) rooms** between two users
- **Clear chat history** (per-user, non-destructive)
- **Delete a room** (private) or **delete a group** (owner only)

### Room Members
- **Add members** to a group room (owner only)
- **Remove members** from a group room (owner only)
- **Leave** a room
- List all members of a room

### User Blocking
- Block / unblock other users
- Blocked users cannot send messages or initiate DMs

### Real-Time Infrastructure
- **WebSocket connection manager** — supports multiple concurrent connections per user
- **Redis Pub/Sub** — optional; enables multi-process / multi-instance broadcasting
  - Falls back gracefully to in-process broadcast when Redis is disabled
- **Typing indicators** — `typing.start` / `typing.stop` events broadcast to room members
- **Ping/pong** keepalive support

### API & Backend
- Built with **FastAPI** (
- **SQLAlchemy** ORM with SQLite (easy to swap to PostgreSQL)
- Health check endpoint at `/health` (reports DB and Redis status)
- No-cache headers on JS assets for frictionless development

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | FastAPI, Uvicorn |
| ORM | SQLAlchemy |
| Database | SQLite (default) |
| Real-time | WebSockets + Redis Pub/Sub |
| Auth | JWT (`python-jose`), bcrypt (`passlib`) |
| Frontend | Vanilla JS, served as static files |

---

## Project Structure

```
chat app/
├── app/
│   ├── api/
│   │   └── routes/          # auth, rooms, members, messages, blocks, websocket
│   ├── core/
│   │   ├── config.py        # Settings loaded from .env
│   │   └── security.py      # JWT helpers
│   ├── db/
│   │   ├── models/          # SQLAlchemy models (User, Room, Message, Block, ...)
│   │   └── session.py       # DB engine & session factory
│   ├── realtime/
│   │   ├── connection_manager.py  # WebSocket connection tracking
│   │   ├── redis_manager.py       # Redis Pub/Sub client
│   │   ├── broadcasting.py        # Helpers to broadcast events
│   │   └── websocket_handlers.py  # Event dispatch logic
│   └── main.py              # FastAPI app, router registration, lifespan
├── static/
│   ├── index.html
│   ├── css/
│   └── js/                  # Vanilla JS modules (auth, chat, rooms, socket, ui)
├── .env.example
├── compose.yml              # Redis Docker Compose
├── requirements.txt
└── start.py                 # Entrypoint (uvicorn)
```

---

## Getting Started

### Prerequisites

- Python 3.11+
- (Optional) Docker — for Redis

### 1. Clone & install dependencies

```bash
git clone <repo-url>
cd "chat app"
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
```

Edit `.env` to set your values:

```env
APP_NAME=Nexus Real-Time Chat
DATABASE_URL=sqlite:///./chat_app.db
REDIS_URL=redis://localhost:6379/0
REDIS_ENABLED=true          # set to false to run without Redis
SECRET_KEY=replace-with-a-long-random-secret
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
MESSAGE_HISTORY_LIMIT=50
```

> **Generate a secret key:**
> ```bash
> python -c "import secrets; print(secrets.token_hex(32))"
> ```

### 3. (Optional) Start Redis

If `REDIS_ENABLED=true`, start Redis via Docker:

```bash
docker compose up -d
```

Or skip this and set `REDIS_ENABLED=false` in `.env` — the app falls back to in-process broadcasting.

### 4. Run the app

```bash
python start.py
```

The server starts at **http://localhost:8000**.

- **Frontend:** http://localhost:8000
- **Health check:** http://localhost:8000/health

---

## WebSocket Events

Connect to `ws://localhost:8000/ws/<jwt_token>`.

| Event type | Direction | Description |
|---|---|---|
| `message.send` | Client → Server | Send a message to a room |
| `message.edit` | Client → Server | Edit an existing message |
| `room.read` | Client → Server | Mark a room as read |
| `typing.start` | Client → Server | Broadcast typing started |
| `typing.stop` | Client → Server | Broadcast typing stopped |
| `ping` | Client → Server | Keepalive ping |
| `message.new` | Server → Client | New message delivered |
| `message.updated` | Server → Client | Edited message broadcast |
| `typing` | Server → Client | Typing indicator from another user |
| `read_receipt` | Server → Client | Read receipt update |

---

## Environment Variables Reference

| Variable | Default | Description |
|---|---|---|
| `APP_NAME` | `Nexus Real-Time Chat` | Application display name |
| `DATABASE_URL` | `sqlite:///./chat_app.db` | SQLAlchemy database URL |
| `REDIS_URL` | `redis://localhost:6379/0` | Redis connection string |
| `REDIS_ENABLED` | `true` | Enable/disable Redis Pub/Sub |
| `SECRET_KEY` | — | **Required.** JWT signing secret |
| `ALGORITHM` | `HS256` | JWT algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `30` | Token lifetime in minutes |
| `MESSAGE_HISTORY_LIMIT` | `50` | Default messages returned per fetch |
