"""
dlq_manager.py
Handles Dead Letter Queue (DLQ) operations.
When a job fails too many times, it lands here.
We can view or retry those jobs later.
"""

from queuectl.database import Job, SessionLocal
from queuectl.utils import pretty_print_jobs, console

def list_dlq_jobs():
    """Show all jobs that ended up in the Dead Letter Queue."""
    session = SessionLocal()
    dead_jobs = session.query(Job).filter(Job.state == "dead").all()
    pretty_print_jobs(dead_jobs)
    session.close()


def retry_dlq_job(job_id: str):
    """Move a job from DLQ back to pending for reprocessing."""
    session = SessionLocal()
    job = session.query(Job).filter(Job.id == job_id, Job.state == "dead").first()

    if not job:
        console.print(f"[red] No dead job found with ID '{job_id}'.[/red]")
        session.close()
        return

    job.state = "pending"
    job.attempts = 0
    session.commit()
    session.close()
    console.print(f"[green] Job '{job_id}' moved back to pending successfully![/green]")
