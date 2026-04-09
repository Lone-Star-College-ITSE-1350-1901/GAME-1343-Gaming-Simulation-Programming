"""Tests for grader.csharp_analyzer."""

from pathlib import Path

import pytest

from grader.csharp_analyzer import analyze_file, analyze_source

FIXTURES = Path(__file__).parent / "fixtures"


# ---------------------------------------------------------------------------
# analyze_source
# ---------------------------------------------------------------------------

class TestAnalyzeSource:
    def test_detects_using_directive(self):
        src = "using UnityEngine;\npublic class Foo : MonoBehaviour {}"
        result = analyze_source(src)
        assert "UnityEngine" in result.using_directives

    def test_detects_base_class(self):
        src = "using UnityEngine;\npublic class Player : MonoBehaviour {}"
        result = analyze_source(src)
        assert result.inherits_from("MonoBehaviour")

    def test_detects_multiple_using(self):
        src = "using UnityEngine;\nusing System.Collections;\npublic class X {}"
        result = analyze_source(src)
        assert "UnityEngine" in result.using_directives
        assert "System.Collections" in result.using_directives

    def test_detects_method(self):
        src = (
            "using UnityEngine;\n"
            "public class Foo : MonoBehaviour {\n"
            "    void Start() {}\n"
            "    void Update() {}\n"
            "}"
        )
        result = analyze_source(src)
        assert result.has_method("Start")
        assert result.has_method("Update")

    def test_has_method_case_insensitive(self):
        src = "public class Foo { void AddScore(int pts) {} }"
        result = analyze_source(src)
        assert result.has_method("addscore")

    def test_detects_namespace(self):
        src = "namespace MyGame { public class Foo {} }"
        result = analyze_source(src)
        assert result.has_namespace is True

    def test_no_namespace(self):
        src = "public class Foo {}"
        result = analyze_source(src)
        assert result.has_namespace is False

    def test_detects_comments(self):
        src = "// A comment\npublic class Foo {}"
        result = analyze_source(src)
        assert result.comments_present is True

    def test_no_comments(self):
        src = "public class Foo {}"
        result = analyze_source(src)
        assert result.comments_present is False

    def test_detects_serialized_field(self):
        src = "[SerializeField] private float speed = 5f;"
        result = analyze_source(src)
        assert "speed" in result.serialized_fields

    def test_contains_pattern(self):
        src = 'Debug.Log("Hello!");'
        result = analyze_source(src)
        assert result.contains_pattern(r"Debug\.Log\s*\(")
        assert not result.contains_pattern(r"Debug\.DrawLine")

    def test_block_comment_stripped_for_analysis(self):
        # The word MonoBehaviour appears only inside a block comment; should
        # NOT be picked up as a base class.
        src = "/* public class X : MonoBehaviour {} */ public class Y {}"
        result = analyze_source(src)
        assert not result.inherits_from("MonoBehaviour")


# ---------------------------------------------------------------------------
# analyze_file (fixture files)
# ---------------------------------------------------------------------------

class TestAnalyzeFile:
    def test_exercise1_full(self):
        result = analyze_file(FIXTURES / "exercise1_full.cs")
        assert result.inherits_from("MonoBehaviour")
        assert result.has_method("Start")
        assert result.has_method("Update")
        assert result.has_using("UnityEngine")
        assert result.comments_present

    def test_exercise1_partial(self):
        result = analyze_file(FIXTURES / "exercise1_partial.cs")
        assert result.inherits_from("MonoBehaviour")
        assert result.has_method("Start")
        assert not result.has_method("Update")

    def test_exercise2_full(self):
        result = analyze_file(FIXTURES / "exercise2_full.cs")
        assert result.inherits_from("MonoBehaviour")
        assert result.has_using("UnityEngine")
        assert result.contains_pattern(r"Input\.GetAxis\(")
        assert result.contains_pattern(r"transform\.Translate\(")
        assert result.contains_pattern(r"Time\.deltaTime")

    def test_exercise3_full(self):
        result = analyze_file(FIXTURES / "exercise3_full.cs")
        assert result.inherits_from("MonoBehaviour")
        assert result.has_namespace
        assert result.contains_pattern(r"void\s+AddScore\s*\(")
        assert result.contains_pattern(r"void\s+ResetScore\s*\(")
        assert result.contains_pattern(r"static\s+\w+\s+instance")
