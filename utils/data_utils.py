import math
import logging

logger = logging.getLogger(__name__)

NUMERIC_TYPES = {int, float}


def try_parse_numeric(value):
    try:
        return float(value)
    except (ValueError, TypeError):
        return None


def compute_descriptive_stats(data, columns):
    stats = {}
    for col in columns:
        values = []
        for row in data:
            v = try_parse_numeric(row.get(col))
            if v is not None:
                values.append(v)
        if not values:
            stats[col] = {
                "count": 0,
                "mean": None,
                "std": None,
                "min": None,
                "max": None,
                "median": None,
                "q1": None,
                "q3": None,
            }
            continue
        values.sort()
        n = len(values)
        mean = sum(values) / n
        variance = sum((x - mean) ** 2 for x in values) / n if n > 1 else 0
        std = math.sqrt(variance)
        min_v = values[0]
        max_v = values[-1]
        median = values[n // 2] if n % 2 == 1 else (values[n // 2 - 1] + values[n // 2]) / 2
        q1 = values[n // 4]
        q3 = values[(3 * n) // 4]
        missing = sum(1 for row in data if try_parse_numeric(row.get(col)) is None)
        stats[col] = {
            "count": n,
            "mean": round(mean, 4),
            "std": round(std, 4),
            "min": round(min_v, 4),
            "max": round(max_v, 4),
            "median": round(median, 4),
            "q1": round(q1, 4),
            "q3": round(q3, 4),
            "missing": missing,
            "missing_pct": round(missing / len(data) * 100, 2) if data else 0,
        }
    return stats


def compute_correlation_matrix(data, columns):
    corr = {}
    for col1 in columns:
        corr[col1] = {}
        for col2 in columns:
            pairs = []
            for row in data:
                v1 = try_parse_numeric(row.get(col1))
                v2 = try_parse_numeric(row.get(col2))
                if v1 is not None and v2 is not None:
                    pairs.append((v1, v2))
            if len(pairs) < 3:
                corr[col1][col2] = None
                continue
            n = len(pairs)
            mean1 = sum(p[0] for p in pairs) / n
            mean2 = sum(p[1] for p in pairs) / n
            cov = sum((p[0] - mean1) * (p[1] - mean2) for p in pairs) / (n - 1)
            var1 = sum((p[0] - mean1) ** 2 for p in pairs) / (n - 1)
            var2 = sum((p[1] - mean2) ** 2 for p in pairs) / (n - 1)
            denom = math.sqrt(var1) * math.sqrt(var2)
            corr[col1][col2] = round(cov / denom, 4) if denom != 0 else 0
    return corr


def detect_missing_values(data):
    if not data:
        return {}
    columns = list(data[0].keys())
    missing = {}
    for col in columns:
        count = sum(1 for row in data if not row.get(col, "").strip())
        missing[col] = {
            "count": count,
            "percentage": round(count / len(data) * 100, 2),
        }
    return missing


def detect_outliers_iqr(data, column):
    values = []
    for row in data:
        v = try_parse_numeric(row.get(column))
        if v is not None:
            values.append(v)
    if len(values) < 4:
        return []
    values.sort()
    n = len(values)
    q1 = values[n // 4]
    q3 = values[(3 * n) // 4]
    iqr = q3 - q1
    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr
    outliers = [v for v in values if v < lower or v > upper]
    return {"q1": q1, "q3": q3, "iqr": iqr, "lower_bound": lower, "upper_bound": upper, "outlier_count": len(outliers), "outlier_pct": round(len(outliers) / len(values) * 100, 2)}


def analyze_dtypes(data):
    if not data:
        return {}
    columns = list(data[0].keys())
    result = {}
    for col in columns:
        guessed_type = "unknown"
        numeric_count = 0
        total = len(data)
        for row in data:
            val = row.get(col, "").strip()
            if try_parse_numeric(val) is not None:
                numeric_count += 1
        numeric_ratio = numeric_count / total if total > 0 else 0
        if numeric_ratio > 0.95:
            guessed_type = "numeric"
        elif numeric_ratio > 0.5:
            guessed_type = "mixed"
        else:
            guessed_type = "categorical"
        unique_vals = set(row.get(col, "").strip() for row in data)
        result[col] = {
            "dtype": guessed_type,
            "unique_count": len(unique_vals),
            "numeric_ratio": round(numeric_ratio, 4),
            "sample_values": list(unique_vals)[:5],
        }
    return result


def compute_class_distribution(data, target_col):
    distribution = {}
    for row in data:
        val = row.get(target_col, "unknown").strip()
        distribution[val] = distribution.get(val, 0) + 1
    return distribution


def convert_to_float_safe(value):
    if value is None:
        return None
    try:
        return float(value)
    except (ValueError, TypeError):
        return None
