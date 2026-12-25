# FILEQORA

**Every File. One Smart Solution.**

An online file conversion and PDF tools web app, built with free and open-source libraries and no paid APIs. This is an early-stage project.

The list of tools is in [`frontend/src/lib/tools.ts`](frontend/src/lib/tools.ts).

## Tech stack
- Frontend: Next.js, TypeScript, Tailwind CSS
- Backend: Python, FastAPI
- Docker Compose

## Run with Docker
```bash
docker compose up --build
```
Frontend: http://localhost:3000
Backend: http://localhost:8000

## Run without Docker
Backend:
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
Frontend (in a second terminal):
```bash
cd frontend
npm install
npm run dev
```

## Docs
- [Architecture](docs/ARCHITECTURE.md)
- [Deployment](docs/DEPLOYMENT.md)
- [Third-party licenses](docs/LICENSES.md)

## License
AGPL-3.0. See [LICENSE](LICENSE).

## Live demo
https://fileqora.vercel.app
