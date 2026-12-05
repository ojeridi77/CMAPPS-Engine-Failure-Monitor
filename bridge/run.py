import base64
import json
import time
from datetime import datetime, timezone

import paho.mqtt.client as mqtt

from bridge.config import cfg
from bridge.producer import delivery_report, make_producer
from bridge.validation import validate

LOG_INTERVAL_S = 10
stats = {"received": 0, "valid": 0, "rejected": 0}


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def log_stats() -> None:
    received = stats["received"]
    rate = stats["rejected"] / received * 100 if received else 0.0
    print(
        f"[BRIDGE] Received: {received}, Valid: {stats['valid']}, "
        f"Rejected: {stats['rejected']}, Rejection rate: {rate:.1f}%"
    )



def main():
    producer = make_producer(cfg.kafka_bootstrap)

    def on_connect(client, userdata, flags, reason_code, properties):
        print(f"[MQTT] connecté ({reason_code})")
        client.subscribe("factory/engine/+/telemetry", qos=1)

    def on_message(client, userdata, msg):
        stats["received"] += 1
        message, reason = validate(msg.payload)

        if message is not None:
            message["ingested_at"] = now_iso()

            producer.produce(
                cfg.topic_raw,
                key=message["engine_id"].encode(),
                value=json.dumps(message).encode(),
                on_delivery=delivery_report,
            )

            stats["valid"] += 1

        else:
            envelope = {
                "reason": reason,
                "mqtt_topic": msg.topic,
                "received_at": now_iso(),
            }

            try:
                envelope["raw"] = msg.payload.decode("utf-8")

            except UnicodeDecodeError:
                envelope["raw"] = base64.b64encode(msg.payload).decode("ascii")
                envelope["raw_encoding"] = "base64"

            producer.produce(
                cfg.topic_dlq,
                value=json.dumps(envelope).encode(),
                on_delivery=delivery_report
            )

            stats["rejected"] += 1


        producer.poll(0)  # déclenche les callbacks de livraison

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="factory-bridge")
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(cfg.mqtt_host, cfg.mqtt_port)
    client.loop_start()  # réseau MQTT dans un thread à part
    print("[BRIDGE] en écoute… (Ctrl+C pour arrêter)")

    try:
        while True:
            time.sleep(LOG_INTERVAL_S)
            log_stats()
    except KeyboardInterrupt:
        print("[BRIDGE] arrêt demandé")
    finally:
        client.loop_stop()
        client.disconnect()
        producer.flush(10)
        log_stats()


if __name__ == "__main__":
    main()