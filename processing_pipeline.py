"""
Main processing pipeline for user feedback analysis
"""
import json
import time
from typing import Dict, List, Any, Optional, Union
from crewai import Crew, Task
from langchain_openai import ChatOpenAI

from agents import (
    CSVReaderAgent,
    FeedbackClassifierAgent,
    BugAnalysisAgent,
    FeatureExtractorAgent,
    TicketCreatorAgent,
    QualityCriticAgent
)
from utils import (
    load_app_store_reviews,
    load_support_emails,
    prepare_feedback_record,
    save_ticket,
    save_processing_log,
    save_metrics
)
import config
import logging

logger = logging.getLogger(__name__)


class FeedbackProcessingPipeline:
    """Main pipeline for processing user feedback"""
    
    def __init__(self):
        self.csv_reader = CSVReaderAgent()
        self.classifier = FeedbackClassifierAgent()
        self.bug_analyzer = BugAnalysisAgent()
        self.feature_extractor = FeatureExtractorAgent()
        self.ticket_creator = TicketCreatorAgent()
        self.quality_critic = QualityCriticAgent()
        
        self.processed_count = 0
        self.tickets_created = 0
        self.category_distribution = {}
        self.priority_distribution = {}
        self.quality_scores = []
        self.agent_interactions = []
        
    def parse_agent_response(self, response: Any) -> Dict[str, Any]:
        """Parse agent response, handling both JSON and text formats"""
        try:
            # Handle different response types from CrewAI
            if isinstance(response, dict):
                return response
            elif hasattr(response, 'raw'):
                # CrewAI might return an object with .raw attribute
                response_str = str(response.raw)
            elif hasattr(response, 'content'):
                # CrewAI might return an object with .content attribute
                response_str = str(response.content)
            else:
                response_str = str(response)
            
            # Try to extract JSON from response string
            if "{" in response_str and "}" in response_str:
                start = response_str.find("{")
                end = response_str.rfind("}") + 1
                json_str = response_str[start:end]
                return json.loads(json_str)
            else:
                # If no JSON, return as text
                return {"response": response_str}
        except json.JSONDecodeError as e:
            logger.warning(f"Could not parse JSON from response: {str(response)[:100]}, error: {e}")
            return {"response": str(response)}
        except Exception as e:
            logger.warning(f"Error parsing response: {e}, response type: {type(response)}")
            return {"response": str(response)}
    
    def classify_feedback(self, feedback_record: Dict[str, Any]) -> Dict[str, Any]:
        """Classify feedback using the classifier agent"""
        try:
            task = Task(
                description=self.classifier.classify_task_description(
                    feedback_record["feedback_text"],
                    feedback_record["source_type"],
                    feedback_record["source_id"]
                ),
                agent=self.classifier.get_agent(),
                expected_output="JSON with category, confidence, and reasoning"
            )
            
            crew = Crew(
                agents=[self.classifier.get_agent()],
                tasks=[task],
                verbose=config.VERBOSE
            )
            
            result = crew.kickoff()
            # Handle CrewAI response - it might be a string, dict, or object
            classification = self.parse_agent_response(result)
            
            # Ensure category is in our list
            category = classification.get("category", "Unknown")
            if category not in config.CATEGORIES:
                # Try to map to closest category
                category = self._map_category(category)
            
            return {
                "category": category,
                "confidence": classification.get("confidence", 0.5),
                "reasoning": classification.get("reasoning", "")
            }
        except Exception as e:
            logger.error(f"Error classifying feedback: {e}")
            return {"category": "Unknown", "confidence": 0.0, "reasoning": str(e)}
    
    def analyze_bug(self, feedback_record: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze bug using the bug analysis agent"""
        try:
            task = Task(
                description=self.bug_analyzer.analyze_bug_task_description(
                    feedback_record["feedback_text"],
                    feedback_record["source_type"],
                    feedback_record["source_id"],
                    feedback_record.get("metadata", {})
                ),
                agent=self.bug_analyzer.get_agent(),
                expected_output="JSON with technical details, severity, and impact"
            )
            
            crew = Crew(
                agents=[self.bug_analyzer.get_agent()],
                tasks=[task],
                verbose=config.VERBOSE
            )
            
            result = crew.kickoff()
            return self.parse_agent_response(result)
        except Exception as e:
            logger.error(f"Error analyzing bug: {e}")
            return {"error": str(e)}
    
    def extract_feature(self, feedback_record: Dict[str, Any]) -> Dict[str, Any]:
        """Extract feature request details"""
        try:
            task = Task(
                description=self.feature_extractor.extract_feature_task_description(
                    feedback_record["feedback_text"],
                    feedback_record["source_type"],
                    feedback_record["source_id"]
                ),
                agent=self.feature_extractor.get_agent(),
                expected_output="JSON with feature description, use case, and impact"
            )
            
            crew = Crew(
                agents=[self.feature_extractor.get_agent()],
                tasks=[task],
                verbose=config.VERBOSE
            )
            
            result = crew.kickoff()
            return self.parse_agent_response(result)
        except Exception as e:
            logger.error(f"Error extracting feature: {e}")
            return {"error": str(e)}
    
    def create_ticket(self, classification: Dict[str, Any], analysis: Dict[str, Any], 
                     feedback_record: Dict[str, Any]) -> Dict[str, Any]:
        """Create a ticket using the ticket creator agent"""
        try:
            task = Task(
                description=self.ticket_creator.create_ticket_task_description(
                    classification,
                    analysis,
                    feedback_record
                ),
                agent=self.ticket_creator.get_agent(),
                expected_output="JSON with complete ticket information"
            )
            
            crew = Crew(
                agents=[self.ticket_creator.get_agent()],
                tasks=[task],
                verbose=config.VERBOSE
            )
            
            result = crew.kickoff()
            ticket = self.parse_agent_response(str(result))
            
            # Ensure ticket has required fields
            if "ticket_id" not in ticket:
                ticket["ticket_id"] = f"TICKET_{feedback_record['source_id']}"
            
            return ticket
        except Exception as e:
            logger.error(f"Error creating ticket: {e}")
            return {"error": str(e), "ticket_id": f"TICKET_{feedback_record['source_id']}"}
    
    def review_ticket(self, ticket: Dict[str, Any], feedback_record: Dict[str, Any]) -> Dict[str, Any]:
        """Review ticket quality using the quality critic agent"""
        try:
            task = Task(
                description=self.quality_critic.review_ticket_task_description(
                    ticket,
                    feedback_record
                ),
                agent=self.quality_critic.get_agent(),
                expected_output="JSON with approval status, quality score, and recommendations"
            )
            
            crew = Crew(
                agents=[self.quality_critic.get_agent()],
                tasks=[task],
                verbose=config.VERBOSE
            )
            
            result = crew.kickoff()
            review = self.parse_agent_response(result)
            
            # Update ticket with review results
            if review.get("approved", False):
                ticket["status"] = "Approved"
            else:
                ticket["status"] = "Needs Revision"
                if "reviewed_ticket" in review:
                    ticket.update(review["reviewed_ticket"])
            
            ticket["quality_score"] = review.get("quality_score", 0.5)
            ticket["review_issues"] = review.get("issues", [])
            ticket["review_recommendations"] = review.get("recommendations", [])
            
            return ticket
        except Exception as e:
            logger.error(f"Error reviewing ticket: {e}")
            ticket["quality_score"] = 0.5
            ticket["status"] = "Review Failed"
            return ticket
    
    def _map_category(self, category: str) -> str:
        """Map category to standard categories"""
        category_lower = category.lower()
        if "bug" in category_lower or "error" in category_lower or "crash" in category_lower:
            return "Bug"
        elif "feature" in category_lower or "request" in category_lower:
            return "Feature Request"
        elif "praise" in category_lower or "positive" in category_lower:
            return "Praise"
        elif "complaint" in category_lower or "complaint" in category_lower:
            return "Complaint"
        elif "spam" in category_lower:
            return "Spam"
        else:
            return "Unknown"
    
    def process_feedback(self, feedback_record: Dict[str, Any]) -> Dict[str, Any]:
        """Process a single feedback record through the pipeline"""
        start_time = time.time()
        source_id = feedback_record["source_id"]
        
        try:
            logger.info(f"Processing feedback: {source_id}")
            
            # Step 1: Classify feedback
            classification = self.classify_feedback(feedback_record)
            category = classification.get("category", "Unknown")
            
            # Step 2: Analyze based on category
            analysis = {}
            if category == "Bug":
                analysis = self.analyze_bug(feedback_record)
            elif category == "Feature Request":
                analysis = self.extract_feature(feedback_record)
            else:
                analysis = {"category": category, "details": "No specific analysis needed"}
            
            # Step 3: Create ticket
            ticket = self.create_ticket(classification, analysis, feedback_record)
            
            # Step 4: Review ticket quality
            ticket = self.review_ticket(ticket, feedback_record)
            
            # Step 5: Save ticket
            save_ticket(ticket, config.GENERATED_TICKETS_CSV)
            
            # Update metrics
            processing_time = time.time() - start_time
            self.processed_count += 1
            self.tickets_created += 1
            
            # Update distributions
            self.category_distribution[category] = self.category_distribution.get(category, 0) + 1
            priority = ticket.get("priority", "Low")
            self.priority_distribution[priority] = self.priority_distribution.get(priority, 0) + 1
            
            # Track quality score
            quality_score = ticket.get("quality_score", 0.5)
            self.quality_scores.append(quality_score)
            
            # Log processing
            log_entry = {
                "source_id": source_id,
                "source_type": feedback_record["source_type"],
                "category": category,
                "priority": priority,
                "ticket_id": ticket.get("ticket_id", ""),
                "processing_time": processing_time,
                "status": "Success",
                "errors": "",
                "agent_interactions": ["classification", "analysis", "ticket_creation", "quality_review"]
            }
            save_processing_log(log_entry, config.PROCESSING_LOG_CSV)
            
            logger.info(f"Successfully processed {source_id} in {processing_time:.2f}s")
            return ticket
            
        except Exception as e:
            logger.error(f"Error processing feedback {source_id}: {e}")
            processing_time = time.time() - start_time
            
            log_entry = {
                "source_id": source_id,
                "source_type": feedback_record["source_type"],
                "category": "Error",
                "priority": "Low",
                "ticket_id": "",
                "processing_time": processing_time,
                "status": "Failed",
                "errors": str(e),
                "agent_interactions": []
            }
            save_processing_log(log_entry, config.PROCESSING_LOG_CSV)
            
            return {"error": str(e), "source_id": source_id}
    
    def process_all_feedback(self, feedback_records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Process all feedback records"""
        tickets = []
        for record in feedback_records:
            ticket = self.process_feedback(record)
            tickets.append(ticket)
        return tickets
    
    def generate_metrics(self) -> Dict[str, Any]:
        """Generate processing metrics"""
        avg_quality = sum(self.quality_scores) / len(self.quality_scores) if self.quality_scores else 0
        
        return {
            "total_processed": self.processed_count,
            "total_tickets": self.tickets_created,
            "category_distribution": self.category_distribution,
            "priority_distribution": self.priority_distribution,
            "average_quality_score": avg_quality,
            "processing_time": 0,  # Will be calculated separately
            "accuracy": 0  # Will be calculated if expected classifications available
        }
    
    def save_metrics(self):
        """Save metrics to file"""
        metrics = self.generate_metrics()
        save_metrics(metrics, config.METRICS_CSV)