"""
Logging configuration
"""
import logging
from pathlib import Path
import config

def setup_logging():
    """Setup logging configuration"""
    log_file = config.LOGS_DIR / "feedback_analysis.log"
    
    # Create logs directory if it doesn't exist
    config.LOGS_DIR.mkdir(exist_ok=True)
    
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )
    
    logger = logging.getLogger(__name__)
    logger.info("Logging configured")
    return logger