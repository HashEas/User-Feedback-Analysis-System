# Intelligent User Feedback Analysis System

A complete multi-agent AI system built with CrewAI that automatically processes user feedback from app stores and support emails, classifies them, extracts insights, and generates structured tickets.

## 🎯 Project Overview

This system automates the manual triaging process for user feedback by:
- Reading feedback from CSV files (app store reviews and support emails)
- Classifying content into categories (Bug, Feature Request, Praise, Complaint, Spam)
- Extracting actionable insights and technical details
- Creating structured tickets with appropriate priority levels
- Ensuring quality through automated review
- Providing a user interface for monitoring and manual overrides

## 🏗️ Architecture

The system uses a multi-agent architecture with the following agents:

1. **CSV Reader Agent**: Reads and parses feedback data from CSV files
2. **Feedback Classifier Agent**: Categorizes feedback using NLP
3. **Bug Analysis Agent**: Extracts technical details for bug reports
4. **Feature Extractor Agent**: Identifies feature requests and estimates impact
5. **Ticket Creator Agent**: Generates structured tickets
6. **Quality Critic Agent**: Reviews tickets for completeness and accuracy

## 📋 Prerequisites

- Python 3.8 or higher (tested with Python 3.13.11)
- OpenAI API key (for CrewAI agents)
- CrewAI 0.86.0 or higher

## 🚀 Installation

1. **Clone or navigate to the project directory:**
   ```bash
   cd Edureka
   ```

2. **Create a virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables:**
   Create a `.env` file in the project root:
   ```bash
   OPENAI_API_KEY=your_openai_api_key_here
   ```
   
   **Note:** You can verify your setup by running:
   ```bash
   python3 verify_setup.py
   ```
   
   Or test imports directly:
   ```bash
   python3 test_imports.py
   ```

## 📁 Project Structure

```
Edureka/
├── agents/                  # CrewAI agent implementations
│   ├── __init__.py
│   ├── csv_reader_agent.py
│   ├── feedback_classifier_agent.py
│   ├── bug_analysis_agent.py
│   ├── feature_extractor_agent.py
│   ├── ticket_creator_agent.py
│   └── quality_critic_agent.py
├── data/                    # Input CSV files
│   ├── app_store_reviews.csv
│   ├── support_emails.csv
│   └── expected_classifications.csv
├── utils/                   # Utility modules
│   ├── __init__.py
│   ├── data_loader.py
│   ├── output_handler.py
│   └── logger_setup.py
├── output/                  # Generated output files (created automatically)
│   ├── generated_tickets.csv
│   ├── processing_log.csv
│   └── metrics.csv
├── logs/                    # Log files (created automatically)
├── config.py                # Configuration settings
├── processing_pipeline.py   # Main processing pipeline
├── streamlit_app.py         # Streamlit UI
├── main.py                  # Command-line entry point
├── requirements.txt         # Python dependencies
└── README.md                # This file
```

## ⚡ Quick Start

1. **Verify setup:**
   ```bash
   python verify_setup.py
   ```

2. **Launch the UI:**
   ```bash
   streamlit run streamlit_app.py
   ```

3. **Click "Start Processing" in the sidebar**

## 🎮 Usage

### Option 1: Streamlit UI (Recommended)

Launch the interactive web interface:

```bash
streamlit run streamlit_app.py
```

Or use the main script:

```bash
python main.py --ui
```

The UI provides:
- **Dashboard**: Overview of processed feedback and statistics
- **Generated Tickets**: View and filter generated tickets
- **Processing Logs**: Detailed processing history
- **Analytics**: Performance metrics and accuracy analysis
- **Manual Override**: Edit and approve generated tickets

### Option 2: Command Line

Process all feedback:

```bash
python main.py
```

Process only app store reviews:

```bash
python main.py --reviews-only
```

Process only support emails:

```bash
python main.py --emails-only
```

## 📊 Input Data Format

### App Store Reviews CSV
Columns: `review_id`, `platform`, `rating`, `review_text`, `user_name`, `date`, `app_version`

### Support Emails CSV
Columns: `email_id`, `subject`, `body`, `sender_email`, `timestamp`, `priority`

## 📤 Output Files

The system generates three output files in the `output/` directory:

1. **generated_tickets.csv**: Structured tickets with all metadata
2. **processing_log.csv**: Detailed processing history and decisions
3. **metrics.csv**: Performance and accuracy metrics

## ⚙️ Configuration

Edit `config.py` to customize:
- Classification thresholds
- Priority levels
- LLM model settings (default: gpt-4, can use gpt-3.5-turbo for faster/cheaper processing)
- File paths
- Agent behavior

**Note:** To use a different model, set the `OPENAI_MODEL` environment variable:
```bash
export OPENAI_MODEL=gpt-3.5-turbo
```
Or add it to your `.env` file:
```
OPENAI_MODEL=gpt-3.5-turbo
```

## 🔍 Features

### Automation
- Processes feedback from CSV files without manual intervention
- Completes analysis and ticket creation within minutes
- Handles multiple feedback sources simultaneously

### Consistency
- Standardizes ticket format and priority assignment
- Ensures all tickets follow the same structure
- Maintains quality through automated review

### Traceability
- Maintains clear links from original feedback to generated tickets
- Tracks all processing steps in logs
- Provides source references in tickets

### Usability
- Intuitive Streamlit interface for monitoring
- Manual override capabilities
- Real-time processing status
- Analytics and metrics dashboard

## 🧪 Testing

The system includes sample data in the `data/` directory:
- 25 app store reviews
- 20 support emails
- Expected classifications for validation

Run the system and compare results with `expected_classifications.csv` to validate accuracy.

## 📈 Performance Metrics

The system tracks:
- Total processed feedback
- Total tickets generated
- Category distribution
- Priority distribution
- Average quality scores
- Classification accuracy (when expected classifications are available)
- Processing time

## 🛠️ Troubleshooting

### Common Issues

1. **OpenAI API Key Error**
   - Ensure `.env` file exists with `OPENAI_API_KEY` set
   - Verify the API key is valid and has sufficient credits

2. **CSV File Not Found**
   - Ensure CSV files are in the `data/` directory
   - Check file names match those in `config.py`

3. **Import Errors**
   - Ensure virtual environment is activated
   - Reinstall dependencies: `pip install -r requirements.txt`

4. **Processing Slow**
   - This is normal as each feedback item goes through multiple AI agents
   - Processing 45 items typically takes 5-10 minutes
   - Consider processing in batches for large datasets

## 🔄 Workflow

1. **Data Ingestion**: System reads CSV files from `data/` directory
2. **Classification**: Each feedback item is classified by the Feedback Classifier Agent
3. **Analysis**: Based on category, specialized agents extract details:
   - Bugs → Bug Analysis Agent
   - Feature Requests → Feature Extractor Agent
4. **Ticket Creation**: Ticket Creator Agent generates structured tickets
5. **Quality Review**: Quality Critic Agent reviews and approves tickets
6. **Output**: Tickets, logs, and metrics are saved to `output/` directory

## 📝 License

This project is part of the Agentic AI Certification Capstone Project.

## 🤝 Contributing

This is a capstone project. For improvements or suggestions, please follow standard contribution guidelines.

## 📞 Support

For issues or questions:
1. Check the troubleshooting section
2. Review logs in the `logs/` directory
3. Check processing logs in `output/processing_log.csv`

## 🎓 Learning Outcomes

This project demonstrates:
- Multi-agent AI system design with CrewAI
- NLP-based text classification
- Structured data extraction and processing
- Quality assurance automation
- User interface development with Streamlit
- End-to-end pipeline orchestration
- Error handling and logging best practices

## 🔧 Compatibility

This project has been tested and verified to work with:
- **Python 3.13.11** (primary target)
- **CrewAI 0.86.0+**
- All dependencies as specified in `requirements.txt`

For detailed compatibility information, see [COMPATIBILITY.md](COMPATIBILITY.md).

---

**Built with ❤️ using CrewAI, Streamlit, and OpenAI**