import os

basedir = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "hirc-secret-key-change-in-production")
    DEBUG = os.environ.get("FLASK_DEBUG", "True").lower() in ("true", "1", "yes")

    DATA_DIR = os.path.join(basedir, "data")
    UPLOAD_DIR = os.path.join(basedir, "uploads")
    LOG_DIR = os.path.join(basedir, "logs")

    PAPERS_PATH = os.path.join(DATA_DIR, "papers.json")
    SAMPLE_HEALTHCARE_PATH = os.path.join(DATA_DIR, "sample_healthcare.csv")
    CAPSTONE_SUMMARY_PATH = os.path.join(DATA_DIR, "capstone_summary.json")

    MAX_CONTENT_LENGTH = 16 * 1024 * 1024
    ALLOWED_EXTENSIONS = {"csv"}
    UPLOAD_ALLOWED_MIMETYPES = {"text/csv", "application/vnd.ms-excel"}

    TRAIN_TEST_SPLIT_RATIO = 0.2
    RANDOM_STATE = 42

    LOG_FILE = os.path.join(LOG_DIR, "app.log")
    LOG_FORMAT = "%(asctime)s [%(levelname)s] %(name)s - %(message)s"
    LOG_MAX_BYTES = 5 * 1024 * 1024
    LOG_BACKUP_COUNT = 3

    DEBUG_TB_ENABLED = False
    DEBUG_TB_INTERCEPT_REDIRECTS = False
