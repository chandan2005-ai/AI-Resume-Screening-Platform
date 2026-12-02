# TalentMatch Frontend

React + TypeScript + Vite frontend. The application calls the Flask API and has no demo-account or mock-authentication fallback.

## Requirements

- Node.js 20.19+ or 22.12+
- npm 10+
- Flask backend running at `http://localhost:5000`

## Install and run (Windows PowerShell)

```powershell
cd frontend
npm install
npm run dev
```

Open `http://127.0.0.1:5173`. The included `.env` points the browser to the local API:

```env
VITE_API_BASE_URL=http://localhost:5000/api
```

If `.env` is missing, create it from the example:

```powershell
Copy-Item .env.example .env
```

After changing `.env`, restart the Vite development server.

Build and type-check:

```powershell
npm run build
```

## Authentication behavior

- Candidate registration creates an active account and signs the candidate in.
- Recruiter registration creates a pending account. An administrator must approve the account before recruiter sign-in is allowed.
- Admin accounts are created from the backend with `python create_admin.py`; public admin registration is disabled.

See the project-root `README.md` for the complete Windows + MySQL setup and troubleshooting guide.
