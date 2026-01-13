"""
Main entry point for the User Feedback Analysis System
Can be run from command line or used as a module
"""
import argparse
import sys
from pathlib import Path

from processing_pipeline import FeedbackProcessingPipeline
from utils import (
    load_app_store_reviews,
    load_support_emails,
    prepare_feedback_record,
    setup_logging
)
import config

# Setup logging
logger = setup_logging()


def process_feedback_cli(process_reviews=True, process_emails=True):
    """Process feedback from command line"""
    try:
        logger.info("Starting feedback processing pipeline...")
        
        # Initialize pipeline
        pipeline = FeedbackProcessingPipeline()
        
        # Load data
        feedback_records = []
        
        if process_reviews:
            logger.info("Loading app store reviews...")
            reviews = load_app_store_reviews(config.APP_STORE_REVIEWS_CSV)
            for review in reviews:
                feedback_records.append(prepare_feedback_record(review, "review"))
            logger.info(f"Loaded {len(reviews)} app store reviews")
        
        if process_emails:
            logger.info("Loading support emails...")
            emails = load_support_emails(config.SUPPORT_EMAILS_CSV)
            for email in emails:
                feedback_records.append(prepare_feedback_record(email, "email"))
            logger.info(f"Loaded {len(emails)} support emails")
        
        # Process feedback
        logger.info(f"Processing {len(feedback_records)} feedback records...")
        tickets = pipeline.process_all_feedback(feedback_records)
        
        # Save metrics
        pipeline.save_metrics()
        
        logger.info(f"Processing complete! Generated {len(tickets)} tickets.")
        logger.info(f"Tickets saved to: {config.GENERATED_TICKETS_CSV}")
        logger.info(f"Logs saved to: {config.PROCESSING_LOG_CSV}")
        logger.info(f"Metrics saved to: {config.METRICS_CSV}")
        
        return tickets
        
    except Exception as e:
        logger.error(f"Error in processing pipeline: {e}")
        raise


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Intelligent User Feedback Analysis System"
    )
    parser.add_argument(
        "--reviews-only",
        action="store_true",
        help="Process only app store reviews"
    )
    parser.add_argument(
        "--emails-only",
        action="store_true",
        help="Process only support emails"
    )
    parser.add_argument(
        "--ui",
        action="store_true",
        help="Launch Streamlit UI"
    )
    
    args = parser.parse_args()
    
    # Launch UI if requested
    if args.ui:
        import subprocess
        logger.info("Launching Streamlit UI...")
        subprocess.run(["streamlit", "run", "streamlit_app.py"])
        return
    
    # Determine what to process
    process_reviews = not args.emails_only
    process_emails = not args.reviews_only
    
    # Process feedback
    try:
        process_feedback_cli(process_reviews, process_emails)
        print("\n✅ Processing completed successfully!")
        print(f"📊 Check output files in: {config.OUTPUT_DIR}")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()