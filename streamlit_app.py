"""
Streamlit UI for User Feedback Analysis System
"""
import streamlit as st
import pandas as pd
from pathlib import Path
import time
from datetime import datetime
import json

from processing_pipeline import FeedbackProcessingPipeline
from utils import (
    load_app_store_reviews,
    load_support_emails,
    prepare_feedback_record,
    load_tickets,
    load_processing_logs,
    load_expected_classifications
)
import config
from utils.logger_setup import setup_logging

# Setup logging
setup_logging()

# Page configuration
st.set_page_config(
    page_title="User Feedback Analysis System",
    page_icon="📊",
    layout="wide"
)

# Initialize session state
if "pipeline" not in st.session_state:
    st.session_state.pipeline = None
if "processing_status" not in st.session_state:
    st.session_state.processing_status = "idle"
if "tickets_df" not in st.session_state:
    st.session_state.tickets_df = pd.DataFrame()
if "logs_df" not in st.session_state:
    st.session_state.logs_df = pd.DataFrame()


def load_data():
    """Load all data files"""
    try:
        reviews = load_app_store_reviews(config.APP_STORE_REVIEWS_CSV)
        emails = load_support_emails(config.SUPPORT_EMAILS_CSV)
        expected = load_expected_classifications(config.EXPECTED_CLASSIFICATIONS_CSV)
        return reviews, emails, expected
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return [], [], {}


def main():
    st.title("📊 Intelligent User Feedback Analysis System")
    st.markdown("---")
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # Classification threshold
        classification_threshold = st.slider(
            "Classification Confidence Threshold",
            min_value=0.0,
            max_value=1.0,
            value=config.CLASSIFICATION_THRESHOLD,
            step=0.1
        )
        
        # Priority threshold
        priority_threshold = st.slider(
            "Priority Threshold",
            min_value=0.0,
            max_value=1.0,
            value=config.PRIORITY_THRESHOLD,
            step=0.1
        )
        
        # Processing options
        st.header("🔄 Processing")
        process_reviews = st.checkbox("Process App Store Reviews", value=True)
        process_emails = st.checkbox("Process Support Emails", value=True)
        
        if st.button("🚀 Start Processing", type="primary"):
            st.session_state.processing_status = "processing"
            st.rerun()
        
        if st.button("🔄 Refresh Data"):
            st.session_state.tickets_df = load_tickets(config.GENERATED_TICKETS_CSV)
            st.session_state.logs_df = load_processing_logs(config.PROCESSING_LOG_CSV)
            st.rerun()
    
    # Main content area
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📈 Dashboard",
        "🎫 Generated Tickets",
        "📝 Processing Logs",
        "📊 Analytics",
        "⚙️ Manual Override"
    ])
    
    # Dashboard Tab
    with tab1:
        st.header("Dashboard Overview")
        
        # Load existing tickets and logs
        if config.GENERATED_TICKETS_CSV.exists():
            st.session_state.tickets_df = load_tickets(config.GENERATED_TICKETS_CSV)
        if config.PROCESSING_LOG_CSV.exists():
            st.session_state.logs_df = load_processing_logs(config.PROCESSING_LOG_CSV)
        
        # Statistics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            total_tickets = len(st.session_state.tickets_df) if not st.session_state.tickets_df.empty else 0
            st.metric("Total Tickets", total_tickets)
        
        with col2:
            if not st.session_state.tickets_df.empty:
                avg_quality = st.session_state.tickets_df.get("quality_score", pd.Series([0])).mean()
                st.metric("Avg Quality Score", f"{avg_quality:.2f}" if avg_quality > 0 else "N/A")
            else:
                st.metric("Avg Quality Score", "N/A")
        
        with col3:
            if not st.session_state.tickets_df.empty:
                critical_count = len(st.session_state.tickets_df[st.session_state.tickets_df.get("priority", "") == "Critical"])
                st.metric("Critical Tickets", critical_count)
            else:
                st.metric("Critical Tickets", 0)
        
        with col4:
            total_processed = len(st.session_state.logs_df) if not st.session_state.logs_df.empty else 0
            st.metric("Total Processed", total_processed)
        
        # Processing status
        if st.session_state.processing_status == "processing":
            st.info("🔄 Processing feedback... Please wait.")
            
            # Initialize pipeline
            if st.session_state.pipeline is None:
                st.session_state.pipeline = FeedbackProcessingPipeline()
            
            # Load data
            reviews, emails, expected = load_data()
            
            # Prepare feedback records
            feedback_records = []
            if process_reviews:
                for review in reviews:
                    feedback_records.append(prepare_feedback_record(review, "review"))
            if process_emails:
                for email in emails:
                    feedback_records.append(prepare_feedback_record(email, "email"))
            
            # Process feedback
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            for i, record in enumerate(feedback_records):
                status_text.text(f"Processing {record['source_id']} ({i+1}/{len(feedback_records)})...")
                st.session_state.pipeline.process_feedback(record)
                progress_bar.progress((i + 1) / len(feedback_records))
            
            # Save metrics
            st.session_state.pipeline.save_metrics()
            
            # Update dataframes
            st.session_state.tickets_df = load_tickets(config.GENERATED_TICKETS_CSV)
            st.session_state.logs_df = load_processing_logs(config.PROCESSING_LOG_CSV)
            
            st.session_state.processing_status = "completed"
            st.success("✅ Processing completed!")
            st.rerun()
        
        # Category and Priority Distribution
        if not st.session_state.tickets_df.empty:
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("Category Distribution")
                if "category" in st.session_state.tickets_df.columns:
                    category_counts = st.session_state.tickets_df["category"].value_counts()
                    st.bar_chart(category_counts)
            
            with col2:
                st.subheader("Priority Distribution")
                if "priority" in st.session_state.tickets_df.columns:
                    priority_counts = st.session_state.tickets_df["priority"].value_counts()
                    st.bar_chart(priority_counts)
    
    # Generated Tickets Tab
    with tab2:
        st.header("Generated Tickets")
        
        if st.session_state.tickets_df.empty:
            st.info("No tickets generated yet. Start processing to generate tickets.")
        else:
            # Filters
            col1, col2, col3 = st.columns(3)
            with col1:
                category_filter = st.multiselect(
                    "Filter by Category",
                    options=st.session_state.tickets_df["category"].unique() if "category" in st.session_state.tickets_df.columns else [],
                    default=[]
                )
            with col2:
                priority_filter = st.multiselect(
                    "Filter by Priority",
                    options=st.session_state.tickets_df["priority"].unique() if "priority" in st.session_state.tickets_df.columns else [],
                    default=[]
                )
            with col3:
                status_filter = st.multiselect(
                    "Filter by Status",
                    options=st.session_state.tickets_df["status"].unique() if "status" in st.session_state.tickets_df.columns else [],
                    default=[]
                )
            
            # Apply filters
            filtered_df = st.session_state.tickets_df.copy()
            if category_filter:
                filtered_df = filtered_df[filtered_df["category"].isin(category_filter)]
            if priority_filter:
                filtered_df = filtered_df[filtered_df["priority"].isin(priority_filter)]
            if status_filter:
                filtered_df = filtered_df[filtered_df["status"].isin(status_filter)]
            
            # Display tickets
            st.dataframe(filtered_df, use_container_width=True)
            
            # Download button
            csv = filtered_df.to_csv(index=False)
            st.download_button(
                label="📥 Download Tickets CSV",
                data=csv,
                file_name=f"tickets_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
    
    # Processing Logs Tab
    with tab3:
        st.header("Processing Logs")
        
        if st.session_state.logs_df.empty:
            st.info("No processing logs available yet.")
        else:
            st.dataframe(st.session_state.logs_df, use_container_width=True)
            
            # Download button
            csv = st.session_state.logs_df.to_csv(index=False)
            st.download_button(
                label="📥 Download Logs CSV",
                data=csv,
                file_name=f"logs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
    
    # Analytics Tab
    with tab4:
        st.header("Analytics & Metrics")
        
        if st.session_state.tickets_df.empty:
            st.info("No data available for analytics. Process feedback first.")
        else:
            # Load metrics
            if config.METRICS_CSV.exists():
                metrics_df = pd.read_csv(config.METRICS_CSV)
                if not metrics_df.empty:
                    latest_metrics = metrics_df.iloc[-1]
                    
                    st.subheader("Latest Metrics")
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Total Processed", latest_metrics.get("total_processed", 0))
                        st.metric("Total Tickets", latest_metrics.get("total_tickets", 0))
                    with col2:
                        st.metric("Avg Quality Score", f"{latest_metrics.get('average_quality_score', 0):.2f}")
                        if "category_distribution" in latest_metrics:
                            cat_dist = json.loads(latest_metrics["category_distribution"])
                            st.json(cat_dist)
                    with col3:
                        if "priority_distribution" in latest_metrics:
                            pri_dist = json.loads(latest_metrics["priority_distribution"])
                            st.json(pri_dist)
            
            # Accuracy comparison (if expected classifications available)
            try:
                expected = load_expected_classifications(config.EXPECTED_CLASSIFICATIONS_CSV)
                if expected and not st.session_state.tickets_df.empty:
                    st.subheader("Accuracy Analysis")
                    
                    # Compare classifications
                    correct = 0
                    total = 0
                    for _, ticket in st.session_state.tickets_df.iterrows():
                        source_id = ticket.get("source_id", "")
                        if source_id in expected:
                            total += 1
                            expected_cat = expected[source_id].get("category", "")
                            actual_cat = ticket.get("category", "")
                            if expected_cat == actual_cat:
                                correct += 1
                    
                    if total > 0:
                        accuracy = (correct / total) * 100
                        st.metric("Classification Accuracy", f"{accuracy:.1f}%")
                        st.info(f"Correct: {correct} / Total: {total}")
            except Exception as e:
                st.warning(f"Could not load expected classifications: {e}")
    
    # Manual Override Tab
    with tab5:
        st.header("Manual Override & Editing")
        
        if st.session_state.tickets_df.empty:
            st.info("No tickets available for editing.")
        else:
            # Select ticket to edit
            ticket_ids = st.session_state.tickets_df["ticket_id"].tolist() if "ticket_id" in st.session_state.tickets_df.columns else []
            
            if ticket_ids:
                selected_ticket_id = st.selectbox("Select Ticket to Edit", ticket_ids)
                selected_ticket = st.session_state.tickets_df[
                    st.session_state.tickets_df["ticket_id"] == selected_ticket_id
                ].iloc[0]
                
                st.subheader("Edit Ticket")
                
                # Editable fields
                new_title = st.text_input("Title", value=selected_ticket.get("title", ""))
                new_priority = st.selectbox(
                    "Priority",
                    options=config.PRIORITIES,
                    index=config.PRIORITIES.index(selected_ticket.get("priority", "Low")) if selected_ticket.get("priority") in config.PRIORITIES else 0
                )
                new_category = st.selectbox(
                    "Category",
                    options=config.CATEGORIES,
                    index=config.CATEGORIES.index(selected_ticket.get("category", "Bug")) if selected_ticket.get("category") in config.CATEGORIES else 0
                )
                new_description = st.text_area("Description", value=selected_ticket.get("description", ""), height=200)
                new_status = st.selectbox(
                    "Status",
                    options=["Generated", "Approved", "Needs Revision", "In Progress", "Resolved"],
                    index=0
                )
                
                if st.button("💾 Save Changes"):
                    # Update ticket in dataframe
                    idx = st.session_state.tickets_df[st.session_state.tickets_df["ticket_id"] == selected_ticket_id].index[0]
                    st.session_state.tickets_df.at[idx, "title"] = new_title
                    st.session_state.tickets_df.at[idx, "priority"] = new_priority
                    st.session_state.tickets_df.at[idx, "category"] = new_category
                    st.session_state.tickets_df.at[idx, "description"] = new_description
                    st.session_state.tickets_df.at[idx, "status"] = new_status
                    
                    # Save to CSV
                    st.session_state.tickets_df.to_csv(config.GENERATED_TICKETS_CSV, index=False)
                    st.success("✅ Ticket updated successfully!")
                    st.rerun()
            else:
                st.warning("No tickets available for editing.")


if __name__ == "__main__":
    main()