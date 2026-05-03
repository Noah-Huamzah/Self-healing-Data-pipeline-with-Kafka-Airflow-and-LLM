KAFKA_BROKER = "kafka:9092"

RAW_TOPIC = "raw_events"
VALID_TOPIC = "validated_events"
ANOMALY_TOPIC = "anomaly_events"
GROUP_ID = "validation-group"

POSTGRES_CONFIG = {
    "host": "postgres",
    "database": "pipeline_db",
    "user": "admin",
    "password": "admin"
}