"""
Feature Extractor Agent - Identifies feature requests and estimates impact
"""
from crewai import Agent
from langchain_openai import ChatOpenAI
import config


class FeatureExtractorAgent:
    """Agent responsible for extracting feature requests and estimating user impact"""
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model=config.LLM_MODEL,
            temperature=config.TEMPERATURE
        )
        
        self.agent = Agent(
            role="Feature Request Analyst",
            goal="Identify feature requests, extract requirements, and estimate user impact and demand",
            backstory="""You are a product manager with extensive experience analyzing user feedback and feature requests. 
            You understand user needs and can:
            - Identify clear feature requests from user feedback
            - Extract specific requirements and use cases
            - Estimate potential user impact and demand
            - Prioritize features based on user value
            - Identify similar or related feature requests
            
            You help product teams make data-driven decisions about which features to build next.""",
            verbose=config.VERBOSE,
            allow_delegation=False,
            llm=self.llm
        )
    
    def get_agent(self):
        """Returns the CrewAI agent instance"""
        return self.agent
    
    def extract_feature_task_description(self, feedback_text: str, source_type: str, source_id: str) -> str:
        """Generate task description for extracting feature requests"""
        return f"""
        Analyze this feedback from {source_type} (ID: {source_id}) for feature requests:
        
        "{feedback_text}"
        
        Extract the following information:
        1. Feature description (what the user wants)
        2. Use case or benefit (why they want it)
        3. Estimated user impact (High/Medium/Low)
        4. Estimated demand (how many users might benefit)
        5. Implementation complexity estimate (High/Medium/Low)
        6. Related features or dependencies
        
        Format your response as JSON:
        {{
            "feature_description": "description",
            "use_case": "use_case",
            "user_impact": "High|Medium|Low",
            "estimated_demand": "demand_estimate",
            "complexity": "High|Medium|Low",
            "related_features": "related_features"
        }}
        """