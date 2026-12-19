"""Base of the typed settings accessors (guide 24, DOM-SET-002).

An app declares its accessor once, in `<app>/interface/settings.py`:

    settings = SettingsAccessor("HR Settings", HRSettings)

and reads values with `settings().<field>`: a pydantic model with defaults, cached and cleared
when the Single is saved (the app's events.py calls `settings.clear()` on its on_update).
"""

from __future__ import annotations

from typing import Any, get_args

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
            cached.update(self._tables())
            frappe.cache.set_value(self._key, cached)
        return self.model.model_validate(cached)

    def _tables(self) -> dict[str, list[dict[str, Any]]]:
        # Child tables of the Single the model declares: their rows, in order, with the fields
        # of the row model (the singles dict holds only plain fields).
        tables: dict[str, list[dict[str, Any]]] = {}
        for df in frappe.get_meta(self.doctype).get_table_fields():
            field = self.model.model_fields.get(df.fieldname)
            if field is None:
                continue
            row_model = _row_model(field.annotation)
            fields = list(row_model.model_fields) if row_model else ["*"]
            tables[df.fieldname] = frappe.get_all(
                df.options,
                filters={
                    "parent": self.doctype,
                    "parenttype": self.doctype,
                    "parentfield": df.fieldname,
                },
                fields=fields,
                order_by="idx asc",
            )
        return tables

    def clear(self) -> None:
        frappe.cache.delete_value(self._key)


def _row_model(annotation: Any) -> type[BaseModel] | None:
    """The row model of a table field typed `tuple[Row, ...]` or `list[Row]`."""
    for arg in get_args(annotation):
        if isinstance(arg, type) and issubclass(arg, BaseModel):
            return arg
    return None
