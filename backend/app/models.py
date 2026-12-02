from datetime import datetime, timezone
from werkzeug.security import generate_password_hash, check_password_hash
from .extensions import db

def now_utc():
    return datetime.now(timezone.utc)

class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="candidate")
    company = db.Column(db.String(180))
    status = db.Column(db.String(20), nullable=False, default="active")
    created_at = db.Column(db.DateTime(timezone=True), default=now_utc, nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    def public(self):
        return {"id": self.id, "name": self.name, "email": self.email,
                "role": self.role, "company": self.company, "status": self.status}

class Job(db.Model):
    __tablename__ = "jobs"
    id = db.Column(db.Integer, primary_key=True)
    recruiter_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    title = db.Column(db.String(180), nullable=False)
    company = db.Column(db.String(180), nullable=False)
    location = db.Column(db.String(180), nullable=False)
    workplace = db.Column(db.String(30), nullable=False)
    type = db.Column(db.String(30), nullable=False)
    salary = db.Column(db.String(100), nullable=False)
    experience = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    skills_json = db.Column(db.JSON, nullable=False, default=list)
    status = db.Column(db.String(20), nullable=False, default="Active")
    created_at = db.Column(db.DateTime(timezone=True), default=now_utc, nullable=False)
    def public(self, match_score=None):
        return {"id": self.id, "title": self.title, "company": self.company,
                "location": self.location, "workplace": self.workplace, "type": self.type,
                "salary": self.salary, "experience": self.experience, "description": self.description,
                "skills": self.skills_json or [], "postedAt": self.created_at.strftime("%d %b %Y"),
                "applicants": Application.query.filter_by(job_id=self.id).count(),
                "status": self.status, **({"matchScore": match_score} if match_score is not None else {})}

class Resume(db.Model):
    __tablename__ = "resumes"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    file_name = db.Column(db.String(255), nullable=False)
    stored_name = db.Column(db.String(255), nullable=False)
    skills_json = db.Column(db.JSON, nullable=False, default=list)
    experience = db.Column(db.String(120), nullable=False)
    summary = db.Column(db.Text, nullable=False)
    extracted_text = db.Column(db.Text, nullable=False, default="")
    uploaded_at = db.Column(db.DateTime(timezone=True), default=now_utc, nullable=False)
    def public(self):
        return {"fileName": self.file_name, "uploadedAt": self.uploaded_at.strftime("%d %b %Y"),
                "skills": self.skills_json or [], "experience": self.experience, "summary": self.summary}

class Application(db.Model):
    __tablename__ = "applications"
    id = db.Column(db.Integer, primary_key=True)
    candidate_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    job_id = db.Column(db.Integer, db.ForeignKey("jobs.id"), nullable=False, index=True)
    status = db.Column(db.String(30), nullable=False, default="Applied")
    match_score = db.Column(db.Float, nullable=False, default=0)
    applied_at = db.Column(db.DateTime(timezone=True), default=now_utc, nullable=False)
    __table_args__ = (db.UniqueConstraint("candidate_id", "job_id", name="uq_candidate_job"),)
