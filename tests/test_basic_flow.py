"""
test_basic_flow.py
Basic integration tests for QueueCTL.
This verifies enqueueing, worker execution, retries, and DLQ behavior.
"""

import time
from queuectl.database import SessionLocal, Job, init_db
from queuectl.job_manager import enqueue_job, list_jobs
from queuectl.worker import start_worker

# Initialize DB before tests
init_db()


def test_successful_job():
    """Verify that a successful job completes correctly."""
    session = SessionLocal()

    # Clean old data
    session.query(Job).delete()
    session.commit()

    # Enqueue a simple job
    enqueue_job('{"id": "test_success", "command": "echo Hello"}')

    # Run worker for a short time
    import threading
    worker_thread = threading.Thread(target=start_worker, daemon=True)
    worker_thread.start()

    # Wait for the job to complete
    time.sleep(5)

    job = session.query(Job).filter_by(id="test_success").first()
    assert job.state == "completed", f"Expected 'completed', got '{job.state}'"

    session.close()
    print("✓ Successful job test passed.")


def test_failed_job_goes_to_dlq():
    """Verify that a failing job eventually moves to the DLQ after retries."""
    session = SessionLocal()

    # Clean old data
    session.query(Job).delete()
    session.commit()

    # Enqueue a job that fails
    enqueue_job('{"id": "test_fail", "command": "exit 1"}')

    # Run worker
    import threading
    worker_thread = threading.Thread(target=start_worker, daemon=True)
    worker_thread.start()

    # Wait for retries to complete
    time.sleep(20)

    job = session.query(Job).filter_by(id="test_fail").first()
    assert job.state == "dead", f"Expected 'dead', got '{job.state}'"

    session.close()
    print("Failed job DLQ test passed.")


if __name__ == "__main__":
    print("Running basic QueueCTL integration tests...")
    test_successful_job()
    test_failed_job_goes_to_dlq()
    print("All tests passed successfully.")
