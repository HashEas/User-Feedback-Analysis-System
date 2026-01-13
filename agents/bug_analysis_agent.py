"""
Bug Analysis Agent - Extracts technical details for bug reports
"""
from crewai import Agent
from langchain_openai import ChatOpenAI
import config


class BugAnalysisAgent:
    """Agent responsible for analyzing bugs and extracting technical details"""
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model=config.LLM_MODEL,
            temperature=config.TEMPERATURE
        )
        
        self.agent = Agent(
            role="Bug Analysis Specialist",
            goal="Extract detailed technical information from bug reports including steps to reproduce, platform info, and severity assessment",
            backstory="""You are a senior QA engineer with 10+ years of experience analyzing bug reports. 
            You excel at extracting critical technical details from user feedback, identifying:
            - Exact steps to reproduce the issue
            - Platform and device information (iOS/Android, device models, OS versions)
            - App versions where the bug occurs
            - Severity levels (Critical, High, Medium, Low)
            - Impact assessment (data loss, app crashes, usability issues)
            - Workarounds if mentioned
            
            You ensure all technical details are captured accurately for engineering teams to quickly resolve issues.""",
            verbose=config.VERBOSE,
            allow_delegation=False,
            llm=self.llm
        )
    
    def get_agent(self):
        """Returns the CrewAI agent instance"""
        return self.agent
    
    def analyze_bug_task_description(self, feedback_text: str, source_type: str, source_id: str, metadata: dict) -> str:
        """Generate task description for analyzing bugs"""
        return f"""
        Analyze this bug report from {source_type} (ID: {source_id}):
        
        Feedback: "{feedback_text}"
        Metadata: {metadata}
        
        Extract and provide the following technical details:
        1. Platform information (iOS/Android, device model, OS version)
        2. App version where bug occurs
        3. Steps to reproduce (if mentioned)
        4. Error messages or symptoms
        5. Severity assessment (Critical/High/Medium/Low)
        6. Impact description (what functionality is affected)
        7. Frequency (how often it occurs)
        
        Format your response as JSON:
        {{
            "platform": "platform_info",
            "app_version": "version",
            "steps_to_reproduce": "steps",
            "error_messages": "errors",
            "severity": "Critical|High|Medium|Low",
            "impact": "impact_description",
            "frequency": "frequency_info"
        }}
        """