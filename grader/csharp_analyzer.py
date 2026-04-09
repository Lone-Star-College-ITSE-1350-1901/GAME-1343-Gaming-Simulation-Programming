"""Lightweight static analyzer for C# Unity exercise submissions.

Uses regular-expression heuristics to detect code constructs without
requiring a full C# compiler or the Unity runtime.  This is intentionally
simple so that it runs anywhere Python 3.8+ is available.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional


# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------

@dataclass
class AnalysisResult:
    """Summary of what the analyzer found in a single C# source file."""

    filepath: Path
    classes: List[str] = field(default_factory=list)
    base_classes: Dict[str, str] = field(default_factory=dict)
    methods: List[str] = field(default_factory=list)
    fields: List[str] = field(default_factory=list)
    properties: List[str] = field(default_factory=list)
    using_directives: List[str] = field(default_factory=list)
    has_namespace: bool = False
    comments_present: bool = False
    serialized_fields: List[str] = field(default_factory=list)
    attributes: List[str] = field(default_factory=list)
    raw_source: str = ""

    # Convenience helpers ---------------------------------------------------

    def inherits_from(self, base: str) -> bool:
        """Return True if any class in the file inherits from *base*."""
        return base in self.base_classes.values()

    def has_method(self, name: str) -> bool:
        """Case-insensitive method name lookup."""
        return any(m.lower() == name.lower() for m in self.methods)

    def has_field(self, name: str) -> bool:
        return any(f.lower() == name.lower() for f in self.fields)

    def has_using(self, directive: str) -> bool:
        return directive in self.using_directives

    def contains_pattern(self, pattern: str, flags: int = 0) -> bool:
        """Return True if *pattern* matches anywhere in the raw source."""
        return bool(re.search(pattern, self.raw_source, flags))


# ---------------------------------------------------------------------------
# Analyzer
# ---------------------------------------------------------------------------

# Patterns compiled once at module load
_RE_USING = re.compile(r"^\s*using\s+([\w.]+)\s*;", re.MULTILINE)
_RE_NAMESPACE = re.compile(r"\bnamespace\s+[\w.]+", re.MULTILINE)
_RE_CLASS = re.compile(
    r"\b(?:public|internal|private|protected)?\s*(?:sealed\s+|abstract\s+|static\s+)?"
    r"class\s+(\w+)"
    r"(?:\s*:\s*([\w,\s<>]+?))?(?:\s*\{|$|\n)",
    re.MULTILINE,
)
_RE_METHOD = re.compile(
    r"""
    (?:^|(?<=\s)|(?<=[{;]))        # preceded by line-start, whitespace, { or ;
    (?:(?:public|private|protected|internal|static|virtual|override|
         abstract|new|async|sealed|partial)\s+)*   # zero or more modifiers
    (?:void|bool|int|float|double|long|byte|char|string|[\w<>\[\]]+)  # return type
    \s+
    (\w+)                          # method name  ← captured
    \s*\(                          # opening paren
    """,
    re.VERBOSE | re.MULTILINE,
)
_RE_FIELD = re.compile(
    r"""
    (?:(?:public|private|protected|internal|static|readonly|const|
         volatile)\s+)+
    [\w<>\[\]?,\s]+\s+   # type
    (\w+)                # name  ← captured
    \s*(?:=|;|\n)
    """,
    re.VERBOSE | re.MULTILINE,
)
_RE_PROPERTY = re.compile(
    r"""
    (?:(?:public|private|protected|internal|static|virtual|override|
         abstract|new)\s+)+
    [\w<>\[\]?,\s]+\s+   # type
    (\w+)                # name  ← captured
    \s*\{.*?(?:get|set)
    """,
    re.VERBOSE | re.DOTALL,
)
_RE_SERIALIZED = re.compile(
    r"\[SerializeField\]\s*(?:private\s+)?[\w<>\[\]]+\s+(\w+)",
    re.MULTILINE,
)
_RE_ATTRIBUTE = re.compile(r"\[(\w[\w.,\s<>()\[\]]*?)\]", re.MULTILINE)
_RE_COMMENT = re.compile(r"//|/\*")


def analyze_file(path: Path) -> AnalysisResult:
    """Analyze a single .cs file and return an :class:`AnalysisResult`."""
    source = path.read_text(encoding="utf-8", errors="replace")
    return analyze_source(source, filepath=path)


def analyze_source(source: str, filepath: Optional[Path] = None) -> AnalysisResult:
    """Analyze C# source given as a string."""
    result = AnalysisResult(
        filepath=filepath or Path("<string>"),
        raw_source=source,
    )

    # Remove block comments to simplify subsequent patterns
    clean = re.sub(r"/\*.*?\*/", " ", source, flags=re.DOTALL)
    # Remove single-line comments
    clean = re.sub(r"//[^\n]*", " ", clean)

    result.using_directives = _RE_USING.findall(clean)
    result.has_namespace = bool(_RE_NAMESPACE.search(clean))
    result.comments_present = bool(_RE_COMMENT.search(source))

    for m in _RE_CLASS.finditer(clean):
        class_name = m.group(1)
        bases_raw = m.group(2) or ""
        result.classes.append(class_name)
        if bases_raw.strip():
            # Take first base (may include interfaces but we record the first)
            bases = [b.strip() for b in bases_raw.split(",") if b.strip()]
            if bases:
                result.base_classes[class_name] = bases[0]

    result.methods = list(dict.fromkeys(_RE_METHOD.findall(clean)))
    result.fields = list(dict.fromkeys(_RE_FIELD.findall(clean)))
    result.properties = list(dict.fromkeys(_RE_PROPERTY.findall(clean)))
    result.serialized_fields = _RE_SERIALIZED.findall(source)
    result.attributes = _RE_ATTRIBUTE.findall(clean)

    return result
