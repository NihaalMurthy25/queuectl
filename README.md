QueueCTL is a lightweight command-line tool that lets you run and manage background jobs without needing heavy infrastructure.
It’s designed for developers who want a simple, file-based or SQLite-based job runner that supports retries, workers, and a Dead Letter Queue (DLQ).

Think of it as a tiny version of Celery or RQ, but built to run from your terminal.



Features

1.Run background jobs from the command line

2.Multiple workers for parallel execution

3.Automatic retries with exponential backoff

4.Dead Letter Queue (DLQ) for failed jobs

5.Persistent job storage using SQLite

6.Configuration managed through .env or CLI commands

7.Graceful shutdown and recovery of interrupted jobs




1. Clone the repository
git clone https://github.com/NihaalMurthy25/queuectl.git
cd queuectl

2. Create a virtual environment
python -m venv venv
venv\Scripts\activate  # On Windows
or
source venv/bin/activate  # On Linux / macOS

3. Install dependencies
pip install -r requirements.txt

4. Set up your .env
MAX_RETRIES=3
BACKOFF_BASE=2


COMMAND OVERVIEW
Enqueue a Job
python -m queuectl.cli enqueue --id job1 --command "echo Hello"

List Jobs
python -m queuectl.cli list
python -m queuectl.cli list --state pending

Start Worker(s)
python -m queuectl.cli worker start --count 2

View Dead Letter Queue
python -m queuectl.cli dlq list

Retry a Dead Job
python -m queuectl.cli dlq retry job_fail

Reset Stuck Jobs
python -m queuectl.cli reset

Show Queue Status
python -m queuectl.cli status

Manage Configuration
python -m queuectl.cli config show
python -m queuectl.cli config set MAX_RETRIES 5
python -m queuectl.cli config reset

To run Tests
python -m tests.test_basic_flow


DEMO LINK
https://drive.google.com/file/d/1HEr2FYjEvR4mbn1NSxQAvqnie_DNJhMA/view?usp=drive_link


