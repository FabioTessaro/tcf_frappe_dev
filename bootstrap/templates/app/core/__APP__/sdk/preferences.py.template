"""The signed-in user's preferences, kept on their account (FE-SDK-004).

A preference is what should follow a person to another device: recent apps, table column
layouts and sorts, panel sizes, the theme. Each is a small JSON value under a key namespaced
by app and feature (`<app>.<feature>.<name>`), stored as one Frappe user default
(`pref:<key>`). The portal reads them all once from the boot data and writes changes in
batches through the account feature's `set_preferences` endpoint; backend code uses `get`
and `set`.

Preferences are not audited: they change how the portal looks for one person, not data or
configuration. The portal language is not a preference: it is `User.language`
(FE-I18N-011).
"""

from __future__ import annotations

import json
import re
from typing import Any

import frappe

PREFIX = "pref:"
KEY = re.compile(r"^[a-z][a-z0-9_]*(\.[a-z0-9][a-z0-9_-]*){2,}$")
KEY_MAX = 140
VALUE_MAX = 8 * 1024
KEYS_MAX = 200


class PreferenceError(ValueError):
    """A key or value the store refuses."""


def check_key(key: str) -> None:
    """Raise PreferenceError unless KEY is `<app>.<feature>.<name>`."""
    if len(key) > KEY_MAX or not KEY.match(key):
        raise PreferenceError(f"invalid preference key: {key!r}")


def _encode(value: Any) -> str:
    raw = json.dumps(value, separators=(",", ":"), ensure_ascii=False)
    if len(raw.encode()) > VALUE_MAX:
        raise PreferenceError("preference value too large")
    return raw


def _user(user: str | None) -> str:
    user = user or frappe.session.user
    if user == "Guest":
        raise PreferenceError("guests have no preferences")
    return user


def _stored(user: str) -> dict[str, str]:
    # User defaults of this user only: the account's own key-value store.
    rows = frappe.get_all(
        "DefaultValue",
        filters={"parent": user, "defkey": ["like", f"{PREFIX}%"]},
        fields=["defkey", "defvalue"],
    )
    return {row.defkey.removeprefix(PREFIX): row.defvalue for row in rows}


def all_for(user: str | None = None) -> dict[str, Any]:
    """Every preference of USER (default the signed-in user), decoded; unreadable ones are
    left out."""
    result: dict[str, Any] = {}
    for key, raw in _stored(_user(user)).items():
        try:
            result[key] = json.loads(raw)
        except TypeError, ValueError:
            continue
    return result


def get(key: str, default: Any = None, user: str | None = None) -> Any:
    """The preference KEY of USER, or DEFAULT."""
    check_key(key)
    raw = frappe.defaults.get_user_default(PREFIX + key, user=_user(user))
    if raw is None:
        return default
    try:
        return json.loads(raw)
    except TypeError, ValueError:
        return default


def set_many(values: dict[str, Any], user: str | None = None) -> None:
    """Store VALUES for USER; a None value removes its key. Every key and value is checked
    before anything is written, so a refused batch changes nothing."""
    user = _user(user)
    for key in values:
        check_key(key)
    encoded = {key: None if value is None else _encode(value) for key, value in values.items()}
    stored = _stored(user)
    after = {k for k in stored if encoded.get(k, "") is not None}
    after |= {k for k, v in encoded.items() if v is not None}
    if len(after) > KEYS_MAX:
        raise PreferenceError("too many preferences")
    for key, raw in encoded.items():
        if raw is None:
            if key in stored:
                frappe.defaults.clear_user_default(PREFIX + key, user=user)
        elif stored.get(key) != raw:
            frappe.defaults.set_user_default(PREFIX + key, raw, user=user)


def set(key: str, value: Any, user: str | None = None) -> None:  # noqa: A001 — the sdk's verb
    """Store VALUE as USER's preference KEY; None removes it."""
    set_many({key: value}, user=user)
