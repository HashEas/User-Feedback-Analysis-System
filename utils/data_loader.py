"""
Data loading utilities for CSV files
"""
import pandas as pd
from pathlib import Path
import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)


def load_app_store_reviews(file_path: Path) -> List[Dict[str, Any]]:
    """Load app store reviews from CSV file"""
    try:
        df = pd.read_csv(file_path)
        records = df.to_dict('records')
        logger.info(f"Loaded {len(records)} app store reviews from {file_path}")
        return records
    except Exception as e:
        logger.error(f"Error loading app store reviews: {e}")
        raise


def load_support_emails(file_path: Path) -> List[Dict[str, Any]]:
    """Load support emails from CSV file"""
    try:
        df = pd.read_csv(file_path)
        records = df.to_dict('records')
        logger.info(f"Loaded {len(records)} support emails from {file_path}")
        return records
    except Exception as e:
        logger.error(f"Error loading support emails: {e}")
        raise


def load_expected_classifications(file_path: Path) -> Dict[str, Dict[str, Any]]:
    """Load expected classifications for validation"""
    try:
        df = pd.read_csv(file_path)
        # Create a dictionary keyed by source_id for easy lookup
        expected = {}
        for _, row in df.iterrows():
            expected[row['source_id']] = row.to_dict()
        logger.info(f"Loaded {len(expected)} expected classifications from {file_path}")
        return expected
    except Exception as e:
        logger.error(f"Error loading expected classifications: {e}")
        raise


def prepare_feedback_record(record: Dict[str, Any], source_type: str) -> Dict[str, Any]:
    """Prepare a feedback record for processing"""
    if source_type == "review":
        return {
            "source_id": record.get("review_id", ""),
            "source_type": "review",
            "feedback_text": record.get("review_text", ""),
            "platform": record.get("platform", ""),
            "rating": record.get("rating", ""),
            "app_version": record.get("app_version", ""),
            "user_name": record.get("user_name", ""),
            "date": record.get("date", ""),
            "metadata": {
                "platform": record.get("platform", ""),
                "rating": record.get("rating", ""),
                "app_version": record.get("app_version", ""),
                "user_name": record.get("user_name", ""),
                "date": record.get("date", "")
            }
        }
    elif source_type == "email":
        return {
            "source_id": record.get("email_id", ""),
            "source_type": "email",
            "feedback_text": f"{record.get('subject', '')} {record.get('body', '')}",
            "subject": record.get("subject", ""),
            "body": record.get("body", ""),
            "sender_email": record.get("sender_email", ""),
            "timestamp": record.get("timestamp", ""),
            "priority": record.get("priority", ""),
            "metadata": {
                "subject": record.get("subject", ""),
                "sender_email": record.get("sender_email", ""),
                "timestamp": record.get("timestamp", ""),
                "priority": record.get("priority", "")
            }
        }
    else:
        raise ValueError(f"Unknown source type: {source_type}")