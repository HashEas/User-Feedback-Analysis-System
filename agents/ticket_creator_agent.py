"""
Ticket Creator Agent - Generates structured tickets
"""
from crewai import Agent
from langchain_openai import ChatOpenAI
import config


class TicketCreatorAgent:
    """Agent responsible for creating structured tickets"""
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model=config.LLM_MODEL,
            temperature=config.TEMPERATURE
        )
        
        self.agent = Agent(
            role="Ticket Creator",
            goal="Generate well-structured, actionable tickets with proper formatting, priority levels, and metadata",
            backstory="""You are an expert project manager who creates clear, actionable tickets for engineering teams. 
            You excel at:
            - Writing concise, descriptive ticket titles
            - Structuring tickets with all necessary information
            - Assigning appropriate priority levels
            - Including relevant metadata and context
            - Ensuring tickets are traceable to original feedback
            - Formatting tickets for easy consumption by development teams
            
            Your tickets help teams quickly understand issues and take action.""",
            verbose=config.VERBOSE,
            allow_delegation=False,
            llm=self.llm
        )
    
    def get_agent(self):
        """Returns the CrewAI agent instance"""
        return self.agent
    
    def create_ticket_task_description(self, classification_result: dict, analysis_result: dict, source_info: dict) -> str:
        """Generate task description for creating tickets"""
        return f"""
        Create a structured ticket based on the following information:
        
        Source Information:
        - Source ID: {source_info.get('source_id')}
        - Source Type: {source_info.get('source_type')}
        - Original Feedback: {source_info.get('feedback_text')}
        
        Classification:
        {classification_result}
        
        Analysis Results:
        {analysis_result}
        
        Create a well-structured ticket with:
        1. Title: Clear, concise, actionable (max 100 characters)
        2. Priority: Critical/High/Medium/Low
        3. Category: Bug/Feature Request/Praise/Complaint/Spam
        4. Description: Detailed description of the issue or request
        5. Technical Details: Platform, version, steps to reproduce (if applicable)
        6. Impact: User impact and severity
        7. Source Reference: Link back to original feedback
        
        Format your response as JSON:
        {{
            "ticket_id": "TICKET_{source_id}",
            "title": "ticket_title",
            "priority": "priority_level",
            "category": "category",
            "description": "detailed_description",
            "technical_details": "technical_info",
            "impact": "impact_description",
            "source_id": "{source_info.get('source_id')}",
            "source_type": "{source_info.get('source_type')}"
        }}
        """