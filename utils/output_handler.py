"""
Output handling utilities for saving tickets and logs
"""
import pandas as pd
from pathlib import Path
import logging
from typing import List, Dict, Any
from datetime import datetime
import json

logger = logging.getLogger(__name__)


def save_ticket(ticket: Dict[str, Any], output_file: Path):
    """Save a ticket to CSV file"""
    try:
        # Convert ticket to DataFrame row
        ticket_row = {
            "ticket_id": ticket.get("ticket_id", ""),
            "title": ticket.get("title", ""),
            "priority": ticket.get("priority", ""),
            "category": ticket.get("category", ""),
            "description": ticket.get("description", ""),
            "technical_details": ticket.get("technical_details", ""),
            "impact": ticket.get("impact", ""),
            "source_id": ticket.get("source_id", ""),
            "source_type": ticket.get("source_type", ""),
            "created_at": datetime.now().isoformat(),
            "quality_score": ticket.get("quality_score", ""),
            "status": ticket.get("status", "Generated")
        }
        
        # Append to CSV
        df = pd.DataFrame([ticket_row])
        
        if output_file.exists():
            df.to_csv(output_file, mode='a', header=False, index=False)
        else:
            df.to_csv(output_file, mode='w', header=True, index=False)
            
        logger.info(f"Saved ticket {ticket.get('ticket_id')} to {output_file}")
    except Exception as e:
        logger.error(f"Error saving ticket: {e}")
        raise


def save_processing_log(log_entry: Dict[str, Any], output_file: Path):
    """Save a processing log entry to CSV file"""
    try:
        log_row = {
            "timestamp": datetime.now().isoformat(),
            "source_id": log_entry.get("source_id", ""),
            "source_type": log_entry.get("source_type", ""),
            "category": log_entry.get("category", ""),
            "priority": log_entry.get("priority", ""),
            "ticket_id": log_entry.get("ticket_id", ""),
            "processing_time": log_entry.get("processing_time", ""),
            "status": log_entry.get("status", ""),
            "errors": log_entry.get("errors", ""),
            "agent_interactions": json.dumps(log_entry.get("agent_interactions", []))
        }
        
        df = pd.DataFrame([log_row])
        
        if output_file.exists():
            df.to_csv(output_file, mode='a', header=False, index=False)
        else:
            df.to_csv(output_file, mode='w', header=True, index=False)
            
    except Exception as e:
        logger.error(f"Error saving processing log: {e}")
        raise


def save_metrics(metrics: Dict[str, Any], output_file: Path):
    """Save metrics to CSV file"""
    try:
        metrics_row = {
            "timestamp": datetime.now().isoformat(),
            "total_processed": metrics.get("total_processed", 0),
            "total_tickets": metrics.get("total_tickets", 0),
            "category_distribution": json.dumps(metrics.get("category_distribution", {})),
            "priority_distribution": json.dumps(metrics.get("priority_distribution", {})),
            "average_quality_score": metrics.get("average_quality_score", 0),
            "processing_time": metrics.get("processing_time", 0),
            "accuracy": metrics.get("accuracy", 0)
        }
        
        df = pd.DataFrame([metrics_row])
        
        if output_file.exists():
            df.to_csv(output_file, mode='a', header=False, index=False)
        else:
            df.to_csv(output_file, mode='w', header=True, index=False)
            
        logger.info(f"Saved metrics to {output_file}")
    except Exception as e:
        logger.error(f"Error saving metrics: {e}")
        raise


def load_tickets(output_file: Path) -> pd.DataFrame:
    """Load all tickets from CSV file"""
    try:
        if output_file.exists():
            return pd.read_csv(output_file)
        else:
            return pd.DataFrame()
    except Exception as e:
        logger.error(f"Error loading tickets: {e}")
        return pd.DataFrame()


def load_processing_logs(output_file: Path) -> pd.DataFrame:
    """Load processing logs from CSV file"""
    try:
        if output_file.exists():
            return pd.read_csv(output_file)
        else:
            return pd.DataFrame()
    except Exception as e:
        logger.error(f"Error loading processing logs: {e}")
        return pd.DataFrame()