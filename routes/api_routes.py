import logging
from flask import Blueprint, jsonify, request, current_app

from services.paper_service import PaperService
from services.insight_service import InsightService

api_bp = Blueprint("api", __name__, url_prefix="/api")
logger = logging.getLogger(__name__)


def get_paper_service():
    return PaperService(current_app.config["PAPERS_PATH"])


def get_insight_service():
    return InsightService(current_app.config["PAPERS_PATH"])


@api_bp.route("/papers", methods=["GET"])
def api_papers():
    try:
        service = get_paper_service()
        query = request.args.get("query", "").strip() or None
        domain = request.args.get("domain", "").strip() or None
        ai_method = request.args.get("ai_method", "").strip() or None
        year_range = request.args.get("year_range", "").strip() or None
        sort_by = request.args.get("sort_by", "year")
        sort_order = request.args.get("sort_order", "desc")
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 10, type=int)
        result = service.search(
            query=query,
            domain=domain,
            year_range=year_range,
            ai_method=ai_method,
            sort_by=sort_by,
            sort_order=sort_order,
            page=page,
            per_page=per_page,
        )
        return jsonify({"success": True, "data": result})
    except Exception as e:
        logger.error("API /api/papers error: %s", e)
        return jsonify({"success": False, "error": str(e)}), 500


@api_bp.route("/papers/<int:paper_id>", methods=["GET"])
def api_paper_detail(paper_id):
    try:
        service = get_paper_service()
        paper = service.get_by_id(paper_id)
        if paper is None:
            return jsonify({"success": False, "error": "Paper not found"}), 404
        return jsonify({"success": True, "data": paper})
    except Exception as e:
        logger.error("API /api/papers/%d error: %s", paper_id, e)
        return jsonify({"success": False, "error": str(e)}), 500


@api_bp.route("/papers/statistics", methods=["GET"])
def api_paper_statistics():
    try:
        service = get_paper_service()
        stats = service.get_statistics()
        return jsonify({"success": True, "data": stats})
    except Exception as e:
        logger.error("API /api/papers/statistics error: %s", e)
        return jsonify({"success": False, "error": str(e)}), 500


@api_bp.route("/insights", methods=["GET"])
def api_insights():
    try:
        service = get_insight_service()
        insight_type = request.args.get("type", "summary")
        if insight_type == "trends":
            data = service.get_trend_analysis()
        elif insight_type == "domains":
            data = service.get_domain_analysis()
        elif insight_type == "methods":
            data = service.get_method_analysis()
        elif insight_type == "challenges":
            data = service.get_challenge_analysis()
        elif insight_type == "future":
            data = service.get_future_direction_analysis()
        else:
            data = service.get_summary_statistics()
        return jsonify({"success": True, "data": data})
    except Exception as e:
        logger.error("API /api/insights error: %s", e)
        return jsonify({"success": False, "error": str(e)}), 500


@api_bp.route("/capstone", methods=["GET"])
def api_capstone():
    try:
        path = current_app.config.get("CAPSTONE_SUMMARY_PATH")
        from utils.file_utils import safe_read_json
        data = safe_read_json(path)
        return jsonify({"success": True, "data": data})
    except Exception as e:
        logger.error("API /api/capstone error: %s", e)
        return jsonify({"success": False, "error": str(e)}), 500


@api_bp.route("/ml-results", methods=["POST"])
def api_ml_results():
    try:
        from services.ml_service import MLService
        ds = current_app.config["DATASET_SERVICE"]
        if not ds.has_data():
            return jsonify({"success": False, "error": "No dataset loaded. Upload or load sample dataset first."}), 400
        data = ds.get_current_data()
        body = request.get_json(silent=True) or {}
        model_name = body.get("model", "Logistic Regression")
        test_size = body.get("test_size", 0.2)
        ml_service = MLService()
        result = ml_service.run_experiment(
            data,
            model_name=model_name,
            target_col="outcome",
            test_size=test_size,
            random_state=42,
        )
        return jsonify({"success": True, "data": result})
    except Exception as e:
        logger.error("API /api/ml-results error: %s", e)
        return jsonify({"success": False, "error": str(e)}), 500


@api_bp.route("/ml-compare", methods=["POST"])
def api_ml_compare():
    try:
        from services.ml_service import MLService
        ds = current_app.config["DATASET_SERVICE"]
        if not ds.has_data():
            return jsonify({"success": False, "error": "No dataset loaded."}), 400
        data = ds.get_current_data()
        body = request.get_json(silent=True) or {}
        test_size = body.get("test_size", 0.2)
        ml_service = MLService()
        results = ml_service.run_all_models(data, test_size=test_size, random_state=42)
        return jsonify({"success": True, "data": results})
    except Exception as e:
        logger.error("API /api/ml-compare error: %s", e)
        return jsonify({"success": False, "error": str(e)}), 500
