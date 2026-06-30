import os
import csv
import logging
from io import StringIO

from utils.file_utils import allowed_file, parse_csv_from_text
from utils.data_utils import (
    compute_descriptive_stats,
    compute_correlation_matrix,
    detect_missing_values,
    detect_outliers_iqr,
    analyze_dtypes,
    compute_class_distribution,
    try_parse_numeric,
)
from utils.validators import validate_csv_columns

logger = logging.getLogger(__name__)


class DatasetService:
    def __init__(self, upload_dir):
        self.upload_dir = upload_dir
        self._current_data = None
        self._current_filename = None
        self._current_headers = None

    def load_sample(self, sample_path):
        try:
            with open(sample_path, "r", encoding="utf-8-sig") as f:
                text = f.read()
            self._current_data = parse_csv_from_text(text)
            self._current_filename = "sample_healthcare.csv"
            self._current_headers = list(self._current_data[0].keys()) if self._current_data else []
            return {"success": True, "filename": self._current_filename, "rows": len(self._current_data), "columns": self._current_headers}
        except Exception as e:
            logger.error("Failed to load sample dataset: %s", e)
            raise

    def upload_file(self, file_storage):
        if not file_storage or not file_storage.filename:
            raise ValueError("No file provided")
        if not allowed_file(file_storage.filename):
            raise ValueError(f"File type not allowed. Allowed: {', '.join(['csv'])}")
        try:
            text = file_storage.read().decode("utf-8-sig")
            self._current_data = parse_csv_from_text(text)
            self._current_filename = file_storage.filename
            self._current_headers = list(self._current_data[0].keys()) if self._current_data else []
            save_path = os.path.join(self.upload_dir, file_storage.filename)
            with open(save_path, "w", newline="", encoding="utf-8") as f:
                f.write(text)
            return {"success": True, "filename": self._current_filename, "rows": len(self._current_data), "columns": self._current_headers}
        except Exception as e:
            logger.error("Upload failed: %s", e)
            raise

    def get_profile(self):
        if not self._current_data:
            raise ValueError("No dataset loaded")
        rows = self._current_data
        headers = self._current_headers
        numeric_cols = []
        categorical_cols = []
        for h in headers:
            numeric_count = sum(1 for r in rows if try_parse_numeric(r.get(h)) is not None)
            if numeric_count / len(rows) > 0.95:
                numeric_cols.append(h)
            else:
                categorical_cols.append(h)
        desc_stats = compute_descriptive_stats(rows, numeric_cols)
        dtypes = analyze_dtypes(rows)
        missing = detect_missing_values(rows)
        correlations = compute_correlation_matrix(rows, numeric_cols)
        outliers = {}
        for col in numeric_cols:
            outliers[col] = detect_outliers_iqr(rows, col)
        class_dist = {}
        if "outcome" in headers:
            class_dist = compute_class_distribution(rows, "outcome")
        return {
            "filename": self._current_filename,
            "rows": len(rows),
            "columns": len(headers),
            "column_names": headers,
            "numeric_columns": numeric_cols,
            "categorical_columns": categorical_cols,
            "descriptive_stats": desc_stats,
            "dtypes": dtypes,
            "missing_values": missing,
            "correlation_matrix": correlations,
            "outliers": outliers,
            "class_distribution": class_dist,
        }

    def get_preview(self, max_rows=10):
        if not self._current_data:
            raise ValueError("No dataset loaded")
        return self._current_data[:max_rows]

    def has_data(self):
        return self._current_data is not None

    def get_current_data(self):
        return self._current_data

    def get_headers(self):
        return self._current_headers

    def preprocess(self, operations):
        if not self._current_data:
            raise ValueError("No dataset loaded")
        import copy
        data = copy.deepcopy(self._current_data)
        headers = self._current_headers
        if not headers:
            return []
        report = []
        result_headers = list(headers)
        for op in operations:
            op_type = op.get("type", "")
            column = op.get("column", "")
            if op_type == "drop_missing":
                before = len(data)
                data = [row for row in data if row.get(column, "").strip()]
                after = len(data)
                report.append(f"Dropped {before - after} rows with missing values in '{column}'")
            elif op_type == "fill_mean":
                values = []
                for row in data:
                    v = try_parse_numeric(row.get(column))
                    if v is not None:
                        values.append(v)
                if values:
                    mean_val = round(sum(values) / len(values), 2)
                    for row in data:
                        if not row.get(column, "").strip():
                            row[column] = str(mean_val)
                    report.append(f"Filled missing '{column}' with mean: {mean_val}")
            elif op_type == "fill_median":
                values = []
                for row in data:
                    v = try_parse_numeric(row.get(column))
                    if v is not None:
                        values.append(v)
                if values:
                    values.sort()
                    median_val = values[len(values) // 2]
                    for row in data:
                        if not row.get(column, "").strip():
                            row[column] = str(median_val)
                    report.append(f"Filled missing '{column}' with median: {median_val}")
            elif op_type == "fill_zero":
                for row in data:
                    if not row.get(column, "").strip():
                        row[column] = "0"
                report.append(f"Filled missing '{column}' with 0")
            elif op_type == "normalize":
                values = []
                for row in data:
                    v = try_parse_numeric(row.get(column))
                    if v is not None:
                        values.append(v)
                if values:
                    min_v = min(values)
                    max_v = max(values)
                    range_v = max_v - min_v if max_v != min_v else 1
                    for row in data:
                        v = try_parse_numeric(row.get(column))
                        if v is not None:
                            normalized = (v - min_v) / range_v
                            row[column] = str(round(normalized, 4))
                    report.append(f"Min-max normalized '{column}' (range: {min_v}-{max_v})")
            elif op_type == "standardize":
                values = []
                for row in data:
                    v = try_parse_numeric(row.get(column))
                    if v is not None:
                        values.append(v)
                if values:
                    mean_v = sum(values) / len(values)
                    var_v = sum((x - mean_v) ** 2 for x in values) / len(values)
                    std_v = var_v ** 0.5 if var_v > 0 else 1
                    for row in data:
                        v = try_parse_numeric(row.get(column))
                        if v is not None:
                            standardized = (v - mean_v) / std_v
                            row[column] = str(round(standardized, 4))
                    report.append(f"Standardized '{column}' (mean: {round(mean_v, 2)}, std: {round(std_v, 2)})")
            elif op_type == "encode":
                categories = {}
                for row in data:
                    val = row.get(column, "").strip()
                    if val and val not in categories:
                        categories[val] = len(categories)
                label_col = f"{column}_encoded"
                if label_col not in result_headers:
                    result_headers.append(label_col)
                for row in data:
                    val = row.get(column, "").strip()
                    row[label_col] = str(categories.get(val, -1))
                report.append(f"Label encoded '{column}' -> '{label_col}' ({len(categories)} categories)")
            elif op_type == "drop_column":
                if column in result_headers:
                    result_headers.remove(column)
                    report.append(f"Dropped column '{column}'")
        return {"data": data[:50], "headers": result_headers, "report": report, "total_rows": len(data)}

    def validate_for_ml(self):
        if not self._current_data:
            return {"valid": False, "message": "No dataset loaded"}
        headers = self._current_headers
        valid, missing = validate_csv_columns(headers)
        if not valid:
            return {"valid": False, "message": f"Missing required columns for ML: {', '.join(missing)}"}
        return {"valid": True, "message": "Dataset is valid for ML experiments"}
