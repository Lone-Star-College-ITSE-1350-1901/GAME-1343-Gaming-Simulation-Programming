"""Command-line interface for the GAME-1343 grading agent.

Usage
-----
    python -m grader grade <submission_dir> <rubric_file> [options]

Examples
--------
    # Grade exercise1 submission and print a text report
    python -m grader grade ./submissions/alice rubrics/exercise1_hello_world.json

    # Save a JSON report to ./reports/
    python -m grader grade ./submissions/alice rubrics/exercise1_hello_world.json \\
        --output reports/ --format json

    # Grade a single file
    python -m grader grade ./submissions/alice/HelloWorld.cs \\
        rubrics/exercise1_hello_world.json
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .grader import grade_submission
from .report import format_json_report, format_text_report, save_report
from .rubric import Rubric


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="grader",
        description="GAME-1343 C# / Unity exercise grader",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # ---- grade sub-command -------------------------------------------------
    grade_parser = sub.add_parser(
        "grade",
        help="Grade a student submission against a rubric.",
    )
    grade_parser.add_argument(
        "submission",
        type=Path,
        help="Path to the student submission (directory or single .cs file).",
    )
    grade_parser.add_argument(
        "rubric",
        type=Path,
        help="Path to the exercise rubric JSON file.",
    )
    grade_parser.add_argument(
        "--output",
        "-o",
        type=Path,
        default=None,
        metavar="DIR",
        help="Directory to write the grade report (optional).",
    )
    grade_parser.add_argument(
        "--format",
        "-f",
        choices=["text", "json"],
        default="text",
        help="Output format (default: text).",
    )

    # ---- list-rubrics sub-command ------------------------------------------
    list_parser = sub.add_parser(
        "list-rubrics",
        help="List all rubric files in the rubrics directory.",
    )
    list_parser.add_argument(
        "--rubrics-dir",
        type=Path,
        default=Path(__file__).parent.parent / "rubrics",
        help="Directory containing rubric JSON files.",
    )

    return parser


def cmd_grade(args: argparse.Namespace) -> int:
    submission_path: Path = args.submission
    rubric_path: Path = args.rubric

    # Validate paths
    if not rubric_path.exists():
        print(f"ERROR: Rubric file not found: {rubric_path}", file=sys.stderr)
        return 1
    if not submission_path.exists():
        print(f"ERROR: Submission path not found: {submission_path}", file=sys.stderr)
        return 1

    # Load rubric
    try:
        rubric = Rubric.from_file(rubric_path)
    except Exception as exc:  # noqa: BLE001
        print(f"ERROR: Failed to load rubric: {exc}", file=sys.stderr)
        return 1

    # If the submission is a single file, put it in a temp-like directory view
    if submission_path.is_file():
        submission_dir = submission_path.parent
    else:
        submission_dir = submission_path

    # Grade
    report = grade_submission(submission_dir, rubric)

    # Format
    if args.format == "json":
        output = format_json_report(report)
    else:
        output = format_text_report(report)

    print(output)

    # Optionally save
    if args.output:
        saved = save_report(report, args.output, fmt=args.format)
        print(f"\nReport saved to: {saved}", file=sys.stderr)

    # Exit 0 = passing grade (>=60%), exit 2 = failing grade (<60%).
    # Exit 1 is reserved for tool/configuration errors (see error paths above).
    return 0 if report.percentage >= 60 else 2


def cmd_list_rubrics(args: argparse.Namespace) -> int:
    rubrics_dir: Path = args.rubrics_dir
    if not rubrics_dir.exists():
        print(f"ERROR: Rubrics directory not found: {rubrics_dir}", file=sys.stderr)
        return 1

    rubric_files = sorted(rubrics_dir.glob("*.json"))
    if not rubric_files:
        print("No rubric files found.", file=sys.stderr)
        return 0

    print(f"Available rubrics in {rubrics_dir}:\n")
    for f in rubric_files:
        try:
            rubric = Rubric.from_file(f)
            print(f"  {f.name:<45} {rubric.title} ({rubric.total_points} pts)")
        except Exception as exc:  # noqa: BLE001
            print(f"  {f.name:<45} (error: {exc})")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "grade":
        return cmd_grade(args)
    if args.command == "list-rubrics":
        return cmd_list_rubrics(args)

    parser.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
