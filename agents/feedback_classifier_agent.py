"""
Feedback Classifier Agent - Categorizes feedback using NLP
"""
from crewai import Agent
from langchain_openai import ChatOpenAI
import config


class FeedbackClassifierAgent:
    """Agent responsible for classifying feedback into categories"""
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model=config.LLM_MODEL,
            temperature=config.TEMPERATURE
        )
        
        self.agent = Agent(
            role="Feedback Classifier",
            goal="Accurately classify user feedback into categories: Bug, Feature Request, Praise, Complaint, or Spam",
            backstory="""You are an expert NLP analyst with deep understanding of user feedback patterns. 
            You have analyzed thousands of user reviews and support tickets. You can quickly identify:
            - Bugs: Technical issues, crashes, errors, broken functionality
            - Feature Requests: Suggestions for new features or improvements
            - Praise: Positive feedback and appreciation
            - Complaints: Service issues, pricing concerns, general dissatisfaction
            - Spam: Promotional content, irrelevant messages, or malicious content
            
            You provide confidence scores for your classifications and explain your reasoning clearly.""",
            verbose=config.VERBOSE,
            allow_delegation=False,
            llm=self.llm
        )
    
    def get_agent(self):
        """Returns the CrewAI agent instance"""
        return self.agent
    
    def classify_task_description(self, feedback_text: str, source_type: str, source_id: str) -> str:
        """Generate task description for classifying feedback"""
        return f"""
        Classify the following {source_type} feedback (ID: {source_id}):
        
        "{feedback_text}"
        
        Analyze the content and classify it into ONE of these categories:
        1. Bug - Technical issues, crashes, errors, broken functionality
        2. Feature Request - Suggestions for new features or improvements
        3. Praise - Positive feedback and appreciation
        4. Complaint - Service issues, pricing concerns, general dissatisfaction
        5. Spam - Promotional content, irrelevant messages, or malicious content
        
        Provide:
        - The selected category
        - Confidence score (0.0 to 1.0)
        - Brief reasoning for the classification
        
        Format your response as JSON:
        {{
            "category": "category_name",
            "confidence": 0.95,
            "reasoning": "Brief explanation"
        }}
        """