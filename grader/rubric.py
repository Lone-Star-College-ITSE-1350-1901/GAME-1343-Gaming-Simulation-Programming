"""Rubric loader for GAME-1343 grading.

A rubric is stored as a JSON file with the following top-level structure::

    {
        "exercise_id":   "exercise1",
        "title":         "Hello Unity World",
        "description":   "...",
        "total_points":  100,
        "criteria": [
            {
                "id":          "inherits_monobehaviour",
                "description": "Class inherits from MonoBehaviour",
                "points":      20,
                "check":       "inherits_from",
                "value":       "MonoBehaviour"
            },
            ...
        ]
    }

Supported ``check`` types
--------------------------
``inherits_from``       value = base class name
``has_method``          value = method name
``has_field``           value = field name
``has_using``           value = namespace string (e.g. "UnityEngine")
``has_namespace``       value ignored – checks that a namespace declaration is present
``has_comments``        value ignored – checks that comments are present
``has_serialized_field``value = field name
``has_attribute``       value = attribute text (partial match)
``contains_pattern``    value = regex pattern applied to raw source
``file_exists``         value = filename / glob pattern relative to submission root
``min_line_count``      value = integer minimum number of non-blank lines
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional


SUPPORTED_CHECKS = {
    "inherits_from",
    "has_method",
    "has_field",
    "has_using",
    "has_namespace",
    "has_comments",
    "has_serialized_field",
    "has_attribute",
    "contains_pattern",
    "file_exists",
    "min_line_count",
}


@dataclass
class Criterion:
    id: str
    description: str
    points: int
    check: str
    value: Any = None
    hint: str = ""
    required_file: Optional[str] = None  # restrict to a specific filename pattern

    def __post_init__(self) -> None:
        if self.check not in SUPPORTED_CHECKS:
            raise ValueError(
                f"Unknown check type '{self.check}' in criterion '{self.id}'. "
                f"Supported: {sorted(SUPPORTED_CHECKS)}"
            )


@dataclass
class Rubric:
    exercise_id: str
    title: str
    description: str
    total_points: int
    criteria: List[Criterion] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Rubric":
        criteria = [
            Criterion(
                id=c["id"],
                description=c["description"],
                points=int(c["points"]),
                check=c["check"],
                value=c.get("value"),
                hint=c.get("hint", ""),
                required_file=c.get("required_file"),
            )
            for c in data.get("criteria", [])
        ]
        return cls(
            exercise_id=data["exercise_id"],
            title=data["title"],
            description=data.get("description", ""),
            total_points=int(data["total_points"]),
            criteria=criteria,
        )

    @classmethod
    def from_file(cls, path: Path) -> "Rubric":
        with path.open(encoding="utf-8") as fh:
            data = json.load(fh)
        return cls.from_dict(data)
