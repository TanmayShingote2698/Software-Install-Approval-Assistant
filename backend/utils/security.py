import os
import secrets

def verify_reviewer_token(provided: str) -> bool:
    expected = os.getenv("REVIEWER_TOKEN", "dev-reviewer-token")
    return secrets.compare_digest(provided, expected)
