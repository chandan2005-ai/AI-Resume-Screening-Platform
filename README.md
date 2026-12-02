# TalentMatch — AI Resume Screening and Job Matching Platform

TalentMatch is a full-stack application with a React + TypeScript frontend and a Flask REST API. It supports candidate registration, recruiter approval, administrator user management, job posting, resume analysis, skill matching and application tracking.

This package has been cleaned for a fresh setup. It does **not** include a Python virtual environment, `node_modules`, an old local database, uploaded resumes or working database credentials.

## 1. What you need

Install these before starting:

- **Windows 10/11** with PowerShell.
- **Python 3.11 or newer** (`py --version`). Python 3.11/3.12 is a good choice if you have several Python versions installed.
- **Node.js 20.19+ or 22.12+** and npm (`node --version`, `npm --version`).
- **MySQL Server 8.x** running locally. MySQL Workbench is optional.

## 2. Create the MySQL database and application user

Open MySQL Workbench or the MySQL command-line client and sign in as a MySQL administrator (often `root`). Run this SQL, replacing the sample password with your own strong password:

```sql
CREATE DATABASE IF NOT EXISTS talentmatch
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

CREATE USER IF NOT EXISTS 'talentmatch_app'@'127.0.0.1'
  IDENTIFIED BY 'Choose_A_Strong_MySQL_Password';

ALTER USER 'talentmatch_app'@'127.0.0.1'
  IDENTIFIED BY 'Choose_A_Strong_MySQL_Password';

GRANT ALL PRIVILEGES ON talentmatch.*
  TO 'talentmatch_app'@'127.0.0.1';

FLUSH PRIVILEGES;
```

The application connects to `127.0.0.1:3306` by default. The database itself must exist before the first backend start. TalentMatch creates its application tables automatically after it connects.

## 3. Configure the backend `.env`

Open `backend/.env` in Notepad or VS Code. The important fields are grouped and named directly:

```env
DB_DRIVER=mysql+pymysql
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=talentmatch_app
DB_PASSWORD=your_mysql_password_here
DB_NAME=talentmatch

ADMIN_NAME=Your Full Name
ADMIN_EMAIL=admin@example.com
ADMIN_PASSWORD=your_admin_password_at_least_12_characters
```

Use the **same MySQL password** in `DB_PASSWORD` that you used in the SQL above. `DB_USER` and `DB_NAME` must also match the user and database created above. Variable names are case-sensitive.

Also replace `SECRET_KEY` and `JWT_SECRET_KEY` near the top of the file with two different random values. Generate a value in PowerShell with:

```powershell
py -c "import secrets; print(secrets.token_urlsafe(48))"
```

Run the command twice and paste one value into each key. Never share the `.env` file or commit it to Git. If an environment password contains `#`, wrap the value in double quotes, for example `DB_PASSWORD="my#password"`.

**Administrator credentials:** Fill in `ADMIN_NAME`, `ADMIN_EMAIL` and `ADMIN_PASSWORD` if you want `create_admin.py` to read them from `.env`. The admin password must be at least 12 characters. Alternatively, leave these three fields blank; the script will ask for the name/email in the terminal and hide the password while you type it.

`DATABASE_URL` is an optional advanced override. Leave its line commented out when you use the separate `DB_*` fields above. The application safely URL-encodes special characters in `DB_USER` and `DB_PASSWORD` for you.

## 4. Install and start the backend

Open **PowerShell terminal 1** and move into the project folder, then run:

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks virtual-environment activation, run this once for your Windows user, close and reopen PowerShell, and activate again:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

Create the first administrator account:

```powershell
python create_admin.py
```

When the script finishes successfully, start the backend:

```powershell
python run.py
```

Keep this terminal open. The API should be available at `http://localhost:5000`. Check it in your browser at `http://localhost:5000/api/health`; the response should contain `"status": "ok"`.

## 5. Install and start the frontend

Open **PowerShell terminal 2**. From the project root, run:

```powershell
cd frontend
npm install
npm run dev
```

Open the Vite address shown in the terminal, normally `http://localhost:5173`.

The frontend environment file is `frontend/.env`. Its default setting is:

```env
VITE_API_BASE_URL=http://localhost:5000/api
```

Keep the backend and frontend terminals running while using the website.

## 6. Sign in and use the website

- **Administrator:** Sign in using the `ADMIN_EMAIL` and `ADMIN_PASSWORD` values used when running `python create_admin.py`.
- **Candidate:** Use Register to create a candidate account. Candidate accounts are active immediately.
- **Recruiter:** Register with a company name. The account starts as `pending`; an administrator must approve it under **Admin → User management** before it can sign in.
- **Resume upload:** Sign in as a candidate and upload a PDF or DOCX resume (maximum 5 MB).
- **Jobs and applications:** Recruiters create jobs. Candidates browse jobs and apply. Recruiters review applications from their own job posts.

There are no built-in demo accounts and no public administrator registration endpoint.

## 7. Run the verification checks

Backend tests (run from `backend` with `.venv` activated):

```powershell
python -m pytest -q
```

Frontend type-check and production build (run from `frontend`):

```powershell
npm run build
```

Both commands should finish without errors. Run them again after changing code or dependencies.

## 8. Troubleshooting

**`Access denied for user`** — Confirm MySQL Server is running. Make sure `DB_USER`, `DB_PASSWORD`, `DB_HOST` and the host part of the MySQL user (`'talentmatch_app'@'127.0.0.1'`) match. Update the account password/grants in MySQL and then update `backend/.env`.

**`Unknown database 'talentmatch'`** — Run the `CREATE DATABASE` SQL from step 2 and confirm `DB_NAME=talentmatch`.

**`Can't connect to MySQL server` / connection refused** — Start the MySQL Windows service and verify `DB_HOST=127.0.0.1` and `DB_PORT=3306` (or change them to your actual MySQL host/port).

**`Address already in use`** — Another program is using port 5000 (backend) or 5173 (frontend). Stop that process or change the corresponding port and update the frontend API URL/CORS setting to match.

**Frontend cannot reach the API** — Confirm the backend health URL works, and check that `frontend/.env` points to `http://localhost:5000/api`. Restart the Vite server after changing `.env` files.

**Recruiter cannot sign in** — This is expected until an administrator approves the pending recruiter account.

## 9. Important security note

The uploaded archive contained an old MySQL credential in its backend `.env`. That value has been removed from this rebuilt package. **Change/rotate that MySQL account password in MySQL before continuing**, then put the new password only in your local `backend/.env`. Do not deploy this development server directly to the public internet; use HTTPS, a production WSGI server, strong secrets, backups, malware scanning, rate limiting, audit logging and data-retention controls before production use.

## Technical notes

- Backend: Flask, Flask-SQLAlchemy, Flask-JWT-Extended, PyMySQL and scikit-learn.
- Frontend: React, TypeScript, Vite and React Router.
- PDF and DOCX are supported. Legacy `.doc` files must be converted first.
- Resume uploads are stored under `backend/uploads` and are not exposed as public static files.
- Resume matching is a baseline skill/text similarity score, not a validated hiring decision model.
- Tables are created automatically with SQLAlchemy. Back up existing databases before upgrading; use migrations for production schema changes.
