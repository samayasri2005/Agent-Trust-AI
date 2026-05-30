# AgentTrust AI

AgentTrust AI analyzes multi-agent AI architectures for trust boundaries, privilege escalation paths, prompt injection propagation, sensitive tool access, and risky communication paths.

## Stack

- Next.js 15, TypeScript, TailwindCSS, shadcn-style components
- FastAPI, Pydantic v2
- Gemini 2.5 Pro
- Enkrypt AI SDK
- NetworkX and PyVis

## Project Layout

```text
backend/   FastAPI trust analysis API
frontend/  Next.js dashboard
```

## Quick Start

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

Open `http://localhost:3000`.

## Environment

Set these values for live model and guardrail integrations:

- `GEMINI_API_KEY`
- `ENKRYPT_API_KEY`
- `NEXT_PUBLIC_API_BASE_URL`

When provider credentials are missing, the backend returns deterministic local analysis so the app remains usable in development.

