import json
import psycopg2
from config import POSTGRES_CONFIG

def get_connection():
    return psycopg2.connect(**POSTGRES_CONFIG)

def insert_valid_event(event):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO validated_events (event_id, user_id, event_type, amount, timestamp)
        VALUES (%s, %s, %s, %s, %s)
    """, (
        event.get("event_id"),
        event.get("user_id"),
        event.get("event_type"),
        event.get("amount"),
        event.get("timestamp")
    ))

    conn.commit()
    cur.close()
    conn.close()

def insert_anomaly(event, errors):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO anomaly_events (raw_event, errors)
        VALUES (%s, %s)
    """, (
        json.dumps(event),
        errors
    ))

    conn.commit()
    cur.close()
    conn.close()
    
    
def insert_fix_request(event, errors, suggested_fix):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO fix_requests (event, errors, suggested_fix)
        VALUES (%s, %s, %s)
    """, (
        json.dumps(event),
        errors,
        suggested_fix
    ))

    conn.commit()
    cur.close()
    conn.close()