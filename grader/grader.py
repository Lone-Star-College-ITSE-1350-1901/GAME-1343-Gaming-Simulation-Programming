"""Core grading engine for GAME-1343 Unity / C# exercises.

The :func:`grade_submission` function accepts a submission directory and a
:class:`~grader.rubric.Rubric`, applies every criterion against the C# files
found in the directory, and returns a :class:`GradeReport`.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from .csharp_analyzer import AnalysisResult, analyze_file
from .rubric import Criterion, Rubric


# ---------------------------------------------------------------------------
# Result containers
# ---------------------------------------------------------------------------

@dataclass
class CriterionResult:
    criterion: Criterion
    passed: bool
    earned_points: int
    feedback: str
    matched_file: Optional[Path] = None


@dataclass
class GradeReport:
    exercise_id: str
    exercise_title: str
    submission_dir: Path
    total_possible: int
    earned: int = 0
    criterion_results: List[CriterionResult] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)

    @property
    def percentage(self) -> float:
        if self.total_possible == 0:
            return 0.0
        return round(self.earned / self.total_possible * 100, 1)

    @property
    def letter_grade(self) -> str:
        pct = self.percentage
        if pct >= 90:
            return "A"
        if pct >= 80:
            return "B"
        if pct >= 70:
            return "C"
        if pct >= 60:
            return "D"
        return "F"


# ---------------------------------------------------------------------------
# Grading engine
# ---------------------------------------------------------------------------

def grade_submission(submission_dir: Path, rubric: Rubric) -> GradeReport:
    """Grade all .cs files in *submission_dir* against *rubric*.

    Files are discovered recursively.  Each criterion is evaluated against
    every .cs file; the file that best satisfies the criterion (i.e. passes
    it) is recorded.
    """
    report = GradeReport(
        exercise_id=rubric.exercise_id,
        exercise_title=rubric.title,
        submission_dir=submission_dir,
        total_possible=rubric.total_points,
    )

    if not submission_dir.exists():
        report.errors.append(f"Submission directory not found: {submission_dir}")
        return report

    cs_files = list(submission_dir.rglob("*.cs"))
    if not cs_files:
        report.errors.append("No .cs files found in submission directory.")

    # Parse all C# files once
    analyses: List[Tuple[Path, AnalysisResult]] = []
    for cs_path in cs_files:
        try:
            analysis = analyze_file(cs_path)
            analyses.append((cs_path, analysis))
        except Exception as exc:  # noqa: BLE001
            report.errors.append(f"Could not parse {cs_path.name}: {exc}")

    for criterion in rubric.criteria:
        result = _evaluate_criterion(criterion, analyses, submission_dir)
        report.criterion_results.append(result)
        report.earned += result.earned_points

    return report


# ---------------------------------------------------------------------------
# Criterion evaluators
# ---------------------------------------------------------------------------

def _evaluate_criterion(
    criterion: Criterion,
    analyses: List[Tuple[Path, AnalysisResult]],
    submission_dir: Path,
) -> CriterionResult:
    """Evaluate a single criterion against all available analyses."""

    check = criterion.check

    # file_exists and min_line_count operate on the filesystem, not ASTs
    if check == "file_exists":
        return _check_file_exists(criterion, submission_dir)
    if check == "min_line_count":
        return _check_min_line_count(criterion, analyses)

    # Filter analyses to those matching required_file pattern
    candidates = _filter_analyses(analyses, criterion.required_file)

    for path, analysis in candidates:
        passed = _apply_check(check, criterion.value, analysis)
        if passed:
            return CriterionResult(
                criterion=criterion,
                passed=True,
                earned_points=criterion.points,
                feedback=f"✓ {criterion.description}",
                matched_file=path,
            )

    # Nothing passed
    hint_msg = f"  Hint: {criterion.hint}" if criterion.hint else ""
    return CriterionResult(
        criterion=criterion,
        passed=False,
        earned_points=0,
        feedback=f"✗ {criterion.description}{hint_msg}",
    )


def _apply_check(check: str, value, analysis: AnalysisResult) -> bool:
    """Dispatch a single check type."""
    if check == "inherits_from":
        return analysis.inherits_from(str(value))
    if check == "has_method":
        return analysis.has_method(str(value))
    if check == "has_field":
        return analysis.has_field(str(value))
    if check == "has_using":
        return analysis.has_using(str(value))
    if check == "has_namespace":
        return analysis.has_namespace
    if check == "has_comments":
        return analysis.comments_present
    if check == "has_serialized_field":
        return any(
            f.lower() == str(value).lower()
            for f in analysis.serialized_fields
        )
    if check == "has_attribute":
        return any(str(value).lower() in a.lower() for a in analysis.attributes)
    if check == "contains_pattern":
        return analysis.contains_pattern(str(value), re.IGNORECASE)
    return False


def _filter_analyses(
    analyses: List[Tuple[Path, AnalysisResult]],
    pattern: Optional[str],
) -> List[Tuple[Path, AnalysisResult]]:
    if pattern is None:
        return analyses
    return [
        (p, a)
        for p, a in analyses
        if re.search(pattern, p.name, re.IGNORECASE)
    ]


def _check_file_exists(criterion: Criterion, submission_dir: Path) -> CriterionResult:
    pattern = str(criterion.value or "*.cs")
    matches = list(submission_dir.rglob(pattern))
    if matches:
        return CriterionResult(
            criterion=criterion,
            passed=True,
            earned_points=criterion.points,
            feedback=f"✓ {criterion.description}",
            matched_file=matches[0],
        )
    hint_msg = f"  Hint: {criterion.hint}" if criterion.hint else ""
    return CriterionResult(
        criterion=criterion,
        passed=False,
        earned_points=0,
        feedback=f"✗ {criterion.description}{hint_msg}",
    )


def _check_min_line_count(
    criterion: Criterion,
    analyses: List[Tuple[Path, AnalysisResult]],
) -> CriterionResult:
    minimum = int(criterion.value or 1)
    for path, analysis in analyses:
        non_blank = sum(
            1 for line in analysis.raw_source.splitlines() if line.strip()
        )
        if non_blank >= minimum:
            return CriterionResult(
                criterion=criterion,
                passed=True,
                earned_points=criterion.points,
                feedback=f"✓ {criterion.description} ({non_blank} non-blank lines)",
                matched_file=path,
            )
    hint_msg = f"  Hint: {criterion.hint}" if criterion.hint else ""
    return CriterionResult(
        criterion=criterion,
        passed=False,
        earned_points=0,
        feedback=f"✗ {criterion.description}{hint_msg}",
    )
