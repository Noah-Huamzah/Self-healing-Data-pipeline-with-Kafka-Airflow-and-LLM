import psycopg2
from config import POSTGRES_CONFIG

def get_connection():
    return psycopg2.connect(**POSTGRES_CONFIG)

def fetch_pending():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT id, event, errors, suggested_fix
        FROM fix_requests
        WHERE status = 'PENDING'
        ORDER BY created_at ASC
        LIMIT 5
    """)

    rows = cur.fetchall()

    cur.close()
    conn.close()

    return rows


def update_status(request_id, status):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        UPDATE fix_requests
        SET status = %s
        WHERE id = %s
    """, (status, request_id))

    conn.commit()
    cur.close()
    conn.close()


def main():
    while True:
        rows = fetch_pending()

        if not rows:
            print("No pending requests.")
            break

        for row in rows:
            req_id, event, errors, fix = row

            print("\n----------------------------")
            print(f"ID: {req_id}")
            print(f"Event: {event}")
            print(f"Errors: {errors}")
            print(f"Suggested Fix: {fix}")

            decision = input("Approve? (y/n/q): ").strip().lower()

            if decision == "y":
                update_status(req_id, "APPROVED")
                print("✅ Approved")

            elif decision == "n":
                update_status(req_id, "REJECTED")
                print("❌ Rejected")

            elif decision == "q":
                print("Exiting...")
                return


if __name__ == "__main__":
    main()