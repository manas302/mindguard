# MindGuard

A conversational support assistant with crisis-aware safety routing and cross-session memory, built for the MindGuard Human Crisis and Intervention Detection project.

## Why this isn't "just a ChatGPT wrapper"

MindGuard is purpose-built around one job: supportive conversation with a deterministic safety layer for crisis-level messages. Unlike a general-purpose LLM chat product:

- **Crisis detection bypasses the LLM entirely.** Messages matching crisis patterns are routed to a fixed, pre-written safety response (helpline numbers, grounding guidance) instead of relying on model-generated text in the moment it matters most.
- **Two-layer memory.** Short-term memory (full history within a conversation thread) and long-term memory (durable facts extracted and persisted across sessions) work together so the assistant's context grows over time, not just within a single chat window.
- **Narrow system prompt.** The assistant is tuned for one purpose — it won't context-switch into code generation, essay writing, or unrelated general Q&A.

## Tech stack

- **Backend:** FastAPI, SQLAlchemy, SQLite
- **LLM:** Groq API (`llama-3.3-70b-versatile`)
- **Frontend:** React + Vite

## Project structure

```
mindguard/
├── backend/
│   ├── main.py              # FastAPI app, chat + conversation endpoints
│   ├── config.py            # Settings (Groq key, model name, DB path)
│   ├── database.py          # SQLAlchemy models (Message, UserMemory)
│   ├── groq_service.py      # Groq calls, prompt building, memory extraction
│   ├── requirements.txt
│   └── .env.example
└── mindguard-frontend/
    ├── src/
    │   ├── App.jsx
    │   ├── components/       # Sidebar, ChatWindow, MessageBubble, etc.
    │   ├── hooks/useChat.js
    │   └── api/chatApi.js
    ├── package.json
    └── .env.example
```

## Setup

### Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux

pip install -r requirements.txt
cp .env.example .env         # then add your GROQ_API_KEY
uvicorn main:app --reload
```

Runs at `http://localhost:8000`. API docs at `http://localhost:8000/docs`.

### Frontend

```bash
cd mindguard-frontend
npm install
cp .env.example .env
npm run dev
```

Runs at `http://localhost:5173`.

## Environment variables

**backend/.env**
```
GROQ_API_KEY=your_groq_api_key_here
```

**mindguard-frontend/.env**
```
VITE_API_URL=http://localhost:8000
```

## How memory works

1. Every message is stored in SQLite tagged with a `conversation_id`.
2. On each request, the full thread history is sent to Groq as context (short-term memory).
3. Periodically, the backend asks Groq to extract durable facts (name, ongoing concerns) from recent messages and stores them in a separate `UserMemory` table.
4. These facts are injected into the system prompt on future conversations, even new ones — giving the assistant continuity across sessions, not just within one open chat.

## Roadmap

- [ ] Crisis-keyword detection layer with hardcoded safety responses
- [ ] Deploy backend (Render/Railway) and frontend (Vercel/Netlify)
- [ ] Rate limiting per user
- [ ] Conversation titles (auto-generated from first message)