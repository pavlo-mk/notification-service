import threading

import structlog

from app import health
from app.config import settings
from app.consumer import run_consumer

logger = structlog.get_logger()

if __name__ == "__main__":
    health_thread = threading.Thread(
        target=lambda: health.app.run(host="0.0.0.0", port=settings.FLASK_PORT),
        daemon=True,
    )
    health_thread.start()
    logger.info("Health endpoint started", port=settings.FLASK_PORT)

    run_consumer()
