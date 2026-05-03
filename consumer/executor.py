import psycopg2
import json
from config import POSTGRES_CONFIG
from datetime import datetime, timezone

def get_connection():
    return psycopg2.connect(**POSTGRES_CONFIG)


# 🔧 Apply rule-based fixes
def apply_fix(event, errors):
    event = dict(event)  # copy

    for error in errors:
        if "Unexpected field" in error:
            field = error.split(":")[-1].strip()
            event.pop(field, None)

        elif "Missing field" in error:
            field = error.split(":")[-1].strip()

            if field == "event_id":
                import uuid
                event[field] = str(uuid.uuid4())

            elif field == "timestamp":
                
                event[field] = datetime.now(timezone.utc).isoformat()

            elif field == "amount":
                event[field] = 0.0

            elif field == "user_id":
                event[field] = -1

            else:
                event[field] = None

        elif "Wrong type" in error:
            field = error.split("for")[-1].strip()   # ✅ FIX

            try:
                if field == "amount":
                    event[field] = float(event.get(field, 0))
                elif field == "user_id":
                    event[field] = int(event.get(field, -1))
            except:
                if field == "amount":
                    event[field] = 0.0
                elif field == "user_id":
                    event[field] = -1

        elif "Null value" in error:
            field = error.split(":")[-1].strip()
            event[field] = 0

    return event


def fetch_approved():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT id, event, errors
        FROM fix_requests
        WHERE status = 'APPROVED'
        ORDER BY created_at ASC
        LIMIT 10
    """)

    rows = cur.fetchall()
    cur.close()
    conn.close()

    return rows


def insert_valid(event):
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


def mark_executed(request_id):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        UPDATE fix_requests
        SET status = 'EXECUTED'
        WHERE id = %s
    """, (request_id,))

    conn.commit()
    cur.close()
    conn.close()


def main():
    rows = fetch_approved()

    if not rows:
        print("No approved fixes.")
        return

    for row in rows:
        req_id, event, errors = row

        print(f"\nProcessing ID: {req_id}")

        fixed_event = apply_fix(event, errors)

        insert_valid(fixed_event)
        mark_executed(req_id)

        print(f"✅ Fixed and inserted: {fixed_event}")


if __name__ == "__main__":
    main()