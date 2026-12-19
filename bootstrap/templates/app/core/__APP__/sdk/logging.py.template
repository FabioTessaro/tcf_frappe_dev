"""Trace ids and structured logging (SYS-LIFE-001, SEC-OBS-001, SEC-OBS-002).

The client sends one `X-Trace-Id` per user action; the request hooks take it, or create one
when it is missing or malformed. Code outside a request (jobs, the console) gets a fresh id.

Every app logs through `get_logger("<app>.<feature>")`:

    log = get_logger("hr.leave_requests")
    log.info("leave_request_submitted", request=doc.name)
    log.warning("approver_missing", code="hr.leave_requests.no_approver", employee=emp)

Each call writes one JSON line: timestamp, level, logger, app, feature, event, error code,
trace id, user and site, plus the call's fields. Fields MUST NOT hold secrets or personal data
beyond identifiers (SEC-OBS-005). Lines go to Frappe's log files, `logs/<name>.log` for the
bench and `sites/<site>/logs/<name>.log` for the site serving the call, or to stderr when
`FRAPPE_STREAM_LOGGING` is set.

The level is `platform_log_level` from the site or common configuration, INFO by default, on every
kind of server: Frappe's own default (WARNING under `bench start`, ERROR elsewhere) would drop
the platform's INFO and WARNING lines in production. It applies to these loggers only, not to
Frappe's own.
"""

from __future__ import annotations

import json
import logging
import re
import uuid
from datetime import UTC, datetime
from typing import Any

import frappe

TRACE_HEADER = "X-Trace-Id"
_VALID = re.compile(r"^[A-Za-z0-9-]{8,64}$")


def new_trace_id() -> str:
    return uuid.uuid4().hex


def set_trace_id(value: str | None) -> str:
    """Use VALUE as this request's trace id when it is well formed, else a new one."""
    current = value if value and _VALID.match(value) else new_trace_id()
    frappe.local.trace_id = current
    return current


def trace_id() -> str:
    """The trace id of the current request or job."""
    current: str | None = getattr(frappe.local, "trace_id", None)
    return current or set_trace_id(None)


LEVEL_KEY = "platform_log_level"
DEFAULT_LEVEL = logging.INFO
_LEVELS = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}


def configured_level() -> int:
    """The level of the platform's loggers: `platform_log_level` (DEBUG … CRITICAL), else INFO."""
    name = str(frappe.conf.get(LEVEL_KEY) or "").upper()
    return getattr(logging, name) if name in _LEVELS else DEFAULT_LEVEL


class JsonFormatter(logging.Formatter):
    """One JSON object per line (SEC-OBS-002): the fields `AppLogger` puts on the record."""

    def format(self, record: logging.LogRecord) -> str:
        line: dict[str, Any] = {
            "timestamp": datetime.fromtimestamp(record.created, UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,  # Frappe's name ends with "-<site>"; AppLogger's does not
            **getattr(record, "platform_line", {"event": record.getMessage()}),
        }
        return json.dumps(line, default=str, ensure_ascii=False)


class AppLogger:
    """A structured logger of one `<app>.<feature>` (SEC-OBS-002).

    It looks the Frappe logger up on every call, so a line goes to the folder of the site
    serving it (a bench serves several sites from one process) and follows `platform_log_level`.
    """

    def __init__(self, name: str) -> None:
        self.name = name
        app, _, rest = name.partition(".")
        self.app = app
        self.feature = rest.split(".", 1)[0] or None

    @property
    def logger(self) -> logging.Logger:
        """The Frappe logger of this name for the current site, as JSON at the set level."""
        logger: logging.Logger = frappe.logger(self.name, allow_site=True)
        for handler in logger.handlers:  # Frappe may add handlers again (set_log_level)
            if not isinstance(handler.formatter, JsonFormatter):
                handler.setFormatter(JsonFormatter())
        logger.setLevel(configured_level())
        return logger

    def debug(self, event: str, *, code: str | None = None, **fields: Any) -> None:
        self.log(logging.DEBUG, event, code=code, **fields)

    def info(self, event: str, *, code: str | None = None, **fields: Any) -> None:
        self.log(logging.INFO, event, code=code, **fields)

    def warning(self, event: str, *, code: str | None = None, **fields: Any) -> None:
        self.log(logging.WARNING, event, code=code, **fields)

    def error(self, event: str, *, code: str | None = None, **fields: Any) -> None:
        self.log(logging.ERROR, event, code=code, **fields)

    def log(self, level: int, event: str, *, code: str | None = None, **fields: Any) -> None:
        """Write EVENT (a snake_case name) at LEVEL, with the error CODE and FIELDS."""
        logger = self.logger
        if not logger.isEnabledFor(level):
            return
        session = getattr(frappe.local, "session", None)
        line = {
            "logger": self.name,
            "app": self.app,
            "feature": self.feature,
            "event": event,
            "error_code": code,
            "trace_id": trace_id(),
            "user": getattr(session, "user", None),
            "site": getattr(frappe.local, "site", None),
            **fields,
        }
        logger.log(level, event, extra={"platform_line": line})


def get_logger(name: str) -> AppLogger:
    """The structured logger `<app>.<feature>` (SEC-OBS-002)."""
    return AppLogger(name)
