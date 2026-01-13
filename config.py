"""
Configuration file for the Intelligent User Feedback Analysis System
"""
import os
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"
LOGS_DIR = BASE_DIR / "logs"

# Create directories if they don't exist
OUTPUT_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)

# Input files
APP_STORE_REVIEWS_CSV = DATA_DIR / "app_store_reviews.csv"
SUPPORT_EMAILS_CSV = DATA_DIR / "support_emails.csv"
EXPECTED_CLASSIFICATIONS_CSV = DATA_DIR / "expected_classifications.csv"

# Output files
GENERATED_TICKETS_CSV = OUTPUT_DIR / "generated_tickets.csv"
PROCESSING_LOG_CSV = OUTPUT_DIR / "processing_log.csv"
METRICS_CSV = OUTPUT_DIR / "metrics.csv"

# Classification categories
CATEGORIES = ["Bug", "Feature Request", "Praise", "Complaint", "Spam"]

# Priority levels
PRIORITIES = ["Critical", "High", "Medium", "Low"]

# Classification thresholds (confidence scores)
CLASSIFICATION_THRESHOLD = 0.7
PRIORITY_THRESHOLD = 0.6

# Agent configuration
MAX_ITERATIONS = 3
VERBOSE = True

# LLM Configuration
# Options: "gpt-4", "gpt-4-turbo-preview", "gpt-3.5-turbo"
# Note: gpt-3.5-turbo is faster and cheaper but less accurate
LLM_MODEL = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
TEMPERATURE = 0.3

# Streamlit configuration
STREAMLIT_PORT = 8501
STREAMLIT_HOST = "localhost"