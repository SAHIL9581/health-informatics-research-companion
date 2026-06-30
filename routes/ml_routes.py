import logging
from flask import Blueprint, jsonify, request, current_app

from services.ml_service import MLService

ml_bp = Blueprint("ml", __name__, url_prefix="/ml")
logger = logging.getLogger(__name__)


@ml_bp.route("/models", methods=["GET"])
def available_models():
    try:
        svc = MLService()
        return jsonify({"success": True, "data": {"models": svc.get_available_models()}})
    except Exception as e:
        logger.error("Models list error: %s", e)
        return jsonify({"success": False, "error": str(e)}), 500


@ml_bp.route("/train", methods=["POST"])
def train():
    try:
        ds = current_app.config["DATASET_SERVICE"]
        if not ds.has_data():
            return jsonify({"success": False, "error": "No dataset loaded. Upload or load sample dataset first."}), 400
        data = ds.get_current_data()
        body = request.get_json(silent=True) or {}
        model_name = body.get("model", "Logistic Regression")
        test_size = body.get("test_size", 0.2)
        ml_svc = MLService()
        result = ml_svc.run_experiment(
            data,
            model_name=model_name,
            target_col="outcome",
            test_size=float(test_size),
            random_state=42,
        )
        return jsonify({"success": True, "data": result})
    except ValueError as e:
        return jsonify({"success": False, "error": str(e)}), 400
    except Exception as e:
        logger.error("Train error: %s", e)
        return jsonify({"success": False, "error": str(e)}), 500


@ml_bp.route("/compare", methods=["POST"])
def compare():
    try:
        ds = current_app.config["DATASET_SERVICE"]
        if not ds.has_data():
            return jsonify({"success": False, "error": "No dataset loaded."}), 400
        data = ds.get_current_data()
        body = request.get_json(silent=True) or {}
        test_size = body.get("test_size", 0.2)
        ml_svc = MLService()
        results = ml_svc.run_all_models(
            data,
            target_col="outcome",
            test_size=float(test_size),
            random_state=42,
        )
        return jsonify({"success": True, "data": results})
    except Exception as e:
        logger.error("Compare error: %s", e)
        return jsonify({"success": False, "error": str(e)}), 500
