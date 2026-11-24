# models/uom_validation.py
from dataclasses import dataclass


@dataclass(frozen=True)
class ParsedUom:
    raw: str
    category: str
    unit: str


@dataclass(frozen=True)
class UomValidationResult:
    item_name: str
    raw_uom: str | None
    is_valid: bool
    expected_categories: set[str]
    allowed_units: set[str]
    reason: str = ""