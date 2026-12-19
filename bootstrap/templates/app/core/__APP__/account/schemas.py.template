"""Request models of the user's own account (BE-LAY-005)."""

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class LanguageIn(BaseModel):
    """Choose the language of your account."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    code: str = Field(min_length=2, max_length=10, pattern=r"^[a-z]{2,3}(-[A-Za-z]{2,4})?$")


class PreferencesIn(BaseModel):
    """Preferences to store on your account; a null value removes one (FE-SDK-004)."""

    model_config = ConfigDict(extra="forbid")

    values: dict[str, Any] = Field(max_length=50)


class AccountBoot(BaseModel):
    """Core's part of the boot data: the signed-in user's preferences (CT-BOOT-001)."""

    preferences: dict[str, Any]
