"""Boot data of the portal page (CT-BOOT-001).

Guests get only the guest column of guide 32 (CT-BOOT-002, SYS-ACC-004).
"""

from typing import Any

import frappe


def boot() -> dict[str, Any]:
    """Return the boot data of the current request."""
    data: dict[str, Any] = {
        "csrf_token": frappe.sessions.get_csrf_token(),
        "lang": frappe.local.lang,
    }
    user = frappe.session.user
    if user != "Guest":
        data["session"] = _session(user)
    return data


def _session(user: str) -> dict[str, Any]:
    full_name, user_type = frappe.db.get_value("User", user, ["full_name", "user_type"])
    return {
        "user": user,
        "full_name": full_name,
        "roles": frappe.get_roles(user),
        "user_type": user_type,
    }
