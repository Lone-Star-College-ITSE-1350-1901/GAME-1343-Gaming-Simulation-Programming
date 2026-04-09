"""Report formatting for GAME-1343 grading output."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from .grader import GradeReport


# ---------------------------------------------------------------------------
# Text report
# ---------------------------------------------------------------------------

def format_text_report(report: GradeReport) -> str:
    """Return a human-readable grade report as a string."""
    lines: list[str] = []

    sep = "=" * 60
    lines.append(sep)
    lines.append(f"  GRADE REPORT – {report.exercise_title}")
    lines.append(sep)
    lines.append(f"  Exercise ID : {report.exercise_id}")
    lines.append(f"  Submission  : {report.submission_dir}")
    lines.append("")

    if report.errors:
        lines.append("ERRORS:")
        for err in report.errors:
            lines.append(f"  ⚠  {err}")
        lines.append("")

    lines.append("CRITERIA:")
    for cr in report.criterion_results:
        pts = f"[{cr.earned_points}/{cr.criterion.points} pts]"
        lines.append(f"  {pts:<15} {cr.feedback}")

    lines.append("")
    lines.append("-" * 60)
    lines.append(
        f"  TOTAL: {report.earned}/{report.total_possible} pts"
        f"  ({report.percentage}%)  Grade: {report.letter_grade}"
    )
    lines.append(sep)
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# JSON report
# ---------------------------------------------------------------------------

def format_json_report(report: GradeReport) -> str:
    """Return a JSON-serializable grade report as a formatted string."""
    data = {
        "exercise_id": report.exercise_id,
        "exercise_title": report.exercise_title,
        "submission_dir": str(report.submission_dir),
        "earned": report.earned,
        "total_possible": report.total_possible,
        "percentage": report.percentage,
        "letter_grade": report.letter_grade,
        "errors": report.errors,
        "criteria": [
            {
                "id": cr.criterion.id,
                "description": cr.criterion.description,
                "passed": cr.passed,
                "earned_points": cr.earned_points,
                "possible_points": cr.criterion.points,
                "feedback": cr.feedback,
                "matched_file": str(cr.matched_file) if cr.matched_file else None,
            }
            for cr in report.criterion_results
        ],
    }
    return json.dumps(data, indent=2)


# ---------------------------------------------------------------------------
# Save helpers
# ---------------------------------------------------------------------------

def save_report(
    report: GradeReport,
    output_dir: Path,
    fmt: str = "text",
) -> Path:
    """Save a report to *output_dir* and return the path written."""
    output_dir.mkdir(parents=True, exist_ok=True)
    if fmt == "json":
        filename = f"{report.exercise_id}_grade.json"
        content = format_json_report(report)
    else:
        filename = f"{report.exercise_id}_grade.txt"
        content = format_text_report(report)
    out_path = output_dir / filename
    out_path.write_text(content, encoding="utf-8")
    return out_path
