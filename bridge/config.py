import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass
class Config:
    mqtt_host: str
    mqtt_port: int
    kafka_bootstrap: str
    topic_raw: str
    topic_dlq: str


def load_config() -> Config:
    return Config(
    mqtt_host = os.getenv("MQTT_HOST", "localhost"),
    mqtt_port = int(os.getenv("MQTT_PORT", "1883")),
    kafka_bootstrap = os.getenv("KAFKA_BOOTSTRAP", "localhost:9092"),
    topic_raw = os.getenv("KAFKA_TOPIC_RAW", "engine.telemetry.raw"),
    topic_dlq = os.getenv("KAFKA_TOPIC_DLQ", "engine.telemetry.dlq"),
    )

cfg = load_config()