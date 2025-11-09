"""
job_manager.py
Handles adding new jobs to the queue and listing existing ones.
"""

import json
from datetime import datetime
from queuectl.database import Job, SessionLocal, init_db

# Ensure database and tables exist
init_db()


def enqueue_job(job_json: str):
    """
    Adds a new job to the queue.
    Input example:
    {"id": "job1", "command": "echo Hello"}
    """
    session = SessionLocal()
    try:
        job_data = json.loads(job_json)

        # Check for duplicate job IDs
        existing_job = session.query(Job).filter(Job.id == job_data["id"]).first()
        if existing_job:
            print(f"Job with ID '{job_data['id']}' already exists.")
            return

        # Create a new Job entry
        new_job = Job(
            id=job_data["id"],
            command=job_data["command"],
            state="pending",
            attempts=0,
            max_retries=job_data.get("max_retries", 3),
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )

        # Add and commit to the database
        session.add(new_job)
        session.commit()
        print(f"Job '{new_job.id}' enqueued successfully.")

    except Exception as e:
        print(f"Error while adding job: {e}")
    finally:
        session.close()


def list_jobs(state: str = None):
    """
    Lists all jobs in the queue.
    Optionally filters by state (pending, processing, completed, failed, dead).
    """
    session = SessionLocal()
    try:
        query = session.query(Job)
        if state:
            query = query.filter(Job.state == state)
        jobs = query.all()

        if not jobs:
            print("No jobs found.")
            return

        print("\nJobs in Queue:")
        print("--------------")
        for job in jobs:
            print(
                f"ID: {job.id} | Command: {job.command} | "
                f"State: {job.state} | Attempts: {job.attempts}/{job.max_retries}"
            )
    except Exception as e:
        print(f"Error while listing jobs: {e}")
    finally:
        session.close()
def list_dlq_jobs():
    """List all jobs that are in the Dead Letter Queue (state = 'dead')."""
    session = SessionLocal()
    try:
        jobs = session.query(Job).filter(Job.state == "dead").all()
        if not jobs:
            print("No jobs found in the Dead Letter Queue.")
            return

        print("\nDead Letter Queue (DLQ):")
        print("------------------------")
        for job in jobs:
            print(
                f"ID: {job.id} | Command: {job.command} | Attempts: {job.attempts}/{job.max_retries}"
            )
    except Exception as e:
        print(f"Error listing DLQ jobs: {e}")
    finally:
        session.close()


def retry_dlq_job(job_id: str):
    """Move a job from DLQ (dead) back to pending for reprocessing."""
    session = SessionLocal()
    try:
        job = session.query(Job).filter(Job.id == job_id, Job.state == "dead").first()
        if not job:
            print(f"No dead job found with ID '{job_id}'.")
            return

        job.state = "pending"
        job.attempts = 0
        session.commit()
        print(f"Job '{job.id}' moved from DLQ back to pending successfully.")
    except Exception as e:
        print(f"Error retrying DLQ job '{job_id}': {e}")
    finally:
        session.close()
def reset_processing_jobs():
    """
    Resets all jobs stuck in 'processing' state back to 'pending'.
    Useful after a crash or forced worker stop.
    """
    session = SessionLocal()
    try:
        jobs = session.query(Job).filter(Job.state == "processing").all()
        if not jobs:
            print("No jobs to reset.")
            return
        for job in jobs:
            job.state = "pending"
            job.updated_at = datetime.utcnow()
        session.commit()
        print(f"Reset {len(jobs)} job(s) from 'processing' to 'pending'.")
    except Exception as e:
        print(f"Error resetting jobs: {e}")
    finally:
        session.close()
