from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
import os
import traceback

from app.services.repo_service import clone_repository
from app.services.static_analysis import analyze_repository_structure
from app.services.git_miner import analyze_git_history
from app.services.risk_engine import calculate_risk
from app.services.dependency_graph import build_dependency_graph
from app.services.pdf_service import generate_pdf_report

router = APIRouter()


class RepoRequest(BaseModel):
    repo_url: str


@router.post("/analyze")
def analyze_repository(request: RepoRequest):
    try:
        print(f"Starting analysis for: {request.repo_url}")

        # 1. Clone repo
        repo_path = clone_repository(request.repo_url)
        print("Repository cloned")

        # 2. Static analysis (per-file metrics)
        structure_metrics = analyze_repository_structure(repo_path)

        # 3. Git history
        git_data = analyze_git_history(repo_path)

        # 4. Merge all metrics into one flat dict for risk engine + PDF
        metrics = {**structure_metrics, **git_data}

        # 5. Risk calculation
        risk = calculate_risk(metrics)

        # 6. Dependency graph
        graph = build_dependency_graph(repo_path)

        # 7. PDF report
        repo_name = os.path.basename(repo_path)
        pdf_path = generate_pdf_report(metrics, risk, repo_name)

        print("Analysis completed successfully")

        return {
            "status": "success",
            "repo_name": repo_name,
            "metrics": metrics,
            "risk_analysis": risk,   # NOTE: separate from metrics — frontend reads this correctly
            "graph": graph,
            "pdf_path": pdf_path
        }

    except Exception as e:
        print("ERROR during analysis:")
        print(traceback.format_exc())
        raise HTTPException(
            status_code=500,
            detail=f"Analysis failed: {str(e)}"
        )


@router.get("/download-report")
def download_report(filename: str):
    """
    Serves a generated PDF report for download.
    Frontend calls: /api/download-report?filename=<name>.pdf
    """
    if not filename or ".." in filename or "/" in filename or "\\" in filename:
        raise HTTPException(status_code=400, detail="Invalid filename.")

    filepath = os.path.join("reports", filename)

    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="Report not found.")

    return FileResponse(
        path=filepath,
        media_type="application/pdf",
        filename=filename
    )