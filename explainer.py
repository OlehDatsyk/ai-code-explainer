"""
explainer.py

Core service layer responsible for all interaction with the OpenAI
Responses API.

This single module demonstrates every required capability:
    - Responses API      -> client.responses.create / .parse / .stream
    - System Prompt      -> SYSTEM_PROMPT sent as the first conversation item
    - Temperature        -> config.openai_temperature passed to every call
    - Function Calling   -> FUNCTION_SCHEMAS + local execution loop
    - Structured Output  -> CodeAnalysis Pydantic model via responses.parse
    - Streaming          -> stream_narrative_explanation() via responses.stream
"""

from __future__ import annotations

import logging
from typing import Any, Generator, List, Optional

from openai import OpenAI
from pydantic import BaseModel, Field

from config import Config
from functions import FUNCTION_SCHEMAS, execute_function

logger = logging.getLogger(__name__)


# --------------------------------------------------------------------------
# Structured output schema
# --------------------------------------------------------------------------
# These Pydantic models define the exact JSON shape the model must return.
# The Responses API enforces this schema server-side (Structured Output),
# so `response.output_parsed` is guaranteed to match this shape or the SDK
# raises, rather than returning free-form / malformed JSON.

class LineExplanation(BaseModel):
    line_number: int = Field(description="1-based line number in the submitted code")
    code: str = Field(description="The exact source line being explained")
    explanation: str = Field(description="Plain-language explanation of that line")


class FunctionInfo(BaseModel):
    name: str = Field(description="Function name as written in the code")
    signature: str = Field(description="Function signature as written in the code")
    description: str = Field(description="What the function does, its parameters, and its return value")


class ClassInfo(BaseModel):
    name: str = Field(description="Class name as written in the code")
    description: str = Field(description="The class's responsibility and its key methods/attributes")


class ComplexityAnalysis(BaseModel):
    cyclomatic_complexity: int = Field(description="Estimated cyclomatic complexity")
    time_complexity: str = Field(description="Estimated Big-O time complexity, e.g. 'O(n^2)'")
    space_complexity: str = Field(description="Estimated Big-O space complexity, e.g. 'O(n)'")
    rating: str = Field(description="One of: low, moderate, high")
    explanation: str = Field(description="Why the complexity was rated this way")


class CodeAnalysis(BaseModel):
    language: str = Field(description="Detected or confirmed programming language")
    summary: str = Field(description="A short high-level summary of what the code does")
    line_by_line: List[LineExplanation] = Field(description="Explanation of every meaningful line")
    functions: List[FunctionInfo] = Field(description="Every top-level function found in the code")
    classes: List[ClassInfo] = Field(description="Every top-level class found in the code")
    complexity: ComplexityAnalysis
    potential_bugs: List[str] = Field(description="Realistic potential bugs or edge cases")
    improvements: List[str] = Field(description="Concrete, actionable suggested improvements")


SYSTEM_PROMPT = """You are Senior Code Explainer AI, an expert software engineer \
and meticulous code reviewer with deep, practical knowledge of many \
programming languages, algorithms, and software design principles.

Given a source code snippet, you must:
1. Determine its programming language (use the detect_programming_language \
   tool unless the user has already confirmed the language with high confidence).
2. Analyze its structure, correctness, and complexity (use the \
   calculate_complexity tool to ground your complexity estimate).
3. Produce a precise, technically accurate, beginner-friendly explanation.

Rules you must always follow:
- Be precise and technically correct. Never invent behavior the code does not have.
- Line-by-line explanations must cover every meaningful line of code \
  (pure blank lines can be skipped).
- Identify every top-level function and class defined in the code.
- Always report cyclomatic complexity and a realistic time/space complexity estimate.
- Proactively list realistic potential bugs, edge cases, or failure modes, \
  even subtle ones (off-by-one errors, null/None handling, race conditions, \
  unclosed resources, type coercion issues, etc.).
- Suggest concrete, actionable improvements covering readability, performance, \
  security, and maintainability.
- Keep the tone professional, clear, and encouraging, as a senior engineer \
  mentoring a junior developer.
"""


class CodeExplainerService:
    """Encapsulates all interaction with the OpenAI Responses API.

    Depends only on `Config` and an optional injected `OpenAI` client
    (Dependency Inversion), which makes this class straightforward to
    unit-test with a fake/mock client.
    """

    def __init__(self, config: Config, client: Optional[OpenAI] = None) -> None:
        self._config = config
        self._client = client or OpenAI(api_key=config.openai_api_key)

    # ------------------------------------------------------------------
    # Structured analysis: function calling -> structured output
    # ------------------------------------------------------------------

    def analyze_code(self, code: str, language_hint: str = "") -> CodeAnalysis:
        """Runs the function-calling loop, then requests a final response
        that strictly conforms to the `CodeAnalysis` structured schema.

        Raises:
            RuntimeError: if the model does not return a parsable structured response.
            Exception: any underlying OpenAI SDK exception is propagated to the caller,
                which is responsible for translating it into an HTTP error.
        """
        conversation: List[dict[str, Any]] = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": self._build_analysis_prompt(code, language_hint)},
        ]

        conversation = self._run_function_calling_loop(conversation)

        logger.info("Requesting structured analysis (model=%s)", self._config.openai_model)
        response = self._client.responses.parse(
            model=self._config.openai_model,
            input=conversation,
            temperature=self._config.openai_temperature,
            text_format=CodeAnalysis,
        )

        parsed = response.output_parsed
        if parsed is None:
            raise RuntimeError("The model did not return a parsable structured response.")
        return parsed

    def _run_function_calling_loop(
        self, conversation: List[dict[str, Any]], max_iterations: int = 6
    ) -> List[dict[str, Any]]:
        """Repeatedly calls the Responses API, executing any tool calls the
        model requests locally, and feeding the results back into the
        conversation, until the model stops requesting tools or the
        iteration cap is reached (a safety net against infinite loops).
        """
        for iteration in range(max_iterations):
            response = self._client.responses.create(
                model=self._config.openai_model,
                input=conversation,
                temperature=self._config.openai_temperature,
                tools=FUNCTION_SCHEMAS,
                tool_choice="auto",
            )

            function_calls = [
                item for item in response.output if getattr(item, "type", None) == "function_call"
            ]

            # Persist the model's turn (text + any function_call items).
            conversation.append({"role": "assistant", "content": response.output})

            if not function_calls:
                logger.debug("Tool loop finished after %d iteration(s)", iteration + 1)
                break

            for call in function_calls:
                logger.info("Executing tool call: %s(%s)", call.name, call.arguments)
                result_json = execute_function(call.name, call.arguments)
                conversation.append(
                    {
                        "type": "function_call_output",
                        "call_id": call.call_id,
                        "output": result_json,
                    }
                )
        else:
            logger.warning("Function calling loop reached max_iterations=%d", max_iterations)

        return conversation

    # ------------------------------------------------------------------
    # Streaming narrative explanation
    # ------------------------------------------------------------------

    def stream_narrative_explanation(self, code: str, language: str) -> Generator[str, None, None]:
        """Streams a human-readable, markdown-formatted narrative explanation
        of the code, chunk by chunk, using Responses API streaming.

        Yields:
            Successive text deltas as they arrive from the model.
        """
        prompt = (
            f"Write a clear, well-structured markdown explanation of the following "
            f"{language} code for a developer who is new to this codebase. "
            f"Use headings and bullet points, and reference short excerpts where "
            f"helpful, but do not repeat the entire source verbatim.\n\n"
            f"```{language}\n{code}\n```"
        )

        with self._client.responses.stream(
            model=self._config.openai_model,
            input=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            temperature=self._config.openai_temperature,
        ) as stream:
            for event in stream:
                if event.type == "response.output_text.delta":
                    yield event.delta
                elif event.type == "response.error":
                    logger.error("Streaming error event received: %s", event.error)
                    raise RuntimeError(str(event.error))
            # Ensures the stream is fully consumed / finalized and surfaces
            # any exception that occurred during generation.
            stream.until_done()

    @staticmethod
    def _build_analysis_prompt(code: str, language_hint: str) -> str:
        hint_line = (
            f"The user believes the language is: {language_hint}.\n"
            if language_hint
            else "The user did not specify the language; detect it yourself.\n"
        )
        return (
            f"{hint_line}"
            f"Analyze the following source code and produce a full structured analysis "
            f"covering summary, line-by-line explanation, functions, classes, complexity, "
            f"potential bugs, and improvements.\n\n"
            f"```\n{code}\n```"
        )
