from db import insert_fix_request
from rules import rule_based_fix
from llm import analyze_anomaly
import json
from db import insert_valid_event, insert_anomaly
from kafka import KafkaConsumer, KafkaProducer
from config import *
from validator import validate_event

#docker compose logs -f consumer

consumer = KafkaConsumer(
    RAW_TOPIC,
    bootstrap_servers=KAFKA_BROKER,
    value_deserializer=lambda x: json.loads(x.decode("utf-8")),
    group_id=GROUP_ID,
    auto_offset_reset="earliest",
    enable_auto_commit=True
)

producer = KafkaProducer(
    bootstrap_servers=KAFKA_BROKER,
    value_serializer=lambda v: json.dumps(v).encode("utf-8")
)

def main():
    for message in consumer:
        event = message.value

        errors = validate_event(event)
        rule_analysis = rule_based_fix(errors)
        
        if errors:
            rule_analysis = rule_based_fix(errors)
            llm_analysis = None
            try:
                llm_analysis = analyze_anomaly(event, errors)
            except Exception as e:
                llm_analysis = {"error": str(e)}

            analysis = {
                "rule_based": rule_analysis,
                "llm_based": llm_analysis
            }

            insert_anomaly(event, errors)
            insert_fix_request(event,errors,rule_analysis["fix_suggestion"])

            producer.send(ANOMALY_TOPIC, value={
                "event": event,
                "errors": errors,
                "analysis": analysis
            })

            print(f"ANOMALY: {errors}")
            print(f"ANALYSIS: {analysis}")
        
        else:
            insert_valid_event(event)
            producer.send(VALID_TOPIC, value=event)
            print(f"VALID: {event}")
              

if __name__ == "__main__":
    main()