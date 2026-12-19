"""Constants of the audit trail (guide 302)."""

from typing import Literal

# One hash chain for the site. More streams (one per app, per party) are possible later:
# every event names its stream, and each stream has its own head.
MAIN_STREAM = "main"

Category = Literal["data", "action", "read", "security", "configuration"]
Channel = Literal["portal", "desk", "integration", "job", "system"]

# Fields of an Audit Event covered by its hash, in canonical order (SEC-AUD-004).
HASHED_FIELDS = (
    "event",
    "category",
    "user",
    "impersonated_by",
    "party",
    "channel",
    "ref_doctype",
    "ref_name",
    "reason",
    "changes",
    "data",
    "ip",
    "user_agent",
    "trace_id",
    "timestamp",
    "stream",
    "seq",
    "prev_hash",
)

# Fields left out of the field-level diff of a changed record.
UNDIFFED_FIELDS = frozenset({"modified", "modified_by", "creation", "owner", "idx", "docstatus"})

TIMESTAMP_FORMAT = "%Y-%m-%d %H:%M:%S.%f"
