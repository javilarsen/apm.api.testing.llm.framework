# services/uom_validator_service.py
from config.uom_config import VALID_UOM_BY_CATEGORY, VARIABLE_CATEGORY_HINTS
from models.uom_validation import ParsedUom, UomValidationResult


def parse_uom(uom_value: str | None) -> ParsedUom | None:
    """Parsea valores tipo 'TEMPERATURE::C', '::%' o '::'."""
    if not isinstance(uom_value, str) or "::" not in uom_value:
        return None

    category, unit = uom_value.split("::", maxsplit=1)
    return ParsedUom(
        raw=uom_value,
        category=category.strip(),
        unit=unit.strip(),
    )


def infer_expected_categories(
    item_name: str,
    explicit_category: str | None = None,
) -> set[str]:
    if explicit_category is not None:
        return {explicit_category.strip().upper() if explicit_category.strip() else ""}

    normalized = item_name.lower()
    matched: set[str] = set()
    for keyword, categories in VARIABLE_CATEGORY_HINTS.items():
        if keyword in normalized:
            matched.update(categories)
    return matched


def validate_uom(
    item_name: str,
    raw_uom: str | None,
    expected_category: str | None = None,
) -> UomValidationResult:
    expected_categories = infer_expected_categories(item_name, expected_category)
    allowed_units: set[str] = set()
    for cat in expected_categories:
        allowed_units.update(VALID_UOM_BY_CATEGORY.get(cat, set()))

    parsed = parse_uom(raw_uom)
    if parsed is None:
        return UomValidationResult(
            item_name=item_name,
            raw_uom=raw_uom,
            is_valid=False,
            expected_categories=expected_categories,
            allowed_units=allowed_units,
            reason=f"Invalid UoM format '{raw_uom}' for '{item_name}'. Expected '<CATEGORY>::<UNIT>'.",
        )

    if expected_categories and parsed.category not in expected_categories:
        return UomValidationResult(
            item_name=item_name,
            raw_uom=raw_uom,
            is_valid=False,
            expected_categories=expected_categories,
            allowed_units=allowed_units,
            reason=(
                f"Unexpected UoM category '{parsed.category}' for '{item_name}'. "
                f"Expected one of {sorted(expected_categories)}."
            ),
        )

    category_units = VALID_UOM_BY_CATEGORY.get(parsed.category)
    if category_units is None:
        return UomValidationResult(
            item_name=item_name,
            raw_uom=raw_uom,
            is_valid=False,
            expected_categories=expected_categories,
            allowed_units=allowed_units,
            reason=f"Unknown UoM category '{parsed.category}' for '{item_name}'.",
        )

    if parsed.unit not in category_units:
        return UomValidationResult(
            item_name=item_name,
            raw_uom=raw_uom,
            is_valid=False,
            expected_categories=expected_categories,
            allowed_units=category_units,
            reason=(
                f"Unit '{parsed.unit}' is not valid for category '{parsed.category}' "
                f"in '{item_name}'. Allowed units: {sorted(category_units)}."
            ),
        )

    return UomValidationResult(
        item_name=item_name,
        raw_uom=raw_uom,
        is_valid=True,
        expected_categories=expected_categories,
        allowed_units=category_units,
    )