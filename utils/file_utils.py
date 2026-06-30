import json
import os
import csv
import logging
from io import StringIO

logger = logging.getLogger(__name__)

ALLOWED_EXTENSIONS = {"csv"}
ALLOWED_MIMETYPES = {"text/csv", "application/vnd.ms-excel"}


def safe_read_json(path):
    if not os.path.exists(path):
        logger.error("File not found: %s", path)
        raise FileNotFoundError(f"File not found: {path}")
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        logger.error("Invalid JSON in file %s: %s", path, e)
        raise ValueError(f"Invalid JSON in file: {path}") from e


def safe_read_csv(path, max_rows=None):
    if not os.path.exists(path):
        logger.error("File not found: %s", path)
        raise FileNotFoundError(f"File not found: {path}")
    try:
        rows = []
        with open(path, "r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            if reader.fieldnames is None:
                raise ValueError("CSV file is empty or has no headers")
            for i, row in enumerate(reader):
                if max_rows is not None and i >= max_rows:
                    break
                rows.append(row)
        if not rows:
            raise ValueError("CSV file contains no data rows")
        return rows
    except csv.Error as e:
        logger.error("CSV parse error in %s: %s", path, e)
        raise ValueError(f"Invalid CSV in file: {path}") from e


def allowed_file(filename):
    if "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[1].lower()
    return ext in ALLOWED_EXTENSIONS


def validate_mimetype(content_type):
    return content_type in ALLOWED_MIMETYPES


def parse_csv_from_text(text):
    try:
        f = StringIO(text)
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            raise ValueError("Empty CSV content")
        rows = []
        for row in reader:
            rows.append(row)
        return rows
    except csv.Error as e:
        logger.error("CSV parse error: %s", e)
        raise ValueError("Invalid CSV content") from e


def rows_to_html_table(rows, max_rows=50):
    if not rows:
        return "<p>No data available.</p>"
    headers = list(rows[0].keys())
    html = ['<div class="table-container"><table class="data-table"><thead><tr>']
    for h in headers:
        html.append(f"<th>{h}</th>")
    html.append("</tr></thead><tbody>")
    for row in rows[:max_rows]:
        html.append("<tr>")
        for h in headers:
            html.append(f"<td>{row.get(h, '')}</td>")
        html.append("</tr>")
    html.append("</tbody></table></div>")
    if len(rows) > max_rows:
        html.append(f'<p class="table-note">Showing {max_rows} of {len(rows)} rows</p>')
    return "".join(html)


def estimate_file_size(path):
    try:
        size = os.path.getsize(path)
        if size < 1024:
            return f"{size} B"
        elif size < 1024 * 1024:
            return f"{size / 1024:.1f} KB"
        else:
            return f"{size / (1024 * 1024):.1f} MB"
    except OSError:
        return "Unknown"
