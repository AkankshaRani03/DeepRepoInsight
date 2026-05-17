# DeepRepoInsight

**Repository Intelligence & Risk Analysis Platform**

An advanced tool that analyzes any GitHub repository and provides deep insights into code quality, maintainability, and risk hotspots.

---

## 🎯 Overview

DeepRepoInsight helps developers and teams quickly understand large, unfamiliar codebases by combining **static analysis**, **Git history mining**, and **multi-factor risk scoring**.

Unlike basic code comprehension tools, it quantifies **technical debt** and highlights risky areas using real software engineering metrics.

---

## ✨ Key Features

- **Multi-Factor Risk Scoring** — Complexity + Documentation + Git Churn
- **Git History Analysis** — Identifies high-churn (risky) files
- **Documentation Audit** — Measures docstring coverage
- **Interactive Visualizations** — Code structure & documentation charts
- **Professional PDF Report** — Beautiful, shareable executive report
- **Fast & Lightweight** — Built with FastAPI

---

## 🛠 Tech Stack

**Backend:**
- FastAPI
- Python 3.10+
- AST (Static Analysis)
- PyDriller (Git Analysis)
- ReportLab (PDF Generation)

**Frontend:**
- HTML + Modern CSS
- Chart.js (Visualizations)

---

## � Project Structure

```
DeepRepoInsight/
│
├── index.html                 # Frontend entry point
├── README.md                  # Project documentation
│
├── backend/                   # Backend application
│   ├── requirements.txt       # Python dependencies
│   ├── app/                   # FastAPI application
│   │   ├── __init__.py
│   │   ├── config.py          # Configuration settings
│   │   ├── main.py            # FastAPI app initialization
│   │   ├── routes/            # API endpoints
│   │   │   ├── __init__.py
│   │   │   └── analyze.py     # Repository analysis endpoint
│   │   ├── services/          # Core business logic
│   │   │   ├── __init__.py
│   │   │   ├── dependency_graph.py    # Dependency parsing
│   │   │   ├── git_miner.py           # Git history analysis
│   │   │   ├── pdf_service.py         # PDF report generation
│   │   │   ├── repo_service.py        # Repository operations
│   │   │   ├── risk_engine.py         # Risk scoring logic
│   │   │   └── static_analysis.py     # Code analysis
│   │   └── static/            # Frontend assets
│   │       ├── css/
│   │       │   └── style.css   # Styling
│   │       └── js/
│   │           └── app.js      # Frontend logic
│   ├── reports/               # Generated analysis reports
│   └── repos/                 # Sample repositories for analysis
│       └── (various repo folders)
│
└── venv/                      # Python virtual environment
```

### Key Components

| Component | Purpose |
|-----------|---------|
| **main.py** | FastAPI app setup & route registration |
| **config.py** | Environment & application configuration |
| **analyze.py** | REST API endpoint for repository analysis |
| **static_analysis.py** | Code complexity & documentation metrics |
| **git_miner.py** | Extract commit history & file churn |
| **risk_engine.py** | Multi-factor risk score calculation |
| **dependency_graph.py** | Parse & visualize code dependencies |
| **pdf_service.py** | Generate professional PDF reports |
| **repo_service.py** | Git operations & repository management |

---

