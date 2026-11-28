# AI Development Log

## Prompt themes

- Read and convert the supplied assessment document into a FastAPI/Streamlit implementation.
- Inspect the workspace and preserve an empty-workspace outcome without overwriting useful files.
- Generate independent risk, policy, audit, database, testing, UI, and documentation components.
- Produce actual evaluation output for all nine scenarios.

## Concrete corrections

1. **Incorrect shortcut considered:** An initial implementation could have treated any allowed software name as safe automatically. This was detected during policy review and corrected by requiring source, version, department, capability, and policy checks.
2. **Incomplete Docker calibration:** An initial decision draft might have approved Docker based on an Engineering department and ignored privileged container capabilities. The policy and tests were corrected to require MANUAL_REVIEW for Docker.
3. **Unsafe override exposure:** An unrestricted override endpoint would have been easy to add. The implementation instead requires a reviewer token and meaningful reason, stores a separate override record, and preserves the original assessment.

## Final engineering decisions

- The risk engine supplies evidence and a numeric score.
- The policy engine has precedence over the score.
- Banned and prohibited applications cannot be approved.
- Unknown software and unverified sources fail safely.
- All user text is treated as untrusted data.
- External intelligence uses an explicit degraded policy mode and never claims real-time verification.
