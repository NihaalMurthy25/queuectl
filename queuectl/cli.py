"""
cli.py
Provides a complete command-line interface for interacting with the QueueCTL job queue.

Example usage:
    python -m queuectl.cli enqueue --id job1 --command "echo Hello"
    python -m queuectl.cli list
    python -m queuectl.cli worker start --count 1
    python -m queuectl.cli dlq list
    python -m queuectl.cli dlq retry job1
    python -m queuectl.cli status
    python -m queuectl.cli reset
    python -m queuectl.cli config show
    python -m queuectl.cli config set MAX_RETRIES 5
"""

import json
import os
import click
from dotenv import load_dotenv, set_key
from queuectl.job_manager import (
    enqueue_job,
    list_jobs,
    list_dlq_jobs,
    retry_dlq_job,
    reset_processing_jobs,
)
from queuectl.worker import start_worker
from queuectl.database import SessionLocal, Job

# Load environment variables
load_dotenv()


# -----------------------------------------------------
# Base CLI group
# -----------------------------------------------------
@click.group()
def cli():
    """QueueCTL — A simple background job queue system."""
    pass


# -----------------------------------------------------
# Enqueue command
# -----------------------------------------------------
@cli.command()
@click.option("--id", "job_id", required=True, help="Unique job ID")
@click.option("--command", required=True, help="Command to execute")
def enqueue(job_id, command):
    """Add a new job to the queue."""
    job_json = json.dumps({"id": job_id, "command": command})
    enqueue_job(job_json)


# -----------------------------------------------------
# List jobs command
# -----------------------------------------------------
@cli.command()
@click.option("--state", default=None, help="Filter jobs by state (pending, completed, failed, dead)")
def list(state):
    """List all jobs, optionally filtered by state."""
    list_jobs(state)


# -----------------------------------------------------
# Worker commands
# -----------------------------------------------------
@cli.group()
def worker():
    """Worker-related commands."""
    pass


@worker.command("start")
@click.option("--count", default=1, help="Number of workers to start")
def start(count):
    """Start one or more workers."""
    for _ in range(count):
        start_worker()


# -----------------------------------------------------
# DLQ (Dead Letter Queue) commands
# -----------------------------------------------------
@cli.group()
def dlq():
    """Dead Letter Queue management commands."""
    pass


@dlq.command("list")
def dlq_list():
    """List all jobs in the Dead Letter Queue."""
    list_dlq_jobs()


@dlq.command("retry")
@click.argument("job_id")
def dlq_retry(job_id):
    """Retry a job from the Dead Letter Queue."""
    retry_dlq_job(job_id)


# -----------------------------------------------------
# Status command
# -----------------------------------------------------
@cli.command()
def status():
    """Show job counts by state."""
    session = SessionLocal()
    try:
        total = session.query(Job).count()
        states = ["pending", "processing", "completed", "failed", "dead"]
        print("\nQueue Status Summary:")
        print("----------------------")
        print(f"Total Jobs: {total}")
        for state in states:
            count = session.query(Job).filter(Job.state == state).count()
            print(f"{state.capitalize():<12}: {count}")
        print("----------------------")
    finally:
        session.close()


# -----------------------------------------------------
# Reset command
# -----------------------------------------------------
@cli.command()
def reset():
    """Reset all jobs stuck in 'processing' state back to 'pending'."""
    reset_processing_jobs()


# -----------------------------------------------------
# Config management commands
# -----------------------------------------------------
@cli.group()
def config():
    pass


@config.command("show")
def config_show():
    """Show current configuration values."""
    print("Current Configuration:")
    print(f"MAX_RETRIES = {os.getenv('MAX_RETRIES', '3')}")
    print(f"BACKOFF_BASE = {os.getenv('BACKOFF_BASE', '2')}")


@config.command("set")
@click.argument("key")
@click.argument("value")
def config_set(key, value):
    """Update a configuration value in the .env file."""
    env_path = ".env"
    valid_keys = ["MAX_RETRIES", "BACKOFF_BASE"]
    key = key.upper()

    if key not in valid_keys:
        print(f"Invalid key '{key}'. Valid keys are: {', '.join(valid_keys)}")
        return

    set_key(env_path, key, value)
    print(f"Configuration updated: {key} = {value}")


@config.command("reset")
def config_reset():
    """Reset configuration values to default"""
    env_path = ".env"
    set_key(env_path, "MAX_RETRIES", "3")
    set_key(env_path, "BACKOFF_BASE", "2")
    print("Configuration reset to defaults.")


# main

if __name__ == "__main__":
    cli()
