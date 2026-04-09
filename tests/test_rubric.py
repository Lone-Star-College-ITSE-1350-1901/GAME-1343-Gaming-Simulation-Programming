"""Tests for grader.rubric."""

import json
import tempfile
from pathlib import Path

import pytest

from grader.rubric import Criterion, Rubric, SUPPORTED_CHECKS

RUBRICS_DIR = Path(__file__).parent.parent / "rubrics"


class TestCriterion:
    def test_valid_check_accepted(self):
        c = Criterion(
            id="test",
            description="Test",
            points=10,
            check="inherits_from",
            value="MonoBehaviour",
        )
        assert c.check == "inherits_from"

    def test_invalid_check_raises(self):
        with pytest.raises(ValueError, match="Unknown check type"):
            Criterion(id="x", description="x", points=5, check="unknown_check")

    def test_all_supported_checks_accepted(self):
        for check in SUPPORTED_CHECKS:
            c = Criterion(id=check, description=check, points=1, check=check, value="x")
            assert c.check == check


class TestRubricFromDict:
    def _minimal_rubric_dict(self):
        return {
            "exercise_id": "test1",
            "title": "Test Exercise",
            "description": "A test rubric",
            "total_points": 50,
            "criteria": [
                {
                    "id": "c1",
                    "description": "Has Start",
                    "points": 20,
                    "check": "has_method",
                    "value": "Start",
                    "hint": "Add void Start()",
                },
                {
                    "id": "c2",
                    "description": "Has namespace",
                    "points": 30,
                    "check": "has_namespace",
                },
            ],
        }

    def test_basic_load(self):
        rubric = Rubric.from_dict(self._minimal_rubric_dict())
        assert rubric.exercise_id == "test1"
        assert rubric.title == "Test Exercise"
        assert rubric.total_points == 50
        assert len(rubric.criteria) == 2

    def test_criteria_parsed(self):
        rubric = Rubric.from_dict(self._minimal_rubric_dict())
        assert rubric.criteria[0].check == "has_method"
        assert rubric.criteria[0].value == "Start"
        assert rubric.criteria[1].check == "has_namespace"

    def test_from_file(self, tmp_path):
        data = self._minimal_rubric_dict()
        rubric_file = tmp_path / "rubric.json"
        rubric_file.write_text(json.dumps(data))
        rubric = Rubric.from_file(rubric_file)
        assert rubric.exercise_id == "test1"


class TestBuiltinRubrics:
    @pytest.mark.parametrize("rubric_file", list(RUBRICS_DIR.glob("*.json")))
    def test_builtin_rubric_loads(self, rubric_file):
        rubric = Rubric.from_file(rubric_file)
        assert rubric.exercise_id
        assert rubric.total_points > 0
        assert len(rubric.criteria) > 0

    @pytest.mark.parametrize("rubric_file", list(RUBRICS_DIR.glob("*.json")))
    def test_builtin_rubric_points_sum(self, rubric_file):
        rubric = Rubric.from_file(rubric_file)
        total = sum(c.points for c in rubric.criteria)
        assert total == rubric.total_points, (
            f"{rubric_file.name}: criteria points ({total}) "
            f"!= total_points ({rubric.total_points})"
        )
