# Smart Research AI

A beginner-friendly full-stack research assistant built using React, Python, FastAPI, MongoDB and Docker.

## Features
- User registration and login with password hashing and JWT
- Structured topic research with AI provider integration or demo mode
- Text summarizer (short, detailed and bullet-point formats)
- Personal research history with search
- Create, search and delete personal notes
- Dashboard counts and recent research
- Copy research output
- Docker Compose for frontend, backend and MongoDB

## Run with Docker
1. Install and start Docker Desktop.
2. Copy `.env.example` to `.env`.
3. Optionally add an AI provider key. Without it, demo mode works.
4. From this folder run:
   ```powershell
   docker compose up --build
   ```
5. Open http://localhost:5173. API docs: http://localhost:8000/docs.

Stop with Ctrl+C. Use `docker compose down` to remove containers. MongoDB data remains in its volume.

## Run locally on Windows
Start MongoDB first. In one PowerShell:
```powershell
cd backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:MONGO_URI="mongodb://localhost:27017"
$env:SECRET_KEY="local-development-secret"
uvicorn app.main:app --reload
```
In another PowerShell:
```powershell
cd frontend
npm install
npm run dev
```

## API endpoints
Auth: POST `/api/auth/register`, POST `/api/auth/login`, GET `/api/auth/me`
Research: POST `/api/research`, GET `/api/research`, GET `/api/research/{id}`, DELETE `/api/research/{id}`
Summarizer: POST `/api/summarize`
Notes: POST `/api/notes`, GET `/api/notes`, PUT `/api/notes/{id}`, DELETE `/api/notes/{id}`
Dashboard: GET `/api/dashboard/stats`

## Database collections
`users` stores name, email and password hash. `research` stores topic, type, generated content and owner ID. `notes` stores title, content and owner ID. All private queries filter by the authenticated user's ID.

## AI mode
Set `AI_API_KEY` in `.env` to enable live model responses. The key is read only by the backend. If no key is configured, the app uses clearly labelled demo responses. Demo responses are for demonstrating application flow, not factual research.

## Tests
From the backend folder:
```powershell
pip install -r requirements.txt
pytest
```
Basic tests cover API availability and protected endpoint access. Add database-backed integration tests before production use.

## Architecture
React UI → Axios → FastAPI routes → AI service / MongoDB → JSON response → React UI.
Docker Compose runs three services: frontend, backend and MongoDB.

## Security notes
Change `SECRET_KEY` before deployment, use HTTPS, do not commit `.env`, and verify AI-generated content before using it in academic work.
