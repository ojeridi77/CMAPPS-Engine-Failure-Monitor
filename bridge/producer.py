from confluent_kafka import Producer

def make_producer(bootstrap: str) -> Producer:
    return Producer({
        "bootstrap.servers": bootstrap,
        "acks": "all",                 # attendre la confirmation du broker
        "enable.idempotence": True,    # pas de doublon créé par les tentatives de renvoi
        "linger.ms": 20,               # regrouper les messages en petits lots
        "compression.type": "lz4",
    })

def delivery_report(err, msg):
    if err is not None:
        print(f"[KAFKA] échec de livraison : {err}")


