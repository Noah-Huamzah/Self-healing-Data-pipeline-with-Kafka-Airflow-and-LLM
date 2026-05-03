EXPECTED_SCHEMA = {
    "event_id": str,
    "user_id": int,
    "event_type": str,
    "amount": float,
    "timestamp": str
}

def validate_event(event):
    errors = []

    # 1. Missing fields
    for field in EXPECTED_SCHEMA:
        if field not in event:
            errors.append(f"Missing field: {field}")

    # 2. Null values
    for key, value in event.items():
        if value is None:
            errors.append(f"Null value: {key}")

    # 3. Type validation
    for field, expected_type in EXPECTED_SCHEMA.items():
        if field in event and not isinstance(event[field], expected_type):
            errors.append(f"Wrong type for {field}")

    # 4. Schema drift
    for field in event.keys():
        if field not in EXPECTED_SCHEMA and field != "anomaly_type":
            errors.append(f"Unexpected field: {field}")

    return errors