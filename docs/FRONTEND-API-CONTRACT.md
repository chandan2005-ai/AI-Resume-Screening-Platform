# Frontend–Flask API Contract

The React frontend calls a JSON REST API rooted at `VITE_API_BASE_URL` (default: `http://localhost:5000/api`). Authenticated requests include `Authorization: Bearer <access_token>`.

## Authentication and account lifecycle

- `POST /auth/register` accepts `{ name, email, password, role, company? }`. Public roles are only `candidate` and `recruiter`.
- Candidate registration returns `{ access_token, user }` with `user.status = "active"`.
- Recruiter registration returns `{ user, approval_required: true, message }` with `user.status = "pending"` and **does not return an access token**. The recruiter cannot sign in until an administrator approves the account.
- `POST /auth/login` accepts `{ email, password, role? }` and returns `{ access_token, user }` only for active accounts. Pending and blocked accounts are rejected.
- `GET /auth/me` returns the authenticated user and is used by the frontend to validate persisted sessions.
- `PATCH /auth/profile` accepts `{ name, email }` and returns `{ user }`.
- `PATCH /auth/password` accepts `{ current_password, new_password }`.
- Admin accounts are created from `backend/create_admin.py`, not through public registration.

## Jobs and applications

- `GET /jobs?search=&workplace=&type=&location=` returns active `Job[]`.
- `GET /jobs/:id` returns an active job.
- `POST /jobs` accepts job title, location, workplace, type, salary, experience, description and skills. The backend uses the signed-in recruiter's company and calculates applicants itself.
- `GET /recruiter/jobs` returns only the signed-in recruiter's posts.
- `POST /applications` accepts `{ job_id }` and computes the match score on the backend.
- `GET /applications/me` returns the candidate's applications.

## Resume and NLP

- `POST /resumes/upload` accepts `multipart/form-data` with field name `resume`. Supported formats are PDF and DOCX, up to 5 MB.
- `GET /resumes/latest` returns the latest analysis or `null`.
- Resume parsing, skill extraction, vectorization and matching score generation happen in the Python backend. Never trust a score submitted by the browser.

## Recruiter and admin

- `GET /recruiter/candidates` returns candidate applications ranked by backend match score. Include `id` (candidate ID) and `applicationId` (application record ID); status updates must use `applicationId`.
- `PATCH /recruiter/applications/:id/status` accepts `{ status: "Applied|Under Review|Shortlisted|Interview|Rejected|Hired" }` and is restricted to applications for the recruiter's own jobs.
- `GET /admin/users` returns users, including recruiters with `pending` status.
- `GET /admin/stats` returns live totals and six months of real registration counts.
- `PATCH /admin/users/:id/status` accepts `{ status: "active|blocked" }`. Setting a pending recruiter to `active` is the approval action.

## Type conventions

API response properties use camelCase to match the frontend TypeScript interfaces, except request fields explicitly documented in snake_case (such as `job_id` and `current_password`). The frontend services own the API calls and the pages consume typed application models.
