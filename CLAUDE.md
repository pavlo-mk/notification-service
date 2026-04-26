# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Install dependencies
pip install -r requirements-dev.txt

# Run locally
python main.py

# Run with Docker
docker compose up

# Run tests
pytest

# Unit tests only (no external deps)
pytest tests/unit/ -v

# Integration tests
pytest tests/integration/ -v

# Coverage
pytest --cov=app --cov-report=term-missing

# Lint
ruff check .
isort --check-only .
```

## Architecture

Single-purpose microservice that consumes Kafka events and sends email notifications.

**Entry point** — `main.py` starts two threads: a Flask health server (port 5001) and the Kafka consumer loop (main thread).

**Event flow:**
1. `app/consumer.py:run_consumer()` — blocking Kafka consumer loop, polls messages, deserializes JSON
2. `app/handlers.py:handle_event()` — routes by `event_type`, validates required fields, calls email sender
3. `app/email_sender.py:send_task_notification()` — builds and sends email via SendGrid

**Supported Kafka topics:** `task.created`, `task.assigned` (configured via `KAFKA_TOPICS` env var).

**No email is sent** if `assigned_to_email` is missing, or `SENDGRID_API_KEY` is empty (logs a warning instead).

**Testing:** All tests mock SendGrid and the Kafka consumer. No external services needed to run the test suite.
