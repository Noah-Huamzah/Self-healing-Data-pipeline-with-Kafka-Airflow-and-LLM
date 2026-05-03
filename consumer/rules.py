def rule_based_fix(errors):
    fixes = []

    for error in errors:
        if "Missing field" in error:
            field = error.split(":")[-1].strip()
            fixes.append(f"Add missing field '{field}' with default value")

        elif "Wrong type" in error:
            field = error.split("for")[-1].strip()
            fixes.append(f"Cast '{field}' to correct type")

        elif "Unexpected field" in error:
            field = error.split(":")[-1].strip()
            fixes.append(f"Remove unexpected field '{field}'")

    return {
        "root_cause": ", ".join(errors),
        "fix_suggestion": "; ".join(fixes)
    }