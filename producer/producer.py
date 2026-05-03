import json
import random
import uuid
from datetime import datetime
from kafka import KafkaProducer
from faker import Faker
import time

from config import KAFKA_BROKER, TOPIC

fake = Faker()

producer = KafkaProducer(
    bootstrap_servers=KAFKA_BROKER,
    value_serializer=lambda v: json.dumps(v).encode("utf-8")
)

EVENT_TYPES = ["click", "purchase", "login", "logout"]

def generate_clean_event():
    return {
        "event_id": str(uuid.uuid4()),
        "user_id": random.randint(1, 1000),
        "event_type": random.choice(EVENT_TYPES),
        "amount": round(random.uniform(10, 500), 2),
        "timestamp": datetime.utcnow().isoformat()
    }

def inject_anomaly(event):
    anomaly_type = random.choice([
        "missing_field",
        "null_value",
        "wrong_type",
        "schema_drift"
    ])

    if anomaly_type == "missing_field":
        event.pop(random.choice(list(event.keys())), None)

    elif anomaly_type == "null_value":
        event[random.choice(list(event.keys()))] = None

    elif anomaly_type == "wrong_type":
        event["amount"] = "INVALID_AMOUNT"

    elif anomaly_type == "schema_drift":
        event["unexpected_field"] = fake.word()

    event["anomaly_type"] = anomaly_type
    return event

def main():
    while True:
        event = generate_clean_event()

        # Inject anomaly ~30% of time
        if random.random() < 0.3:
            event = inject_anomaly(event)

        producer.send(TOPIC, value=event)
        print(f"Sent: {event}")

        time.sleep(1)

if __name__ == "__main__":
    main()