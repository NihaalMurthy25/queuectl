"""
utils.py
Small helper functions to keep the main code clean and readable.
"""

from datetime import datetime
from rich.console import Console
from rich.table import Table

console = Console()

def current_utc_time():
    """Returns the current UTC time."""
    return datetime.utcnow()


def pretty_print_jobs(jobs):
    """Display jobs nicely using Rich tables."""
    if not jobs:
        console.print("[yellow]No jobs found.[/yellow]")
        return

    table = Table(title="📋 Job List", show_lines=True)
    table.add_column("ID", style="cyan")
    table.add_column("Command", style="green")
    table.add_column("State", style="magenta")
    table.add_column("Attempts", style="yellow")
    table.add_column("Max Retries", style="yellow")
    table.add_column("Updated At", style="white")

    for job in jobs:
        table.add_row(
            job.id,
            job.command,
            job.state,
            str(job.attempts),
            str(job.max_retries),
            job.updated_at.strftime("%Y-%m-%d %H:%M:%S"),
        )

    console.print(table)
