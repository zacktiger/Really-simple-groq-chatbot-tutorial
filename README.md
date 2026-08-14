# Really Simple Groq Chatbot

A minimal chatbot: a **FastAPI** backend that talks to the **Groq** API, and a **React + Vite + Tailwind** frontend. Conversation history is kept per `conversation_id` so the model has context across turns.

Built as a tutorial project — small enough to read end to end in a few minutes.

## Stack

| Layer    | Tech                                                   |
| -------- | ------------------------------------------------------ |
| Backend  | FastAPI, Uvicorn, Pydantic, `groq` SDK, python-dotenv   |
| Frontend | React 19, Vite, Tailwind CSS                            |
| Model    | `llama-3.1-8b-instant` via Groq                         |

## Project layout

```
.
├── backend/
│   ├── app.py            # FastAPI app + /chat endpoint
│   ├── requirements.txt
│   └── .env.example      # copy to .env and add your key
└── frontend/
    ├── src/App.jsx       # chat UI
    └── package.json
```

## Getting started

You'll need Python 3.9+, Node 18+, and a [Groq API key](https://console.groq.com/keys).

### 1. Backend

```bash
cd backend
python -m venv .venv

# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

Create `backend/.env` from the example and paste in your key:

```bash
cp .env.example .env      # Windows: copy .env.example .env
```

```
GROQ_API_KEY=gsk_your_actual_key_here
```

Run it:

```bash
python app.py
```

The API is now on `http://127.0.0.1:8000` (docs at `/docs`).

### 2. Frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the URL Vite prints (usually `http://localhost:5173`) and start chatting.

## API

### `POST /chat`

**Request**

```json
{
  "message": "Hello!",
  "role": "user",
  "conversation_id": "abc123"
}
```

`role` is optional and defaults to `"user"`. Reuse the same `conversation_id` across
requests to continue a conversation; a new id starts a fresh one.

**Response**

```json
{
  "response": "Hi! How can I help you today?",
  "conversation_id": "abc123"
}
```

Try it from the shell:

```bash
curl -X POST http://127.0.0.1:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"Hello!","conversation_id":"abc123"}'
```

## Notes & limitations

This is a tutorial app, not a production service:

- **Conversations live in memory.** They're gone when the server restarts, and won't be
  shared across multiple worker processes. Swap in Redis or a database for anything real.
- **CORS is wide open** (`allow_origins=["*"]`). Restrict it to your actual frontend origin
  before deploying.
- **No auth or rate limiting.** Anyone who can reach the endpoint can spend your Groq quota.
- **History grows unbounded** — a long conversation will eventually exceed the model's
  context window. Trim or summarize older messages if you keep chatting.

## License

MIT — see [LICENSE](LICENSE).
