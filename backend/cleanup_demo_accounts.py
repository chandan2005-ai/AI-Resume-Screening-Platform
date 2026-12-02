"""Remove legacy seeded demo accounts and their related data from the configured database."""
import os

from app import create_app
from app.extensions import db
from app.models import Application, Job, Resume, User


def main():
    app = create_app()
    with app.app_context():
        demo_users = User.query.filter(User.email.ilike("%@demo.com")).all()
        if not demo_users:
            print("No legacy @demo.com accounts were found.")
            return

        user_ids = [user.id for user in demo_users]
        demo_jobs = Job.query.filter(Job.recruiter_id.in_(user_ids)).all()
        job_ids = [job.id for job in demo_jobs]
        if user_ids or job_ids:
            Application.query.filter(
                (Application.candidate_id.in_(user_ids)) | (Application.job_id.in_(job_ids or [-1]))
            ).delete(synchronize_session=False)
        resumes = Resume.query.filter(Resume.user_id.in_(user_ids)).all()
        for resume in resumes:
            stored_name = os.path.basename(resume.stored_name)
            file_path = os.path.join(app.config["UPLOAD_FOLDER"], stored_name)
            if os.path.isfile(file_path):
                os.remove(file_path)
        Resume.query.filter(Resume.user_id.in_(user_ids)).delete(synchronize_session=False)
        Job.query.filter(Job.recruiter_id.in_(user_ids)).delete(synchronize_session=False)
        User.query.filter(User.id.in_(user_ids)).delete(synchronize_session=False)
        db.session.commit()
        print(f"Removed {len(demo_users)} legacy demo account(s) and their related records.")


if __name__ == "__main__":
    main()
