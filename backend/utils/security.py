import os
import secrets

def verify_reviewer_token(provided: str) -> bool:
    expected = os.getenv("REVIEWER_TOKEN", "")
    return bool(expected) and bool(provided) and secrets.compare_digest(provided, expected)
