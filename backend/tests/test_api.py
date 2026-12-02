from io import BytesIO

import pytest
from docx import Document
from flask_jwt_extended import create_access_token

from app import create_app
from app.extensions import db
from app.models import User


@pytest.fixture()
def client(tmp_path):
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": f"sqlite:///{tmp_path / 'test.db'}",
        "JWT_SECRET_KEY": "test-secret-for-talentmatch-api-tests-minimum-32-bytes",
        "SECRET_KEY": "test-secret-for-talentmatch-api-tests-minimum-32-bytes",
        "UPLOAD_FOLDER": str(tmp_path / "uploads"),
        "CORS_ORIGINS": ["http://localhost:5173"],
    })
    with app.app_context():
        db.create_all()
        candidate = User(name="Candidate", email="c@example.com", role="candidate", status="active")
        candidate.set_password("Password123")
        recruiter = User(name="Recruiter", email="r@example.com", role="recruiter", company="Example Co", status="pending")
        recruiter.set_password("Password123")
        admin = User(name="Admin", email="a@example.com", role="admin", status="active")
        admin.set_password("AdminPassword123")
        db.session.add_all([candidate, recruiter, admin])
        db.session.commit()
    yield app.test_client()
    with app.app_context():
        db.session.remove()
        db.drop_all()


def test_login_and_me(client):
    response = client.post("/api/auth/login", json={"email": "c@example.com", "password": "Password123", "role": "candidate"})
    assert response.status_code == 200
    token = response.json["access_token"]
    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json["email"] == "c@example.com"


def test_candidates_can_register_and_are_active(client):
    response = client.post("/api/auth/register", json={
        "name": "New Candidate", "email": "new@example.com", "password": "Password123", "role": "candidate",
    })
    assert response.status_code == 201
    assert response.json["user"]["status"] == "active"
    assert response.json["access_token"]
    login = client.post("/api/auth/login", json={"email": "new@example.com", "password": "Password123", "role": "candidate"})
    assert login.status_code == 200


def test_recruiter_must_be_approved_before_login(client):
    response = client.post("/api/auth/register", json={
        "name": "New Recruiter", "email": "new-recruiter@example.com", "password": "Password123",
        "role": "recruiter", "company": "Northstar Labs",
    })
    assert response.status_code == 201
    assert response.json["user"]["status"] == "pending"
    assert response.json["approval_required"] is True
    assert "access_token" not in response.json

    blocked_login = client.post("/api/auth/login", json={"email": "new-recruiter@example.com", "password": "Password123", "role": "recruiter"})
    assert blocked_login.status_code == 403
    assert "approval" in blocked_login.json["message"].lower()

    with client.application.app_context():
        admin = User.query.filter_by(email="a@example.com").first()
        token = create_access_token(identity=str(admin.id))
        recruiter = User.query.filter_by(email="new-recruiter@example.com").first()
        recruiter_id = recruiter.id
    approval = client.patch(
        f"/api/admin/users/{recruiter_id}/status",
        json={"status": "active"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert approval.status_code == 200
    assert approval.json["user"]["status"] == "active"

    accepted_login = client.post("/api/auth/login", json={"email": "new-recruiter@example.com", "password": "Password123", "role": "recruiter"})
    assert accepted_login.status_code == 200
    assert accepted_login.json["user"]["role"] == "recruiter"


def test_public_registration_cannot_create_admin(client):
    response = client.post("/api/auth/register", json={
        "name": "Intruder", "email": "intruder@example.com", "password": "Password123", "role": "admin",
    })
    assert response.status_code == 400


def test_duplicate_registration_and_validation(client):
    duplicate = client.post("/api/auth/register", json={
        "name": "Candidate", "email": "c@example.com", "password": "Password123", "role": "candidate",
    })
    assert duplicate.status_code == 409
    invalid = client.post("/api/auth/register", json={
        "name": "No Password", "email": "bad-email", "password": "short", "role": "candidate",
    })
    assert invalid.status_code == 400


def test_jobs_public(client):
    assert client.get("/api/jobs").status_code == 200


def test_resume_upload_job_application_and_recruiter_status_flow(client):
    # Create an active recruiter; public recruiter registration intentionally starts pending.
    with client.application.app_context():
        recruiter = User(
            name="Active Recruiter", email="active-r@example.com",
            role="recruiter", company="Northstar Labs", status="active",
        )
        recruiter.set_password("RecruiterPassword123")
        db.session.add(recruiter)
        db.session.commit()

    recruiter_login = client.post("/api/auth/login", json={
        "email": "active-r@example.com", "password": "RecruiterPassword123", "role": "recruiter",
    })
    recruiter_token = recruiter_login.json["access_token"]
    recruiter_headers = {"Authorization": f"Bearer {recruiter_token}"}

    job_response = client.post("/api/jobs", json={
        "title": "Python Developer", "location": "Bengaluru",
        "workplace": "Hybrid", "type": "Full-time", "salary": "₹6 LPA",
        "experience": "0-2 years", "description": "Build Python and SQL services.",
        "skills": ["Python", "SQL", "React"],
    }, headers=recruiter_headers)
    assert job_response.status_code == 201
    job_id = job_response.json["id"]
    assert job_response.json["company"] == "Northstar Labs"

    candidate_login = client.post("/api/auth/login", json={
        "email": "c@example.com", "password": "Password123", "role": "candidate",
    })
    candidate_headers = {"Authorization": f"Bearer {candidate_login.json['access_token']}"}

    document = Document()
    document.add_paragraph("Python SQL React developer with 2 years experience.")
    resume_buffer = BytesIO()
    document.save(resume_buffer)
    resume_buffer.seek(0)
    upload = client.post(
        "/api/resumes/upload",
        data={"resume": (resume_buffer, "candidate-resume.docx")},
        content_type="multipart/form-data",
        headers=candidate_headers,
    )
    assert upload.status_code == 201
    assert {"Python", "SQL", "React"}.issubset(set(upload.json["skills"]))
    assert client.get("/api/resumes/latest", headers=candidate_headers).json["fileName"] == "candidate-resume.docx"

    listed_jobs = client.get("/api/jobs").json
    assert any(job["id"] == job_id for job in listed_jobs)
    candidate_jobs = client.get("/api/jobs", headers=candidate_headers).json
    matched_job = next(job for job in candidate_jobs if job["id"] == job_id)
    assert matched_job["matchScore"] > 0

    application_response = client.post(
        "/api/applications", json={"job_id": job_id}, headers=candidate_headers,
    )
    assert application_response.status_code == 201
    assert application_response.json["jobId"] == job_id
    duplicate = client.post(
        "/api/applications", json={"job_id": job_id}, headers=candidate_headers,
    )
    assert duplicate.status_code == 409

    recruiter_candidates = client.get("/api/recruiter/candidates", headers=recruiter_headers)
    assert recruiter_candidates.status_code == 200
    candidate_row = recruiter_candidates.json[0]
    assert candidate_row["name"] == "Candidate"
    updated = client.patch(
        f"/api/recruiter/applications/{candidate_row['applicationId']}/status",
        json={"status": "Shortlisted"}, headers=recruiter_headers,
    )
    assert updated.status_code == 200
    my_applications = client.get("/api/applications/me", headers=candidate_headers)
    assert my_applications.json[0]["status"] == "Shortlisted"


def test_resume_upload_enforces_file_size_limit(client):
    with client.application.app_context():
        candidate = User.query.filter_by(email="c@example.com").first()
        token = create_access_token(identity=str(candidate.id))
    response = client.post(
        "/api/resumes/upload",
        data={"resume": (BytesIO(b"x" * (5 * 1024 * 1024 + 1)), "large-resume.pdf")},
        content_type="multipart/form-data",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 413
    assert "5 MB" in response.json["message"]
