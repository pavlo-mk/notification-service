import structlog
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail

from app.config import settings

logger = structlog.get_logger()


def send_task_notification(
    to_email: str,
    to_name: str,
    task_title: str,
    critical_level: str,
    event_type: str,
) -> None:
    subject_map = {
        "task.created": f"New task assigned to you: {task_title}",
        "task.assigned": f"You have been assigned a task: {task_title}",
    }
    subject = subject_map.get(event_type, f"Task update: {task_title}")

    body = (
        f"<p>Hi {to_name},</p>"
        f"<p>A task has been assigned to you:</p>"
        f"<ul>"
        f"<li><strong>Title:</strong> {task_title}</li>"
        f"<li><strong>Priority:</strong> {critical_level.upper()}</li>"
        f"</ul>"
        f"<p>Log in to view and manage your tasks.</p>"
    )

    message = Mail(
        from_email=settings.SENDGRID_FROM_EMAIL,
        to_emails=to_email,
        subject=subject,
        html_content=body,
    )

    if not settings.SENDGRID_API_KEY:
        logger.warning("SendGrid not configured, skipping email", to=to_email)
        return

    try:
        client = SendGridAPIClient(settings.SENDGRID_API_KEY)
        response = client.send(message)
        logger.info("Email sent", to=to_email, status=response.status_code)
    except Exception as e:
        logger.error("Failed to send email", to=to_email, error=str(e))
        raise
