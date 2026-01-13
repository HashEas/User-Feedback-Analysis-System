"""
Test script to verify all imports work correctly with Python 3.13.11
"""
import sys

def test_imports():
    """Test all critical imports"""
    print("Testing imports for Python 3.13.11 compatibility...")
    print(f"Python version: {sys.version}\n")
    
    errors = []
    
    # Test standard library imports
    try:
        import json
        import time
        import logging
        from pathlib import Path
        from typing import Dict, List, Any, Optional, Union
        from datetime import datetime
        print("✅ Standard library imports: OK")
    except ImportError as e:
        errors.append(f"Standard library: {e}")
        print(f"❌ Standard library imports: {e}")
    
    # Test third-party imports
    try:
        import pandas as pd
        print("✅ pandas: OK")
    except ImportError as e:
        errors.append(f"pandas: {e}")
        print(f"❌ pandas: {e}")
    
    try:
        import streamlit as st
        print("✅ streamlit: OK")
    except ImportError as e:
        errors.append(f"streamlit: {e}")
        print(f"❌ streamlit: {e}")
    
    try:
        from crewai import Agent, Crew, Task
        print("✅ crewai: OK")
    except ImportError as e:
        errors.append(f"crewai: {e}")
        print(f"❌ crewai: {e}")
    
    try:
        from langchain_openai import ChatOpenAI
        print("✅ langchain_openai: OK")
    except ImportError as e:
        errors.append(f"langchain_openai: {e}")
        print(f"❌ langchain_openai: {e}")
    
    try:
        from dotenv import load_dotenv
        print("✅ python-dotenv: OK")
    except ImportError as e:
        errors.append(f"python-dotenv: {e}")
        print(f"❌ python-dotenv: {e}")
    
    # Test project imports
    try:
        import config
        print("✅ config: OK")
    except ImportError as e:
        errors.append(f"config: {e}")
        print(f"❌ config: {e}")
    
    try:
        from agents import (
            CSVReaderAgent,
            FeedbackClassifierAgent,
            BugAnalysisAgent,
            FeatureExtractorAgent,
            TicketCreatorAgent,
            QualityCriticAgent
        )
        print("✅ agents: OK")
    except ImportError as e:
        errors.append(f"agents: {e}")
        print(f"❌ agents: {e}")
    
    try:
        from utils import (
            load_app_store_reviews,
            load_support_emails,
            prepare_feedback_record,
            save_ticket,
            save_processing_log,
            save_metrics
        )
        print("✅ utils: OK")
    except ImportError as e:
        errors.append(f"utils: {e}")
        print(f"❌ utils: {e}")
    
    try:
        from processing_pipeline import FeedbackProcessingPipeline
        print("✅ processing_pipeline: OK")
    except ImportError as e:
        errors.append(f"processing_pipeline: {e}")
        print(f"❌ processing_pipeline: {e}")
    
    print("\n" + "="*60)
    if errors:
        print(f"❌ Found {len(errors)} import error(s):")
        for error in errors:
            print(f"   - {error}")
        return False
    else:
        print("✅ All imports successful!")
        return True

if __name__ == "__main__":
    success = test_imports()
    sys.exit(0 if success else 1)