"""Party helpers and party scoping (guide 21, guide 300, guide 202 `sdk.party`).

Party types are referenced by code only (DOM-PTY-002), and a party may hold several at once
(DOM-PTY-003). A membership, a party's type and a party count only while they are valid today
and the party is Active.

Party scoping (SEC-MOD-002): an app lists in its hooks.py the doctypes external users may read,
with the field that links each to Party,

    party_scoped_doctypes = {"Purchase Order": "supplier"}

and wires the helpers in the slice's permissions.py:

    def query_conditions(user): return scope_conditions("Purchase Order", user)
    def has_permission(doc, ptype, user): return has_party_access(doc, user)

Scoping depends only on Party and Party Member, never on the type (DOM-PTY-006). Internal users
are not party scoped: role permissions decide for them.
"""

from __future__ import annotations

from collections.abc import Iterable
from datetime import date
from typing import Any

import frappe
from frappe.utils import getdate, today

ACTIVE = "Active"
PARTY = "Party"
WEBSITE_USER = "Website User"


def _valid(row: Any, on: date) -> bool:
    start, end = row.get("valid_from"), row.get("valid_to")
    return (not start or getdate(start) <= on) and (not end or getdate(end) >= on)


def _active_parties(names: Iterable[str]) -> set[str]:
    names = list(names)
    if not names:
        return set()
    # perm-bypass: scoping reads memberships for the permission check itself.
    return set(
        frappe.get_all(PARTY, filters={"name": ["in", names], "status": ACTIVE}, pluck="name")
    )


def is_external(user: str | None = None) -> bool:
    """Whether USER (default: the current user) is an external user: a Website User."""
    user = user or frappe.session.user
    if user == "Guest":
        return False
    return bool(frappe.db.get_value("User", user, "user_type") == WEBSITE_USER)


def user_parties(user: str | None = None) -> list[str]:
    """The parties USER (default: the current user) is a valid member of today, primary first."""
    user = user or frappe.session.user
    on = getdate(today())
    # perm-bypass: scoping reads memberships for the permission check itself.
    rows = frappe.get_all(
        "Party Member",
        filters={"user": user},
        fields=["party", "is_primary", "valid_from", "valid_to"],
        order_by="is_primary desc, party asc",
    )
    valid = [row.party for row in rows if _valid(row, on)]
    active = _active_parties(valid)
    return list(dict.fromkeys(p for p in valid if p in active))


def _active_types() -> set[str]:
    # perm-bypass: party types are reference data.
    return set(frappe.get_all("Party Type", filters={"is_active": 1}, pluck="name"))


def party_types(party: str) -> list[str]:
    """The codes of the types PARTY holds today (several at once, DOM-PTY-003)."""
    on = getdate(today())
    # perm-bypass: party roles are read for the helpers' own checks.
    rows = frappe.get_all(
        "Party Role",
        filters={"parent": party, "parenttype": PARTY},
        fields=["party_type", "valid_from", "valid_to"],
    )
    active = _active_types()
    return sorted({r.party_type for r in rows if _valid(r, on) and r.party_type in active})


def has_party_role(party: str, code: str) -> bool:
    """Whether PARTY holds the type CODE today (DOM-PTY-008)."""
    return code in party_types(party) and bool(_active_parties([party]))


def parties_with_role(code: str) -> list[str]:
    """The active parties holding the type CODE today (DOM-PTY-008)."""
    if code not in _active_types():
        return []
    on = getdate(today())
    # perm-bypass: party roles are read for the helpers' own checks.
    rows = frappe.get_all(
        "Party Role",
        filters={"party_type": code, "parenttype": PARTY},
        fields=["parent", "valid_from", "valid_to"],
    )
    return sorted(_active_parties(r.parent for r in rows if _valid(r, on)))


def user_party_types(user: str | None = None) -> dict[str, list[str]]:
    """USER's parties today, each with the codes of its types (boot data, CT-BOOT-001)."""
    return {party: party_types(party) for party in user_parties(user)}


def scoped_doctypes() -> dict[str, str]:
    """Doctype → the field linking it to Party, from every app's `party_scoped_doctypes`."""
    found: dict[str, str] = {}
    for doctype, fields in (frappe.get_hooks("party_scoped_doctypes") or {}).items():
        values = fields if isinstance(fields, list) else [fields]
        if values:
            found[doctype] = values[-1]
    return found


def _party_field(doctype: str) -> str:
    field = scoped_doctypes().get(doctype)
    if field is None:
        raise TypeError(f"{doctype} is not declared in party_scoped_doctypes (SEC-MOD-002)")
    return field


def scope_conditions(doctype: str, user: str | None = None) -> str:
    """The SQL condition limiting DOCTYPE to USER's parties: for `permission_query_conditions`.

    Empty for internal users; for an external user without a party, nothing matches."""
    field = _party_field(doctype)
    user = user or frappe.session.user
    if not is_external(user):
        return ""
    parties = user_parties(user)
    if not parties:
        return "1=0"
    values = ", ".join(frappe.db.escape(p) for p in parties)
    return f"`tab{doctype}`.`{field}` in ({values})"


def has_party_access(doc: Any, user: str | None = None) -> bool:
    """Whether USER may see DOC as far as its party goes: for `has_permission`."""
    field = _party_field(doc.doctype)
    user = user or frappe.session.user
    if not is_external(user):
        return True
    return doc.get(field) in user_parties(user)
