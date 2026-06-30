import logging
from flask import Blueprint, jsonify, request, current_app

from utils.file_utils import allowed_file

dataset_bp = Blueprint("dataset", __name__, url_prefix="/dataset")
logger = logging.getLogger(__name__)


def get_ds():
    return current_app.config["DATASET_SERVICE"]


@dataset_bp.route("/load-sample", methods=["POST"])
def load_sample():
    try:
        service = get_ds()
        result = service.load_sample(current_app.config["SAMPLE_HEALTHCARE_PATH"])
        return jsonify({"success": True, "data": result})
    except Exception as e:
        logger.error("Load sample error: %s", e)
        return jsonify({"success": False, "error": str(e)}), 500


@dataset_bp.route("/upload", methods=["POST"])
def upload():
    try:
        if "file" not in request.files:
            return jsonify({"success": False, "error": "No file provided"}), 400
        file = request.files["file"]
        if not file or not file.filename:
            return jsonify({"success": False, "error": "No file selected"}), 400
        if not allowed_file(file.filename):
            return jsonify({"success": False, "error": "CSV files only"}), 400
        service = get_ds()
        result = service.upload_file(file)
        return jsonify({"success": True, "data": result})
    except Exception as e:
        logger.error("Upload error: %s", e)
        return jsonify({"success": False, "error": str(e)}), 500


@dataset_bp.route("/profile", methods=["GET"])
def profile():
    try:
        service = get_ds()
        if not service.has_data():
            return jsonify({"success": False, "error": "No dataset loaded"}), 400
        result = service.get_profile()
        return jsonify({"success": True, "data": result})
    except Exception as e:
        logger.error("Profile error: %s", e)
        return jsonify({"success": False, "error": str(e)}), 500


@dataset_bp.route("/preview", methods=["GET"])
def preview():
    try:
        service = get_ds()
        if not service.has_data():
            return jsonify({"success": False, "error": "No dataset loaded"}), 400
        max_rows = request.args.get("rows", 10, type=int)
        max_rows = min(max_rows, 100)
        result = service.get_preview(max_rows)
        headers = service.get_headers()
        return jsonify({"success": True, "data": {"headers": headers, "rows": result}})
    except Exception as e:
        logger.error("Preview error: %s", e)
        return jsonify({"success": False, "error": str(e)}), 500


@dataset_bp.route("/preprocess", methods=["POST"])
def preprocess():
    try:
        service = get_ds()
        if not service.has_data():
            return jsonify({"success": False, "error": "No dataset loaded"}), 400
        body = request.get_json(silent=True) or {}
        operations = body.get("operations", [])
        if not operations:
            return jsonify({"success": False, "error": "No preprocessing operations specified"}), 400
        result = service.preprocess(operations)
        return jsonify({"success": True, "data": result})
    except Exception as e:
        logger.error("Preprocess error: %s", e)
        return jsonify({"success": False, "error": str(e)}), 500


@dataset_bp.route("/validate-ml", methods=["GET"])
def validate_ml():
    try:
        service = get_ds()
        result = service.validate_for_ml()
        return jsonify({"success": True, "data": result})
    except Exception as e:
        logger.error("Validate ML error: %s", e)
        return jsonify({"success": False, "error": str(e)}), 500


@dataset_bp.route("/status", methods=["GET"])
def status():
    try:
        service = get_ds()
        return jsonify({
            "success": True,
            "data": {
                "loaded": service.has_data(),
                "filename": service._current_filename if service.has_data() else None,
                "rows": len(service.get_current_data()) if service.has_data() else 0,
                "columns": len(service.get_headers()) if service.has_data() else 0,
            }
        })
    except Exception as e:
        logger.error("Status error: %s", e)
        return jsonify({"success": False, "error": str(e)}), 500
