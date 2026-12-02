# TalentMatch Flask Backend

## Configure MySQL

Edit `backend/.env` (copy `.env.example` if it is missing). The normal configuration uses separate, readable settings:

```env
DB_DRIVER=mysql+pymysql
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=talentmatch_app
DB_PASSWORD=your_mysql_password
DB_NAME=talentmatch
```

Create the `talentmatch` database in MySQL first and grant the configured user access to it. SQLAlchemy creates the application tables automatically on startup. Keep `DATABASE_URL` commented out unless you intentionally want to override the `DB_*` values with a complete SQLAlchemy connection URL.

Set different random values for `SECRET_KEY` and `JWT_SECRET_KEY` before use. The complete Windows setup and MySQL SQL commands are in the project-root `README.md`.

## Create an administrator

Fill in all three optional variables in `.env`:

```env
ADMIN_NAME=Your Full Name
ADMIN_EMAIL=admin@example.com
ADMIN_PASSWORD=your_password_at_least_12_characters
```

Then run `python create_admin.py`. Alternatively, leave the values blank and enter them interactively; the password is hidden. The script refuses to create a duplicate email address. Public registration cannot create admin accounts.

## Run the backend

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python create_admin.py
python run.py
```

Health check: `http://localhost:5000/api/health`.

## Tests

```powershell
python -m pytest -q
```

## API endpoints

- `POST /api/auth/register`, `POST /api/auth/login`, `GET /api/auth/me`
- `PATCH /api/auth/profile`, `PATCH /api/auth/password`
- `GET /api/jobs`, `GET /api/jobs/<id>`, `POST /api/jobs`
- `GET /api/recruiter/jobs`, `GET /api/recruiter/candidates`
- `POST /api/resumes/upload`, `GET /api/resumes/latest`
- `POST /api/applications`, `GET /api/applications/me`
- `PATCH /api/recruiter/applications/<id>/status`
- `GET /api/admin/users`, `GET /api/admin/stats`, `PATCH /api/admin/users/<id>/status`

All protected endpoints require `Authorization: Bearer <access_token>` and enforce account role/status checks on the server.
