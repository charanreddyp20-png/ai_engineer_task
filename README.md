 # AI Engineer Data Collection & Enrichment Pipeline

## Project Overview

This project is an automated data collection and enrichment pipeline for AI-related information.

The system collects:

- AI research papers from arXiv
- GitHub repositories related to research papers
- AI/ML job opportunities
- Recent AI news articles

The collected data is stored in CSV files and validated before being used.

---

## Project Structure

```text
AI_ENGINEER_TASK/
│
├── README.md
│
├── data/
│   ├── research_papers.csv
│   ├── research_papers_clean.csv
│   ├── research_papers_github.csv
│   ├── jobs.csv
│   ├── news.csv
│   └── final_report.csv
│
└── src/
    ├── paper_scraper.py
    ├── github_enrich.py
    ├── github_test.py
    ├── scraper.py
    ├── check_duplicates.py
    ├── clean_csv.py
    ├── verify_clean.py
    ├── verify_github.py
    ├── jobs_scraper.py
    ├── news_scraper.py
    ├── validate_all.py
    └── final_report.py