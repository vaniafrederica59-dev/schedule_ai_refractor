# Daily Task Execution & Quota Control Service

A modular, asynchronous Python service for executing scheduled daily tasks while
enforcing per-user daily quotas.

## Architecture

- `config.py` loads environment-backed settings and configures logging.
- `models.py` defines users, tasks, and execution statuses.
- `quota.py` manages user quotas and daily resets.
- `actions.py` implements sync, backup, and delete action strategies.
- `executor.py` validates, charges, executes, and refunds tasks on failure.
- `scheduler.py` checks timezone-aware schedules and executes due tasks concurrently.
- `main.py` wires the default users and tasks together.

The included actions simulate I/O; replace their implementations with real,
appropriately secured integrations before using this service for production
file operations.

## Requirements

- Python 3.9+
- `pytest` for tests
- `tzdata` on Windows for IANA timezone data

## Setup

### macOS/Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

### Windows (PowerShell)

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

The application reads the listed settings directly from the process environment.
Set or export variables from `.env` using your preferred environment loader; no
dotenv dependency is required.

## Run

Run a one-time simulation for today at 12:00 in the configured timezone:

```bash
python -m src.task_service.main --simulate
```

Start the continuous scheduler:

```bash
python -m src.task_service.main
```

Configuration variables: `APP_TIMEZONE` (default `Asia/Jakarta`),
`TASK_TIMEOUT_SECONDS` (default `30.0`), `CHECK_INTERVAL_SECONDS` (default `30`),
and `LOG_LEVEL` (default `INFO`).

## Tests

```bash
python -m pytest
```
