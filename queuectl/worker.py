"""
worker.py
Handles job execution, retries, and exponential backoff.
Also includes graceful shutdown and recovery from stuck jobs.
"""

import subprocess
import time
import signal
from datetime import datetime
from queuectl.database import Job, SessionLocal
from queuectl.app_config import MAX_RETRIES, BACKOFF_BASE
from queuectl.job_manager import reset_processing_jobs


stop_signal = False


def handle_shutdown(signum, frame):
    """Handle Ctrl+C or termination signals."""
    global stop_signal
    print("\nReceived shutdown signal. Finishing current job...")
    stop_signal = True


# Graceful shutdown support
signal.signal(signal.SIGINT, handle_shutdown)
signal.signal(signal.SIGTERM, handle_shutdown)


def process_job(job_data):
    """Executes a job command and handles retry/backoff."""
    session = SessionLocal()
    try:
        print(f"Starting job '{job_data['id']}' ...")
        result = subprocess.run(job_data["command"], shell=True)

        # Fetch the same job again (fresh from DB)
        job = session.query(Job).filter(Job.id == job_data["id"]).first()

        if not job:
            print(f"Job '{job_data['id']}' not found in database.")
            return

        if result.returncode == 0:
            job.state = "completed"
            print(f"Job '{job.id}' completed successfully.")
        else:
            job.attempts += 1
            if job.attempts >= job.max_retries:
                job.state = "dead"
                print(f"Job '{job.id}' failed too many times. Moved to DLQ.")
            else:
                delay = BACKOFF_BASE ** job.attempts
                print(f"Job '{job.id}' failed. Retrying in {delay} seconds...")
                job.state = "failed"
                job.updated_at = datetime.utcnow()
                session.commit()
                time.sleep(delay)
                job.state = "pending"
                print(f"Job '{job.id}' is pending again for retry.")

        job.updated_at = datetime.utcnow()
        session.commit()

    except Exception as e:
        print(f"Error while executing job '{job_data['id']}': {e}")
    finally:
        session.close()


def start_worker():
    """Continuously fetch pending jobs and process them."""
    reset_processing_jobs()
    print("\nWorker started. Looking for pending jobs...\n")

    while not stop_signal:
        session = SessionLocal()
        try:
            job = session.query(Job).filter(Job.state == "pending").first()
            if job:
                # Convert SQLAlchemy object to plain dict
                job_data = {
                    "id": job.id,
                    "command": job.command,
                    "attempts": job.attempts,
                    "max_retries": job.max_retries,
                }

                print(f"Found job '{job.id}'. Marking as processing.")
                job.state = "processing"
                job.updated_at = datetime.utcnow()
                session.commit()
                session.close()

                # Process the job outside of the session safely
                process_job(job_data)
            else:
                session.close()
                print("No pending jobs. Checking again soon...")
                time.sleep(2)

        except Exception as e:
            print(f"Worker encountered an error: {e}")
            session.close()

    print("Worker stopped cleanly.")
