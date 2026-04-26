"""
Integration tests for the notification service health endpoint
and consumer event handling pipeline.
"""
from unittest.mock import MagicMock, patch


class TestHealthEndpoint:
    def test_health_returns_ok(self, client):
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json["status"] == "ok"


class TestEventPipeline:
    def test_full_task_created_pipeline(self):
        """Test full flow: raw Kafka message → handler → email sent."""
        import json

        raw_message = json.dumps(
            {
                "event_type": "task.created",
                "task_id": "test-uuid",
                "title": "Integration Test Task",
                "critical_level": "critical",
                "assigned_to_email": "dev@example.com",
                "assigned_to_name": "Dev",
            }
        ).encode("utf-8")

        mock_msg = MagicMock()
        mock_msg.value.return_value = raw_message
        mock_msg.error.return_value = None

        with patch("app.email_sender.SendGridAPIClient") as MockClient:
            mock_instance = MockClient.return_value
            mock_instance.send.return_value.status_code = 202

            with patch("app.email_sender.settings") as mock_settings:
                mock_settings.SENDGRID_API_KEY = "SG.test"
                mock_settings.SENDGRID_FROM_EMAIL = "noreply@test.com"

                from app.handlers import handle_event

                event = json.loads(raw_message.decode("utf-8"))
                handle_event(event)

                mock_instance.send.assert_called_once()

    def test_full_task_assigned_pipeline(self):
        import json

        raw_message = json.dumps(
            {
                "event_type": "task.assigned",
                "task_id": "test-uuid-2",
                "title": "Assigned Task",
                "critical_level": "high",
                "assigned_to_email": "new_dev@example.com",
                "assigned_to_name": "New Dev",
            }
        ).encode("utf-8")

        with patch("app.handlers.send_task_notification") as mock_send:
            from app.handlers import handle_event

            event = json.loads(raw_message.decode("utf-8"))
            handle_event(event)

            mock_send.assert_called_once_with(
                to_email="new_dev@example.com",
                to_name="New Dev",
                task_title="Assigned Task",
                critical_level="high",
                event_type="task.assigned",
            )
