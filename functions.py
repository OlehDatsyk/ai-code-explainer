"""
functions.py

Local implementations of the "tools" exposed to the model through OpenAI
Responses API function calling, plus their JSON schema declarations.

Design:
    - Each tool is a small, pure, deterministic, locally-executed Python
      function (Single Responsibility Principle).
    - The model decides WHEN to call a tool; this module defines WHAT the
      tool does and HOW its inputs/outputs are shaped.
    - `execute_function` is the single dispatch point used by explainer.py,
      so the calling code never needs to know about individual functions.

Tools implemented (as required by the project spec):
    - detect_programming_language: heuristic language detection
    - calculate_complexity: cyclomatic complexity + rough time/space estimate
    - format_explanation_section: normalizes a block of markdown text
    - organize_output_sections: produces a stable ordering for output sections
"""

from __future__ import annotations

import json
import logging
import re
from typing import Any, Callable, Dict, List, Optional

logger = logging.getLogger(__name__)


# --------------------------------------------------------------------------
# Tool schemas (OpenAI Responses API "function" tool definitions)
# --------------------------------------------------------------------------

FUNCTION_SCHEMAS: List[Dict[str, Any]] = [
    {
        "type": "function",
        "name": "detect_programming_language",
        "description": (
            "Detects the programming language of a given source code snippet "
            "using syntax heuristics. Call this first whenever the language is "
            "not already known with high confidence."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "code": {
                    "type": "string",
                    "description": "The raw source code to analyze.",
                }
            },
            "required": ["code"],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "type": "function",
        "name": "calculate_complexity",
        "description": (
            "Calculates an approximate cyclomatic complexity score and a rough "
            "Big-O time/space complexity estimate for a source code snippet, "
            "based on control-flow keyword counts and loop nesting depth."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "code": {
                    "type": "string",
                    "description": "The raw source code to analyze.",
                },
                "language": {
                    "type": "string",
                    "description": "The programming language of the code.",
                },
            },
            "required": ["code", "language"],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "type": "function",
        "name": "format_explanation_section",
        "description": (
            "Cleans and normalizes a block of markdown explanation text: trims "
            "whitespace, collapses excessive blank lines, and returns a word "
            "count. Use before finalizing any long free-text section."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "title": {
                    "type": "string",
                    "description": "The section title, e.g. 'Summary'.",
                },
                "content": {
                    "type": "string",
                    "description": "The raw markdown content of the section.",
                },
            },
            "required": ["title", "content"],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "type": "function",
        "name": "organize_output_sections",
        "description": (
            "Organizes a set of named explanation sections into a single, "
            "stable, ordered list. Call this once, near the end of the "
            "analysis, after all other sections are ready."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "sections": {
                    "type": "array",
                    "description": (
                        "List of section names to order, e.g. "
                        "['summary', 'complexity', 'functions']."
                    ),
                    "items": {"type": "string"},
                }
            },
            "required": ["sections"],
            "additionalProperties": False,
        },
        "strict": True,
    },
]


# --------------------------------------------------------------------------
# Implementation: detect_programming_language
# --------------------------------------------------------------------------

_LANGUAGE_SIGNATURES: Dict[str, List[str]] = {
    "python": ["def ", "import ", "self.", "elif ", "print(", "__init__", "    return"],
    "javascript": ["function ", "const ", "let ", "=>", "console.log", "var "],
    "typescript": ["interface ", ": string", ": number", "export type", "implements "],
    "java": ["public class", "system.out.println", "private ", "void main"],
    "c#": ["using system", "namespace ", "console.writeline", "public class"],
    "c++": ["#include", "std::", "cout <<", "int main("],
    "c": ["#include <stdio.h>", "printf(", "malloc("],
    "go": ["package main", "func main(", "fmt.println"],
    "php": ["<?php", "$_get", "function "],
    "ruby": ["def ", "\nend", "puts "],
    "rust": ["fn main(", "let mut", "println!"],
    "sql": ["select ", "from ", "where ", "insert into"],
    "html": ["<!doctype", "<html", "<div"],
}


def detect_programming_language(code: str) -> Dict[str, Any]:
    """Heuristically detects the programming language of a code snippet.

    This does NOT call any external service; it is a fast, deterministic,
    locally-executed tool the model can invoke via function calling.
    """
    sample = code.lower()
    scores: Dict[str, int] = {}
    for lang, markers in _LANGUAGE_SIGNATURES.items():
        score = sum(1 for marker in markers if marker in sample)
        if score:
            scores[lang] = score

    if not scores:
        return {"language": "unknown", "confidence": 0.0, "scores": {}}

    best_lang = max(scores, key=lambda candidate: scores[candidate])
    total = sum(scores.values())
    confidence = round(scores[best_lang] / total, 2) if total else 0.0
    return {"language": best_lang, "confidence": confidence, "scores": scores}


# --------------------------------------------------------------------------
# Implementation: calculate_complexity
# --------------------------------------------------------------------------

_DECISION_KEYWORDS = re.compile(
    r"\b(if|elif|else if|for|foreach|while|case|catch|except|and|or)\b|(&&|\|\|)"
)
_LOOP_KEYWORDS = ("for", "while", "foreach")


def calculate_complexity(code: str, language: str = "unknown") -> Dict[str, Any]:
    """Estimates cyclomatic complexity and rough Big-O time/space complexity.

    This is intentionally a lightweight heuristic (not a full AST-based
    analysis) so it works uniformly across many languages without needing a
    dedicated parser for each one.
    """
    decision_points = len(_DECISION_KEYWORDS.findall(code.lower()))
    cyclomatic_complexity = decision_points + 1

    max_loop_depth = _estimate_max_loop_depth(code)

    if max_loop_depth >= 3:
        time_complexity = "O(n^3) or worse"
    elif max_loop_depth == 2:
        time_complexity = "O(n^2)"
    elif max_loop_depth == 1:
        time_complexity = "O(n)"
    else:
        time_complexity = "O(1)"

    grows_with_input = any(token in code for token in ("append", "[]", "new ", "push(", "List<"))
    space_complexity = "O(n)" if grows_with_input else "O(1)"

    if cyclomatic_complexity <= 5:
        rating = "low"
    elif cyclomatic_complexity <= 10:
        rating = "moderate"
    else:
        rating = "high"

    return {
        "cyclomatic_complexity": cyclomatic_complexity,
        "estimated_time_complexity": time_complexity,
        "estimated_space_complexity": space_complexity,
        "complexity_rating": rating,
        "loop_nesting_depth": max_loop_depth,
        "language": language,
    }


def _estimate_max_loop_depth(code: str) -> int:
    """Estimates nested loop depth using indentation as a proxy for scope.

    Works reasonably well for indentation-sensitive languages (Python) and
    conventionally-indented brace languages (JS/Java/C++/etc.).
    """
    depth_stack: List[int] = []
    max_depth = 0

    for raw_line in code.splitlines():
        stripped = raw_line.strip()
        if not stripped:
            continue
        indent = len(raw_line) - len(raw_line.lstrip(" \t"))

        # Pop stack entries that are no longer in scope based on indentation.
        while depth_stack and indent <= depth_stack[-1]:
            depth_stack.pop()

        if stripped.startswith(_LOOP_KEYWORDS) or re.match(r"^(for|while)\s*\(", stripped):
            depth_stack.append(indent)
            max_depth = max(max_depth, len(depth_stack))

    return max_depth


# --------------------------------------------------------------------------
# Implementation: format_explanation_section
# --------------------------------------------------------------------------

def format_explanation_section(title: str, content: str) -> Dict[str, Any]:
    """Normalizes whitespace and heading style of a markdown section."""
    normalized_title = title.strip().rstrip(":")
    normalized_content = re.sub(r"\n{3,}", "\n\n", content.strip())
    word_count = len(normalized_content.split())
    return {
        "title": normalized_title,
        "content": normalized_content,
        "word_count": word_count,
    }


# --------------------------------------------------------------------------
# Implementation: organize_output_sections
# --------------------------------------------------------------------------

_DEFAULT_SECTION_ORDER = [
    "summary",
    "line_by_line",
    "functions",
    "classes",
    "complexity",
    "potential_bugs",
    "improvements",
]


def organize_output_sections(sections: List[str]) -> Dict[str, Any]:
    """Returns a stable, de-duplicated ordering for the given section names."""
    normalized = [s.strip().lower().replace(" ", "_") for s in sections]
    ordered = [s for s in _DEFAULT_SECTION_ORDER if s in normalized]
    ordered += [s for s in normalized if s not in ordered]
    return {"ordered_sections": ordered}


# --------------------------------------------------------------------------
# Dispatcher used by explainer.py
# --------------------------------------------------------------------------

_FUNCTION_REGISTRY: Dict[str, Callable[..., Dict[str, Any]]] = {
    "detect_programming_language": detect_programming_language,
    "calculate_complexity": calculate_complexity,
    "format_explanation_section": format_explanation_section,
    "organize_output_sections": organize_output_sections,
}


def execute_function(name: str, arguments_json: Optional[str]) -> str:
    """Executes a registered local function by name with JSON-encoded arguments.

    Args:
        name: The tool/function name requested by the model.
        arguments_json: A JSON-encoded string of keyword arguments.

    Returns:
        A JSON-encoded string result suitable for a `function_call_output`
        item sent back to the Responses API. Errors are captured and
        returned as a JSON payload rather than raised, so a single bad tool
        call never crashes the whole request.
    """
    handler = _FUNCTION_REGISTRY.get(name)
    if handler is None:
        logger.error("Unknown function requested by model: %s", name)
        return json.dumps({"error": f"Unknown function '{name}'"})

    try:
        arguments: Dict[str, Any] = json.loads(arguments_json) if arguments_json else {}
        result = handler(**arguments)
        return json.dumps(result)
    except TypeError as exc:
        logger.exception("Bad arguments for function %s", name)
        return json.dumps({"error": f"Invalid arguments for '{name}': {exc}"})
    except Exception as exc:  # noqa: BLE001 - a tool call must never crash the request
        logger.exception("Error executing function %s", name)
        return json.dumps({"error": f"Execution error in '{name}': {exc}"})
