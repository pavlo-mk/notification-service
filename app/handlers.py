import structlog

from app.email_sender import send_task_notification

logger = structlog.get_logger()

SUPPORTED_EVENTS = {"task.created", "task.assigned"}


def handle_event(event: dict) -> None:
    event_type = event.get("event_type")

    if event_type not in SUPPORTED_EVENTS:
        logger.warning("Unknown event type, skipping", event_type=event_type)
        return

    assigned_to_email = event.get("assigned_to_email")
    assigned_to_name = event.get("assigned_to_name")
    task_title = event.get("title")
    critical_level = event.get("critical_level", "low")
    task_id = event.get("task_id")

    if not assigned_to_email:
        logger.info("No assignee, skipping notification", task_id=task_id)
        return

    logger.info(
        "Handling task event",
        event_type=event_type,
        task_id=task_id,
        to=assigned_to_email,
    )

    send_task_notification(
        to_email=assigned_to_email,
        to_name=assigned_to_name or "User",
        task_title=task_title or "Untitled",
        critical_level=critical_level,
        event_type=event_type,
    )
