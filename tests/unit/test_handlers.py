from unittest.mock import patch

import pytest


class TestHandleEvent:
    def test_task_created_sends_email(self):
        event = {
            "event_type": "task.created",
            "task_id": "some-uuid",
            "title": "Fix bug",
            "critical_level": "high",
            "assigned_to_email": "user@example.com",
            "assigned_to_name": "John",
        }

        with patch("app.handlers.send_task_notification") as mock_send:
            from app.handlers import handle_event

            handle_event(event)

            mock_send.assert_called_once_with(
                to_email="user@example.com",
                to_name="John",
                task_title="Fix bug",
                critical_level="high",
                event_type="task.created",
            )

    def test_task_assigned_sends_email(self):
        event = {
            "event_type": "task.assigned",
            "task_id": "some-uuid",
            "title": "Review PR",
            "critical_level": "medium",
            "assigned_to_email": "dev@example.com",
            "assigned_to_name": "Dev",
        }

        with patch("app.handlers.send_task_notification") as mock_send:
            from app.handlers import handle_event

            handle_event(event)

            mock_send.assert_called_once()

    def test_unknown_event_type_is_skipped(self):
        event = {"event_type": "task.deleted", "task_id": "some-uuid"}

        with patch("app.handlers.send_task_notification") as mock_send:
            from app.handlers import handle_event

            handle_event(event)

            mock_send.assert_not_called()

    def test_event_without_assignee_is_skipped(self):
        event = {
            "event_type": "task.created",
            "task_id": "some-uuid",
            "title": "Free Task",
            "critical_level": "low",
            "assigned_to_email": None,
        }

        with patch("app.handlers.send_task_notification") as mock_send:
            from app.handlers import handle_event

            handle_event(event)

            mock_send.assert_not_called()

    def test_missing_event_type_is_skipped(self):
        event = {"task_id": "some-uuid"}

        with patch("app.handlers.send_task_notification") as mock_send:
            from app.handlers import handle_event

            handle_event(event)

            mock_send.assert_not_called()


class TestEmailSender:
    def test_send_skipped_when_no_api_key(self):
        with patch("app.email_sender.settings") as mock_settings:
            mock_settings.SENDGRID_API_KEY = ""
            mock_settings.SENDGRID_FROM_EMAIL = "noreply@test.com"

            with patch("app.email_sender.SendGridAPIClient") as mock_client:
                from app.email_sender import send_task_notification

                send_task_notification(
                    to_email="user@example.com",
                    to_name="User",
                    task_title="Task",
                    critical_level="low",
                    event_type="task.created",
                )

                mock_client.assert_not_called()

    def test_send_calls_sendgrid_when_key_set(self):
        with patch("app.email_sender.settings") as mock_settings:
            mock_settings.SENDGRID_API_KEY = "SG.test-key"
            mock_settings.SENDGRID_FROM_EMAIL = "noreply@test.com"

            with patch("app.email_sender.SendGridAPIClient") as MockClient:
                mock_instance = MockClient.return_value
                mock_instance.send.return_value.status_code = 202

                from app.email_sender import send_task_notification

                send_task_notification(
                    to_email="user@example.com",
                    to_name="User",
                    task_title="Task",
                    critical_level="high",
                    event_type="task.assigned",
                )

                mock_instance.send.assert_called_once()
