import os
import re
import uuid
from datetime import datetime, timezone

from flask import current_app, jsonify, request
from flask_jwt_extended import create_access_token, verify_jwt_in_request
from sqlalchemy import String, cast, or_
from sqlalchemy.exc import IntegrityError
from werkzeug.utils import secure_filename

from .auth import current_user, login_required, roles_required
from .extensions import db
from .models import Application, Job, Resume, User
from .nlp import match_score
from .resume_parser import analyse_resume

APPLICATION_STATUSES = {"Applied", "Under Review", "Shortlisted", "Interview", "Rejected", "Hired"}
WORKPLACE_TYPES = {"Remote", "Hybrid", "On-site"}
EMPLOYMENT_TYPES = {"Full-time", "Part-time", "Internship", "Contract"}
ALLOWED_RESUME_EXTENSIONS = {".pdf", ".docx"}
EMAIL_PATTERN = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


def _json_body():
    body = request.get_json(silent=True)
    return body if isinstance(body, dict) else {}


def _non_empty(value):
    return isinstance(value, str) and bool(value.strip())


def register_routes(app):
    @app.get("/api/health")
    def health():
        return jsonify(status="ok", service="TalentMatch Flask API")

    @app.post("/api/auth/register")
    def register():
        data = _json_body()
        name = data.get("name", "")
        email = data.get("email", "")
        password = data.get("password", "")
        name = name.strip() if isinstance(name, str) else ""
        email = email.strip().lower() if isinstance(email, str) else ""
        password = password if isinstance(password, str) else ""
        role = data.get("role", "candidate")
        company_value = data.get("company", "")
        company = (company_value.strip() or None) if isinstance(company_value, str) else None

        if not name or len(name) > 120:
            return jsonify(message="Enter your name (120 characters or fewer)."), 400
        if not EMAIL_PATTERN.fullmatch(email) or len(email) > 255:
            return jsonify(message="Enter a valid email address."), 400
        if len(password) < 8:
            return jsonify(message="Password must contain at least 8 characters."), 400
        if not isinstance(role, str) or role not in {"candidate", "recruiter"}:
            return jsonify(message="Only candidate and recruiter registration is allowed."), 400
        if role == "recruiter" and (not company or len(company) > 180):
            return jsonify(message="A valid company name is required for recruiter accounts."), 400
        if User.query.filter_by(email=email).first():
            return jsonify(message="An account with this email already exists."), 409

        status = "pending" if role == "recruiter" else "active"
        user = User(name=name, email=email, role=role, company=company, status=status)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        if role == "recruiter":
            return jsonify(
                user=user.public(),
                approval_required=True,
                message="Your recruiter account has been submitted. You can sign in after an administrator approves it.",
            ), 201

        return jsonify(access_token=create_access_token(identity=str(user.id)), user=user.public()), 201

    @app.post("/api/auth/login")
    def login():
        data = _json_body()
        email = str(data.get("email", "")).strip().lower()
        password = str(data.get("password", ""))
        requested_role = data.get("role")

        user = User.query.filter_by(email=email).first()
        if not user or not user.check_password(password):
            return jsonify(message="Invalid email or password."), 401
        if requested_role and requested_role != user.role:
            return jsonify(message=f"This account is registered as {user.role}."), 403
        if user.status == "pending":
            return jsonify(message="Your recruiter account is awaiting administrator approval."), 403
        if user.status != "active":
            return jsonify(message="This account has been blocked. Contact an administrator."), 403
        return jsonify(access_token=create_access_token(identity=str(user.id)), user=user.public())

    @app.get("/api/auth/me")
    @login_required
    def me():
        return jsonify(current_user().public())

    @app.patch("/api/auth/profile")
    @login_required
    def update_profile():
        data = _json_body()
        name_value = data.get("name", "")
        email_value = data.get("email", "")
        name = name_value.strip() if isinstance(name_value, str) else ""
        email = email_value.strip().lower() if isinstance(email_value, str) else ""
        if not name or len(name) > 120:
            return jsonify(message="Enter your name (120 characters or fewer)."), 400
        if not EMAIL_PATTERN.fullmatch(email) or len(email) > 255:
            return jsonify(message="Enter a valid email address."), 400
        user = current_user()
        existing = User.query.filter(User.email == email, User.id != user.id).first()
        if existing:
            return jsonify(message="That email address is already in use."), 409
        user.name = name
        user.email = email
        db.session.commit()
        return jsonify(user=user.public())

    @app.patch("/api/auth/password")
    @login_required
    def update_password():
        data = _json_body()
        current_password = str(data.get("current_password", ""))
        new_password = str(data.get("new_password", ""))
        user = current_user()
        if not user.check_password(current_password):
            return jsonify(message="Your current password is incorrect."), 400
        if len(new_password) < 8:
            return jsonify(message="Your new password must contain at least 8 characters."), 400
        user.set_password(new_password)
        db.session.commit()
        return jsonify(message="Password updated successfully.")

    @app.get("/api/jobs")
    def jobs():
        query = Job.query.filter_by(status="Active")
        search = request.args.get("search", "").strip()
        workplace = request.args.get("workplace")
        employment_type = request.args.get("type")
        location = request.args.get("location", "").strip()

        if search:
            like = f"%{search}%"
            query = query.filter(or_(
                Job.title.ilike(like),
                Job.company.ilike(like),
                Job.description.ilike(like),
                cast(Job.skills_json, String).ilike(like),
            ))
        if workplace and workplace != "All":
            query = query.filter_by(workplace=workplace)
        if employment_type and employment_type != "All":
            query = query.filter_by(type=employment_type)
        if location and location != "All locations":
            query = query.filter(Job.location.ilike(f"%{location}%"))

        rows = query.order_by(Job.created_at.desc()).all()
        user = None
        try:
            verify_jwt_in_request(optional=True)
            user = current_user()
        except Exception:
            user = None
        latest = (
            Resume.query.filter_by(user_id=user.id).order_by(Resume.uploaded_at.desc()).first()
            if user and user.role == "candidate" and user.status == "active"
            else None
        )
        output = []
        for job in rows:
            score = match_score(latest.skills_json, job.skills_json, latest.extracted_text, job.description) if latest else None
            output.append(job.public(score))
        return jsonify(output)

    @app.get("/api/jobs/<int:job_id>")
    def get_job(job_id):
        job = db.session.get(Job, job_id)
        if not job or job.status != "Active":
            return jsonify(message="Job not found."), 404
        return jsonify(job.public())

    @app.post("/api/jobs")
    @roles_required("recruiter")
    def create_job():
        data = _json_body()
        required = ["title", "location", "workplace", "type", "salary", "experience", "description"]
        if any(not _non_empty(data.get(field)) for field in required):
            return jsonify(message="Complete all required job fields."), 400
        if not isinstance(data.get("workplace"), str) or data["workplace"] not in WORKPLACE_TYPES:
            return jsonify(message="Choose a valid work arrangement."), 400
        if not isinstance(data.get("type"), str) or data["type"] not in EMPLOYMENT_TYPES:
            return jsonify(message="Choose a valid employment type."), 400
        skills = data.get("skills")
        if not isinstance(skills, list):
            return jsonify(message="Provide job skills as a list."), 400
        clean_skills = list(dict.fromkeys(skill.strip() for skill in skills if isinstance(skill, str) and skill.strip()))
        if not clean_skills:
            return jsonify(message="Provide at least one required skill."), 400

        user = current_user()
        job = Job(
            recruiter_id=user.id,
            title=data["title"].strip(),
            company=user.company or str(data.get("company", "")).strip(),
            location=data["location"].strip(),
            workplace=data["workplace"],
            type=data["type"],
            salary=data["salary"].strip(),
            experience=data["experience"].strip(),
            description=data["description"].strip(),
            skills_json=clean_skills,
            status="Active",
        )
        if not job.company:
            return jsonify(message="Company name is required."), 400
        db.session.add(job)
        db.session.commit()
        return jsonify(job.public()), 201

    @app.get("/api/recruiter/jobs")
    @roles_required("recruiter")
    def recruiter_jobs():
        rows = Job.query.filter_by(recruiter_id=current_user().id).order_by(Job.created_at.desc()).all()
        return jsonify([job.public() for job in rows])

    @app.post("/api/resumes/upload")
    @roles_required("candidate")
    def upload_resume():
        if "resume" not in request.files:
            return jsonify(message="Choose a resume file to upload."), 400
        file = request.files["resume"]
        if not file.filename:
            return jsonify(message="Choose a resume file to upload."), 400

        filename = secure_filename(file.filename)
        extension = os.path.splitext(filename.lower())[1]
        if extension not in ALLOWED_RESUME_EXTENSIONS:
            return jsonify(message="Only PDF and DOCX resumes are supported. Convert legacy DOC files before uploading."), 400

        stored_name = f"{current_user().id}_{uuid.uuid4().hex}{extension}"
        path = os.path.join(current_app.config["UPLOAD_FOLDER"], stored_name)
        file.save(path)
        if os.path.getsize(path) > current_app.config["MAX_RESUME_BYTES"]:
            os.remove(path)
            return jsonify(message="Resume exceeds the 5 MB file limit."), 413
        try:
            result = analyse_resume(path, filename)
        except ValueError as error:
            if os.path.exists(path):
                os.remove(path)
            return jsonify(message=str(error)), 400
        except Exception:
            if os.path.exists(path):
                os.remove(path)
            current_app.logger.exception("Resume analysis failed")
            return jsonify(message="The resume could not be processed. Please try another PDF or DOCX file."), 400

        resume = Resume(
            user_id=current_user().id,
            file_name=filename,
            stored_name=stored_name,
            skills_json=result["skills"],
            experience=result["experience"],
            summary=result["summary"],
            extracted_text=result["extracted_text"],
        )
        db.session.add(resume)
        db.session.commit()
        return jsonify(resume.public()), 201

    @app.get("/api/resumes/latest")
    @roles_required("candidate")
    def latest_resume():
        resume = Resume.query.filter_by(user_id=current_user().id).order_by(Resume.uploaded_at.desc()).first()
        return jsonify(resume.public() if resume else None)

    @app.get("/api/applications/me")
    @roles_required("candidate")
    def my_applications():
        rows = Application.query.filter_by(candidate_id=current_user().id).order_by(Application.applied_at.desc()).all()
        output = []
        for application in rows:
            job = db.session.get(Job, application.job_id)
            if job:
                output.append({
                    "id": application.id,
                    "jobId": application.job_id,
                    "jobTitle": job.title,
                    "company": job.company,
                    "appliedAt": application.applied_at.strftime("%d %b %Y"),
                    "status": application.status,
                    "matchScore": round(application.match_score),
                })
        return jsonify(output)

    @app.post("/api/applications")
    @roles_required("candidate")
    def apply():
        data = _json_body()
        try:
            job_id = int(data.get("job_id"))
        except (TypeError, ValueError):
            return jsonify(message="A valid job_id is required."), 400
        job = db.session.get(Job, job_id)
        if not job or job.status != "Active":
            return jsonify(message="This job is not available."), 404

        user = current_user()
        if Application.query.filter_by(candidate_id=user.id, job_id=job.id).first():
            return jsonify(message="You have already applied for this role."), 409
        resume = Resume.query.filter_by(user_id=user.id).order_by(Resume.uploaded_at.desc()).first()
        score = match_score(resume.skills_json, job.skills_json, resume.extracted_text, job.description) if resume else 0
        application = Application(candidate_id=user.id, job_id=job.id, match_score=score)
        db.session.add(application)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return jsonify(message="You have already applied for this role."), 409
        return jsonify({
            "id": application.id,
            "jobId": job.id,
            "jobTitle": job.title,
            "company": job.company,
            "appliedAt": application.applied_at.strftime("%d %b %Y"),
            "status": application.status,
            "matchScore": round(score),
        }), 201

    @app.get("/api/recruiter/candidates")
    @roles_required("recruiter")
    def candidates():
        recruiter_job_ids = [job.id for job in Job.query.filter_by(recruiter_id=current_user().id).all()]
        if not recruiter_job_ids:
            return jsonify([])
        rows = Application.query.filter(Application.job_id.in_(recruiter_job_ids)).all()
        output = []
        for application in rows:
            user = db.session.get(User, application.candidate_id)
            job = db.session.get(Job, application.job_id)
            if not user or not job:
                continue
            resume = Resume.query.filter_by(user_id=user.id).order_by(Resume.uploaded_at.desc()).first()
            output.append({
                "id": user.id,
                "applicationId": application.id,
                "name": user.name,
                "email": user.email,
                "jobTitle": job.title,
                "matchScore": round(application.match_score),
                "skills": resume.skills_json if resume else [],
                "appliedAt": application.applied_at.strftime("%d %b %Y"),
                "status": application.status,
            })
        output.sort(key=lambda item: item["matchScore"], reverse=True)
        return jsonify(output)

    @app.patch("/api/recruiter/applications/<int:application_id>/status")
    @roles_required("recruiter")
    def update_application_status(application_id):
        application = db.session.get(Application, application_id)
        if not application:
            return jsonify(message="Application not found."), 404
        job = db.session.get(Job, application.job_id)
        if not job or job.recruiter_id != current_user().id:
            return jsonify(message="You cannot update this application."), 403
        status = _json_body().get("status")
        if not isinstance(status, str) or status not in APPLICATION_STATUSES:
            return jsonify(message="Invalid application status."), 400
        application.status = status
        db.session.commit()
        return jsonify(message="Application status updated.", status=application.status)

    @app.get("/api/admin/users")
    @roles_required("admin")
    def admin_users():
        users = User.query.order_by(User.created_at.desc()).all()
        return jsonify([user.public() for user in users])

    @app.get("/api/admin/stats")
    @roles_required("admin")
    def admin_stats():
        total_users = User.query.count()
        candidates_count = User.query.filter_by(role="candidate").count()
        recruiters_count = User.query.filter_by(role="recruiter").count()
        pending_recruiters = User.query.filter_by(role="recruiter", status="pending").count()
        active_jobs = Job.query.filter_by(status="Active").count()
        applications_count = Application.query.count()

        now = datetime.now(timezone.utc)
        month_labels = []
        registrations = []
        for offset in range(5, -1, -1):
            month_index = now.month - offset
            year = now.year
            while month_index <= 0:
                month_index += 12
                year -= 1
            month_labels.append((year, month_index))
        all_users = User.query.with_entities(User.role, User.created_at).all()
        for year, month in month_labels:
            candidate_total = sum(1 for role, created in all_users if role == "candidate" and created and created.year == year and created.month == month)
            recruiter_total = sum(1 for role, created in all_users if role == "recruiter" and created and created.year == year and created.month == month)
            registrations.append({"month": datetime(year, month, 1).strftime("%b %Y"), "candidates": candidate_total, "recruiters": recruiter_total})

        return jsonify({
            "totalUsers": total_users,
            "candidates": candidates_count,
            "recruiters": recruiters_count,
            "pendingRecruiters": pending_recruiters,
            "activeJobs": active_jobs,
            "applications": applications_count,
            "registrations": registrations,
        })

    @app.patch("/api/admin/users/<int:user_id>/status")
    @roles_required("admin")
    def admin_user_status(user_id):
        user = db.session.get(User, user_id)
        if not user:
            return jsonify(message="User not found."), 404
        status = _json_body().get("status")
        if not isinstance(status, str) or status not in {"active", "blocked"}:
            return jsonify(message="Status must be active or blocked."), 400
        if user.id == current_user().id and status == "blocked":
            return jsonify(message="You cannot block your own administrator account."), 400
        if user.role == "admin" and status == "blocked":
            return jsonify(message="Administrator accounts cannot be blocked from this screen."), 400
        user.status = status
        db.session.commit()
        return jsonify(user=user.public())
