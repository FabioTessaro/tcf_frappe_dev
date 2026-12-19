"""Base of the typed settings accessors (guide 24, DOM-SET-002).

An app declares its accessor once, in `<app>/interface/settings.py`:

    settings = SettingsAccessor("HR Settings", HRSettings)

and reads values with `settings().<field>`: a pydantic model with defaults, cached and cleared
when the Single is saved (the app's events.py calls `settings.clear()` on its on_update).
"""

from __future__ import annotations

from typing import Any

import frappe
from pydantic import BaseModel


class SettingsAccessor[M: BaseModel]:
    def __init__(self, doctype: str, model: type[M]) -> None:
        self.doctype = doctype
        self.model = model
        self._key = f"app_settings:{doctype}"

    def __call__(self) -> M:
        cached = frappe.cache.get_value(self._key)
        if cached is None:
            # Only the model's fields: never more than the accessor declares.
            stored: dict[str, Any] = frappe.db.get_singles_dict(self.doctype, cast=True)
            cached = {
                k: v for k, v in stored.items() if k in self.model.model_fields and v is not None
            }
            frappe.cache.set_value(self._key, cached)
        return self.model.model_validate(cached)

    def clear(self) -> None:
        frappe.cache.delete_value(self._key)
