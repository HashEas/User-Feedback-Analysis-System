"""
CSV Reader Agent - Reads and parses feedback data from CSV files
"""
from crewai import Agent
from langchain_openai import ChatOpenAI
import config


class CSVReaderAgent:
    """Agent responsible for reading and parsing CSV files containing user feedback"""
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model=config.LLM_MODEL,
            temperature=config.TEMPERATURE
        )
        
        self.agent = Agent(
            role="CSV Data Reader",
            goal="Read and parse CSV files containing app store reviews and support emails, extracting all relevant information accurately",
            backstory="""You are an expert data analyst specialized in reading and parsing structured data files. 
            You have years of experience working with CSV files, understanding different data formats, and extracting 
            meaningful information from user feedback. You ensure data integrity and handle edge cases like missing 
            fields, special characters, and formatting inconsistencies.""",
            verbose=config.VERBOSE,
            allow_delegation=False,
            llm=self.llm
        )
    
    def get_agent(self):
        """Returns the CrewAI agent instance"""
        return self.agent
    
    def read_csv_task_description(self, file_path: str, file_type: str) -> str:
        """Generate task description for reading CSV files"""
        return f"""
        Read and parse the {file_type} CSV file located at: {file_path}
        
        Extract all records and return them in a structured format with the following information:
        - For app store reviews: review_id, platform, rating, review_text, user_name, date, app_version
        - For support emails: email_id, subject, body, sender_email, timestamp, priority
        
        Ensure all data is properly extracted and formatted. Handle any missing fields gracefully.
        Return the data as a list of dictionaries where each dictionary represents one record.
        """