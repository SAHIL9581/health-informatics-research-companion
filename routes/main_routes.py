import logging
from flask import Blueprint, render_template, jsonify

main_bp = Blueprint("main", __name__)
logger = logging.getLogger(__name__)


@main_bp.route("/")
def index():
    return render_template("index.html")


@main_bp.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


@main_bp.route("/papers")
def papers():
    return render_template("papers.html")


@main_bp.route("/papers/<int:paper_id>")
def paper_detail(paper_id):
    return render_template("paper_detail.html", paper_id=paper_id)


@main_bp.route("/insights")
def insights():
    return render_template("insights.html")


@main_bp.route("/capstone")
def capstone():
    return render_template("capstone.html")


@main_bp.route("/datasets")
def datasets():
    return render_template("datasets.html")


@main_bp.route("/ml")
def ml_experiments():
    return render_template("ml_experiments.html")


@main_bp.route("/explainability")
def explainability():
    return render_template("explainability.html")


@main_bp.route("/future")
def future_directions():
    return render_template("future_directions.html")


@main_bp.app_errorhandler(404)
def not_found(error):
    return render_template("base.html", content="<h1>404 - Page Not Found</h1><p>The requested page does not exist.</p>"), 404


@main_bp.app_errorhandler(500)
def server_error(error):
    logger.error("Internal server error: %s", error)
    return render_template("base.html", content="<h1>500 - Server Error</h1><p>An unexpected error occurred. Please try again.</p>"), 500
