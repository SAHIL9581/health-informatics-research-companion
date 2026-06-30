import re
import logging

logger = logging.getLogger(__name__)

REQUIRED_COLUMNS_FOR_ML = {"age", "bmi", "blood_pressure", "glucose", "outcome"}
REQUIRED_COLUMNS_FOR_DATASET = {"age", "bmi", "blood_pressure", "glucose"}


def validate_csv_columns(columns, required=REQUIRED_COLUMNS_FOR_DATASET):
    columns_lower = {c.lower().strip() for c in columns}
    missing = required - columns_lower
    if missing:
        logger.warning("Missing required columns: %s", missing)
        return False, list(missing)
    return True, []


def validate_positive_integer(value, name="value"):
    try:
        v = int(value)
        if v <= 0:
            raise ValueError(f"{name} must be positive")
        return True, v
    except (ValueError, TypeError) as e:
        logger.warning("Validation failed for %s: %s", name, e)
        return False, None


def validate_float_range(value, min_v=0, max_v=1, name="value"):
    try:
        v = float(value)
        if v < min_v or v > max_v:
            raise ValueError(f"{name} must be between {min_v} and {max_v}")
        return True, v
    except (ValueError, TypeError) as e:
        logger.warning("Validation failed for %s: %s", name, e)
        return False, None


def sanitize_input(text, max_length=1000):
    if not isinstance(text, str):
        return ""
    sanitized = re.sub(r"[<>\'\"\\;]", "", text)
    return sanitized[:max_length]


def validate_email(email):
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(pattern, str(email)))
