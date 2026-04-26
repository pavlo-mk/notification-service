import json
import signal
import sys

import structlog
from confluent_kafka import Consumer, KafkaError, KafkaException

from app.config import settings
from app.handlers import handle_event

logger = structlog.get_logger()

_running = True


def _shutdown(signum, frame):
    global _running
    logger.info("Shutdown signal received")
    _running = False


def run_consumer() -> None:
    signal.signal(signal.SIGTERM, _shutdown)
    signal.signal(signal.SIGINT, _shutdown)

    consumer = Consumer(
        {
            "bootstrap.servers": settings.KAFKA_BOOTSTRAP_SERVERS,
            "group.id": settings.KAFKA_GROUP_ID,
            "auto.offset.reset": "earliest",
            "enable.auto.commit": True,
        }
    )
    consumer.subscribe(settings.kafka_topics_list)
    logger.info("Consumer started", topics=settings.kafka_topics_list)

    try:
        while _running:
            msg = consumer.poll(timeout=1.0)

            if msg is None:
                continue

            if msg.error():
                if msg.error().code() == KafkaError._PARTITION_EOF:
                    continue
                logger.error("Kafka consumer error", error=str(msg.error()))
                raise KafkaException(msg.error())

            try:
                event = json.loads(msg.value().decode("utf-8"))
                handle_event(event)
            except json.JSONDecodeError:
                logger.error("Invalid JSON message", value=msg.value())
            except Exception as e:
                logger.error("Error handling event", error=str(e))

    finally:
        consumer.close()
        logger.info("Consumer closed")
