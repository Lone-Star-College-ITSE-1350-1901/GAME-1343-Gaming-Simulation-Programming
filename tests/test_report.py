"""Tests for grader.report (report formatting)."""

import json
from pathlib import Path

import pytest

from grader.grader import grade_submission
from grader.report import format_json_report, format_text_report, save_report
from grader.rubric import Rubric

FIXTURES = Path(__file__).parent / "fixtures"
RUBRICS = Path(__file__).parent.parent / "rubrics"


def _make_report(fixture: str, rubric_file: str, tmp_path: Path):
    import shutil
    shutil.copy(FIXTURES / fixture, tmp_path / fixture)
    rubric = Rubric.from_file(RUBRICS / rubric_file)
    return grade_submission(tmp_path, rubric)


class TestTextReport:
    def test_contains_header(self, tmp_path):
        report = _make_report("exercise1_full.cs", "exercise1_hello_world.json", tmp_path)
        text = format_text_report(report)
        assert "GRADE REPORT" in text
        assert "Hello Unity World" in text

    def test_contains_total_line(self, tmp_path):
        report = _make_report("exercise1_full.cs", "exercise1_hello_world.json", tmp_path)
        text = format_text_report(report)
        assert "TOTAL:" in text
        assert "100/100" in text

    def test_contains_letter_grade(self, tmp_path):
        report = _make_report("exercise1_full.cs", "exercise1_hello_world.json", tmp_path)
        text = format_text_report(report)
        assert "Grade: A" in text


class TestJsonReport:
    def test_valid_json(self, tmp_path):
        report = _make_report("exercise1_full.cs", "exercise1_hello_world.json", tmp_path)
        raw = format_json_report(report)
        data = json.loads(raw)
        assert data["exercise_id"] == "exercise1"
        assert data["letter_grade"] == "A"
        assert isinstance(data["criteria"], list)

    def test_criteria_have_required_keys(self, tmp_path):
        report = _make_report("exercise1_full.cs", "exercise1_hello_world.json", tmp_path)
        data = json.loads(format_json_report(report))
        for criterion in data["criteria"]:
            assert "id" in criterion
            assert "passed" in criterion
            assert "earned_points" in criterion
            assert "possible_points" in criterion


class TestSaveReport:
    def test_save_text_report(self, tmp_path):
        report = _make_report("exercise1_full.cs", "exercise1_hello_world.json", tmp_path)
        out_dir = tmp_path / "reports"
        path = save_report(report, out_dir, fmt="text")
        assert path.exists()
        assert path.suffix == ".txt"

    def test_save_json_report(self, tmp_path):
        report = _make_report("exercise1_full.cs", "exercise1_hello_world.json", tmp_path)
        out_dir = tmp_path / "reports"
        path = save_report(report, out_dir, fmt="json")
        assert path.exists()
        assert path.suffix == ".json"
        data = json.loads(path.read_text())
        assert data["exercise_id"] == "exercise1"
