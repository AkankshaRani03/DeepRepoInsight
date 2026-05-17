def calculate_risk(metrics: dict) -> dict:
    """
    Multi-factor Risk Engine:
    Combines structural complexity, documentation quality, and Git churn.
    This is the core differentiator vs CODESONAR.
    """
    # Extract metrics with safe defaults
    functions = metrics.get("functions", 0)
    classes = metrics.get("classes", 0)
    imports = metrics.get("imports", 0)
    total_lines = metrics.get("total_lines", 0)
    doc_coverage = metrics.get("doc_coverage", 0)
    churn_score = metrics.get("churn_score", 0)

    # 1. Structural Complexity Score (0-100)
    complexity_score = min((
        (functions * 0.35) +
        (classes * 0.25) +
        (imports * 0.15) +
        (total_lines / 1000 * 0.25)   # Lines contribute to complexity
    ), 100)

    # 2. Documentation Score
    documentation_score = doc_coverage

    # 3. Churn Impact (scaled)
    churn_impact = min(churn_score * 12, 100)   # Scale churn meaningfully

    # Final Weighted Risk Score
    risk_score = min((
        complexity_score * 0.40 +           # Code structure
        (100 - documentation_score) * 0.35 + # Poor docs = higher risk
        churn_impact * 0.25                  # Frequent changes = higher risk
    ), 100)

    # Determine Risk Level
    if risk_score < 40:
        risk_level = "Low"
    elif risk_score < 75:
        risk_level = "Medium"
    else:
        risk_level = "High"

    return {
        "complexity_score": round(complexity_score, 2),
        "documentation_score": round(documentation_score, 2),
        "churn_impact": round(churn_impact, 2),
        "risk_score": round(risk_score, 2),
        "risk_level": risk_level,
        "risk_explanation": f"High risk due to {risk_level.lower()} complexity, "
                           f"documentation, and change frequency."
    }