# GAME-1343 Gaming & Simulation Programming

C# and Unity exercises for GAME-1343 Gaming & Simulation Programming.

This repository also includes an **automated grading agent** that evaluates
student C# Unity submissions against structured rubrics — without requiring
the Unity editor or a C# compiler.

---

## Grading Agent

The grader is a Python command-line tool that:

* Parses C# source files using lightweight regex-based static analysis.
* Evaluates each file against an exercise rubric (JSON).
* Outputs a human-readable **text** or machine-readable **JSON** grade report.
* Returns exit code `0` (pass ≥ 60 %), `2` (fail < 60 %), or `1` (error).

### Requirements

Python 3.8 or later — no Unity or .NET installation needed.

```bash
pip install -r requirements.txt   # installs pytest for running tests
```

### Quick Start

```bash
# Grade a single .cs file
python -m grader grade MyScript.cs rubrics/exercise1_hello_world.json

# Grade a directory of .cs files
python -m grader grade submissions/alice/ rubrics/exercise2_player_movement.json

# Save a JSON report
python -m grader grade submissions/alice/ rubrics/exercise3_score_manager.json \
    --output reports/ --format json

# List available rubrics
python -m grader list-rubrics
```

### Available Exercises & Rubrics

| File | Exercise | Points |
|---|---|---|
| `rubrics/exercise1_hello_world.json` | Hello Unity World | 100 |
| `rubrics/exercise2_player_movement.json` | Player Movement Controller | 100 |
| `rubrics/exercise3_score_manager.json` | Score Manager | 100 |

See `exercises/exercise*/README.md` for full exercise instructions and starter code.

### Rubric Check Types

| Check type | What it tests |
|---|---|
| `file_exists` | Submission contains a file matching a glob pattern |
| `inherits_from` | A class inherits from a given base (e.g. `MonoBehaviour`) |
| `has_method` | A method with the given name exists |
| `has_field` | A field with the given name exists |
| `has_using` | A `using` directive is present |
| `has_namespace` | Code is wrapped in a `namespace` |
| `has_comments` | At least one `//` or `/* */` comment exists |
| `has_serialized_field` | A `[SerializeField]` attribute decorates the named field |
| `has_attribute` | A given attribute string is present |
| `contains_pattern` | A regex pattern matches anywhere in the source |
| `min_line_count` | Non-blank line count meets a minimum threshold |

Example criterion:

```json
{
    "id": "has_update",
    "description": "Update() method is defined",
    "points": 20,
    "check": "has_method",
    "value": "Update",
    "hint": "Add: void Update() { ... }"
}
```

### Running Tests

```bash
python -m pytest tests/ -v
```

---

## Repository Structure

```
grader/               Grading agent Python package
  csharp_analyzer.py  Static C# code analyzer
  rubric.py           Rubric data model and loader
  grader.py           Core grading engine
  report.py           Text and JSON report formatter
  cli.py              Command-line interface
rubrics/              Exercise rubrics (JSON)
exercises/            Exercise instructions and starter code
  exercise1/README.md Hello Unity World
  exercise2/README.md Player Movement Controller
  exercise3/README.md Score Manager
tests/                Pytest test suite
  fixtures/           Sample C# submissions used in tests
```
