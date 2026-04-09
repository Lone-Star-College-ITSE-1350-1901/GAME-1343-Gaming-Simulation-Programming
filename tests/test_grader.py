"""Tests for grader.grader (the grading engine)."""

import shutil
import tempfile
from pathlib import Path

import pytest

from grader.grader import grade_submission
from grader.rubric import Rubric

FIXTURES = Path(__file__).parent / "fixtures"
RUBRICS = Path(__file__).parent.parent / "rubrics"


def _submission_from_fixture(fixture_name: str, tmp_path: Path) -> Path:
    """Copy a fixture .cs file into a temporary submission directory."""
    src = FIXTURES / fixture_name
    dest = tmp_path / fixture_name
    shutil.copy(src, dest)
    return tmp_path


class TestGradeSubmission:
    # ------------------------------------------------------------------
    # Exercise 1
    # ------------------------------------------------------------------

    def test_exercise1_full_passes(self, tmp_path):
        subdir = _submission_from_fixture("exercise1_full.cs", tmp_path)
        rubric = Rubric.from_file(RUBRICS / "exercise1_hello_world.json")
        report = grade_submission(subdir, rubric)

        assert report.earned == rubric.total_points
        assert report.percentage == 100.0
        assert report.letter_grade == "A"
        assert not report.errors

    def test_exercise1_partial_loses_points(self, tmp_path):
        subdir = _submission_from_fixture("exercise1_partial.cs", tmp_path)
        rubric = Rubric.from_file(RUBRICS / "exercise1_hello_world.json")
        report = grade_submission(subdir, rubric)

        # Partial submission is missing Update() (20 pts) and comments (10 pts)
        assert report.earned < rubric.total_points
        assert report.earned > 0

    def test_exercise1_empty_dir_errors(self, tmp_path):
        rubric = Rubric.from_file(RUBRICS / "exercise1_hello_world.json")
        report = grade_submission(tmp_path, rubric)
        assert report.errors  # should report no .cs files found
        assert report.earned == 0

    def test_exercise1_missing_dir_errors(self, tmp_path):
        rubric = Rubric.from_file(RUBRICS / "exercise1_hello_world.json")
        report = grade_submission(tmp_path / "does_not_exist", rubric)
        assert report.errors

    # ------------------------------------------------------------------
    # Exercise 2
    # ------------------------------------------------------------------

    def test_exercise2_full_passes(self, tmp_path):
        subdir = _submission_from_fixture("exercise2_full.cs", tmp_path)
        rubric = Rubric.from_file(RUBRICS / "exercise2_player_movement.json")
        report = grade_submission(subdir, rubric)

        assert report.earned == rubric.total_points
        assert report.letter_grade == "A"

    # ------------------------------------------------------------------
    # Exercise 3
    # ------------------------------------------------------------------

    def test_exercise3_full_passes(self, tmp_path):
        subdir = _submission_from_fixture("exercise3_full.cs", tmp_path)
        rubric = Rubric.from_file(RUBRICS / "exercise3_score_manager.json")
        report = grade_submission(subdir, rubric)

        assert report.earned == rubric.total_points
        assert report.letter_grade == "A"

    # ------------------------------------------------------------------
    # Grade report properties
    # ------------------------------------------------------------------

    def test_percentage_zero_when_no_points(self, tmp_path):
        rubric = Rubric.from_file(RUBRICS / "exercise1_hello_world.json")
        report = grade_submission(tmp_path, rubric)
        assert report.percentage == 0.0

    def test_letter_grades(self):
        from grader.grader import GradeReport
        cases = [
            (100, 100, "A"),
            (85, 100, "B"),
            (75, 100, "C"),
            (65, 100, "D"),
            (50, 100, "F"),
        ]
        for earned, total, expected in cases:
            r = GradeReport("x", "X", Path("."), total, earned=earned)
            assert r.letter_grade == expected, f"Expected {expected} for {earned}/{total}"

    # ------------------------------------------------------------------
    # Criterion results
    # ------------------------------------------------------------------

    def test_criterion_results_count_matches_rubric(self, tmp_path):
        subdir = _submission_from_fixture("exercise1_full.cs", tmp_path)
        rubric = Rubric.from_file(RUBRICS / "exercise1_hello_world.json")
        report = grade_submission(subdir, rubric)
        assert len(report.criterion_results) == len(rubric.criteria)

    def test_failed_criterion_zero_points(self, tmp_path):
        # exercise1_partial.cs is missing Update
        subdir = _submission_from_fixture("exercise1_partial.cs", tmp_path)
        rubric = Rubric.from_file(RUBRICS / "exercise1_hello_world.json")
        report = grade_submission(subdir, rubric)

        update_results = [
            cr for cr in report.criterion_results
            if cr.criterion.id == "has_update"
        ]
        assert len(update_results) == 1
        assert update_results[0].passed is False
        assert update_results[0].earned_points == 0
