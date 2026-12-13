# AI-Powered Lead Intelligence System

An AI-powered B2B lead qualification application built with Python, Groq LLM and Streamlit. It helps sales teams analyze incoming leads, prioritize potential customers, explain qualification decisions and prepare personalized outreach messages.

The project includes both a command-line interface (CLI) and an interactive Streamlit dashboard.

## Project Overview

Sales teams often spend significant time manually reviewing incoming leads. This project automates the initial qualification process using a combination of transparent rule-based scoring and Large Language Model (LLM) analysis.

The system evaluates company size, industry, lead source and interaction recency to help identify promising prospects and flag uncertain cases for human review.

## Key Features

- **CSV Upload:** Import multiple leads through a CSV file.
- **Manual Lead Entry:** Add individual prospects through the dashboard.
- **AI-Powered Classification:** Use Groq LLM to analyze leads in batches.
- **Explainable Scoring:** Evaluate leads using a transparent weighted scoring rubric.
- **Lead Prioritization:** Categorize leads as Qualified, Rejected or Needs Review.
- **Personalized Outreach:** Generate suggested messages for qualified leads.
- **Human-in-the-Loop:** Flag uncertain or incomplete cases for manual review.
- **Fallback Processing:** Use deterministic rules when AI processing fails or demo mode is selected.
- **JSON Reports:** Generate structured reports containing decisions, reasoning and recommended actions.

## Demo Results

An example run of the application processed 36 leads:

| Result | Leads |
|---|---:|
| Total processed | 36 |
| Qualified | 14 |
| Rejected | 4 |
| Needs review | 18 |

These are example run results, not guaranteed performance metrics. Results depend on the input dataset, qualification rubric and model responses.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application logic and processing |
| Groq API | LLM-powered lead classification |
| Streamlit | Interactive dashboard |
| Pandas | CSV and tabular data processing |
| python-dotenv | Environment configuration |
| JSON | Structured output reports |

## Application Workflow

1. Import leads through CSV or manual entry.
2. Validate and normalize lead information.
3. Calculate deterministic qualification scores.
4. Send lead batches to the Groq LLM when AI mode is selected.
5. Validate and normalize model responses.
6. Apply qualification decisions and priority labels.
7. Route uncertain cases to human review.
8. Generate recommended outreach messages.
9. Display results in the dashboard or save them as JSON reports.

## Qualification Criteria

The scoring rubric evaluates four factors:

| Factor | Weight |
|---|---:|
| Company-size fit | 30% |
| Industry fit | 30% |
| Lead source and intent | 20% |
| Recency of last interaction | 20% |

The rubric is an example B2B SaaS qualification model. It should be calibrated against the actual product, ideal customer profile and sales team's requirements before production use.

## Project Structure

```text
lead-intelligence-system/
│
├── main.py
├── streamlit_app.py
├── leads.csv
├── leads_full_scale_100.csv
├── leads_testing.csv
├── leads_training.csv
├── test_prompts.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

Generated reports and local backup files are not required to run the application.

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Akvish001/lead-intelligence-system.git
cd lead-intelligence-system
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure the Groq API key

Create a `.env` file in the project root and add:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=llama-3.3-70b-versatile
```

Use a currently supported Groq model for your account. Never commit your `.env` file or expose your API key.

## Run the Streamlit Dashboard

```bash
streamlit run streamlit_app.py
```

The dashboard provides CSV upload, manual lead entry, processing mode selection and lead analysis results.

## Run the Command-Line Application

Run with Groq AI:

```bash
python main.py --input leads.csv --output output_report.json
```

Run in demo mode without an API call:

```bash
python main.py --input leads.csv --output demo_report.json --demo
```

Customize the batch size:

```bash
python main.py --input leads.csv --output output_report.json --batch-size 3
```

The CLI also supports model selection and retry configuration. Use `python main.py --help` to see available options.

## Challenges and Learnings

During development, I worked through several practical challenges:

- Integrating the Groq API into a Python application.
- Designing prompts for structured LLM classification.
- Handling inconsistent or invalid model responses.
- Managing API failures, retries and rate limits.
- Combining deterministic scoring with AI-generated reasoning.
- Building a Streamlit interface for both CSV and manual lead input.
- Designing a human-review workflow instead of relying blindly on model predictions.

This project helped me understand how LLMs can be combined with conventional Python logic to solve a practical business problem.

## Current Limitations

- The qualification rubric uses sample business assumptions and needs real sales data for calibration.
- LLM decisions can be incorrect and should be reviewed.
- Rule-based fallback decisions are simpler than LLM analysis.
- Outreach messages are drafted, not automatically sent.
- CRM integration and persistent lead storage are not currently included.

## Future Improvements

- Integrate CRM platforms such as Salesforce or HubSpot.
- Add persistent database storage.
- Introduce RAG using product documentation and sales knowledge.
- Add lead performance analytics and model evaluation dashboards.
- Support configurable ideal customer profiles.
- Explore autonomous AI agents for sales workflows.

## Author

**Aman Kumar**

GitHub: https://github.com/Akvish001

Project Repository: https://github.com/Akvish001/lead-intelligence-system

---

If you find this project useful, feel free to explore the repository and share feedback.
