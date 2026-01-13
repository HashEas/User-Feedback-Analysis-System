"""
Quality Critic Agent - Reviews generated tickets for completeness and accuracy
"""
from crewai import Agent
from langchain_openai import ChatOpenAI
import config


class QualityCriticAgent:
    """Agent responsible for reviewing tickets for quality and completeness"""
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model=config.LLM_MODEL,
            temperature=config.TEMPERATURE
        )
        
        self.agent = Agent(
            role="Quality Assurance Critic",
            goal="Review generated tickets for completeness, accuracy, and quality, ensuring they meet standards before finalization",
            backstory="""You are a meticulous quality assurance specialist with years of experience reviewing 
            technical documentation and tickets. You ensure:
            - All required fields are present and complete
            - Information is accurate and consistent
            - Priority levels are appropriate
            - Technical details are sufficient for engineering teams
            - Tickets are actionable and clear
            - No critical information is missing
            
            You catch errors, inconsistencies, and gaps that others might miss, ensuring high-quality output.""",
            verbose=config.VERBOSE,
            allow_delegation=False,
            llm=self.llm
        )
    
    def get_agent(self):
        """Returns the CrewAI agent instance"""
        return self.agent
    
    def review_ticket_task_description(self, ticket: dict, original_feedback: dict) -> str:
        """Generate task description for reviewing tickets"""
        return f"""
        Review this generated ticket for quality and completeness:
        
        Ticket:
        {ticket}
        
        Original Feedback:
        {original_feedback}
        
        Evaluate the ticket on:
        1. Completeness: Are all required fields present?
        2. Accuracy: Does the ticket accurately reflect the original feedback?
        3. Priority: Is the priority level appropriate?
        4. Clarity: Is the ticket clear and actionable?
        5. Technical Details: Are technical details sufficient (for bugs)?
        6. Traceability: Can the ticket be traced back to original feedback?
        
        Provide:
        - Approval status (Approved/Needs Revision)
        - Quality score (0.0 to 1.0)
        - Issues found (if any)
        - Recommendations for improvement (if needed)
        
        Format your response as JSON:
        {{
            "approved": true|false,
            "quality_score": 0.95,
            "issues": ["list of issues if any"],
            "recommendations": ["recommendations if any"],
            "reviewed_ticket": {{revised ticket if changes needed}}
        }}
        """