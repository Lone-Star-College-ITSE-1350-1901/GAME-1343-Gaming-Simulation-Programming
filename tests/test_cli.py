"""Tests for grader.cli (command-line interface)."""

import json
import shutil
from pathlib import Path

import pytest

from grader.cli import main

FIXTURES = Path(__file__).parent / "fixtures"
RUBRICS = Path(__file__).parent.parent / "rubrics"


class TestCLIGrade:
    def test_grade_full_submission_exits_0(self, tmp_path):
        shutil.copy(FIXTURES / "exercise1_full.cs", tmp_path / "exercise1_full.cs")
        ret = main([
            "grade",
            str(tmp_path),
            str(RUBRICS / "exercise1_hello_world.json"),
        ])
        assert ret == 0

    def test_grade_empty_dir_exits_nonzero(self, tmp_path):
        ret = main([
            "grade",
            str(tmp_path),
            str(RUBRICS / "exercise1_hello_world.json"),
        ])
        # Empty dir → 0 earned → <60% → exit code 2
        assert ret == 2

    def test_missing_rubric_exits_1(self, tmp_path):
        ret = main([
            "grade",
            str(tmp_path),
            str(tmp_path / "nonexistent.json"),
        ])
        assert ret == 1

    def test_missing_submission_exits_1(self, tmp_path):
        ret = main([
            "grade",
            str(tmp_path / "nonexistent"),
            str(RUBRICS / "exercise1_hello_world.json"),
        ])
        assert ret == 1

    def test_json_format_produces_valid_json(self, tmp_path, capsys):
        shutil.copy(FIXTURES / "exercise1_full.cs", tmp_path / "exercise1_full.cs")
        main([
            "grade",
            str(tmp_path),
            str(RUBRICS / "exercise1_hello_world.json"),
            "--format", "json",
        ])
        captured = capsys.readouterr()
        data = json.loads(captured.out)
        assert data["exercise_id"] == "exercise1"

    def test_save_output_creates_file(self, tmp_path):
        shutil.copy(FIXTURES / "exercise1_full.cs", tmp_path / "exercise1_full.cs")
        reports_dir = tmp_path / "reports"
        main([
            "grade",
            str(tmp_path),
            str(RUBRICS / "exercise1_hello_world.json"),
            "--output", str(reports_dir),
        ])
        assert (reports_dir / "exercise1_grade.txt").exists()


class TestCLIListRubrics:
    def test_list_rubrics_exits_0(self):
        ret = main([
            "list-rubrics",
            "--rubrics-dir", str(RUBRICS),
        ])
        assert ret == 0

    def test_list_rubrics_missing_dir_exits_1(self, tmp_path):
        ret = main([
            "list-rubrics",
            "--rubrics-dir", str(tmp_path / "nonexistent"),
        ])
        assert ret == 1
