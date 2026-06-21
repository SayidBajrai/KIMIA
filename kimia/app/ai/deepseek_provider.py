"""
DeepSeek AI Provider
~~~~~~~~~~~~~~~~~~~~~~

OpenAI-compatible provider for DeepSeek's API.
Uses the standard OpenAI Python SDK with a custom base URL.
"""

import re
from typing import Any

from openai import OpenAI

_DEFAULT_SYSTEM_PROMPT = "You are KIMIA AI, a helpful research assistant."


class DeepSeekProvider:
    """AI provider for DeepSeek Chat API (OpenAI-compatible).

    Configured directly from explicit parameters (typically supplied by
    :func:`create_provider_from_settings`) so it has no dependency on the
    Flask app or settings store at call time.
    """

    def __init__(
        self,
        api_key: str,
        endpoint: str = "https://api.deepseek.com",
        model: str = "deepseek-chat",
        max_tokens: int = 2048,
        temperature: float = 0.7,
        system_prompt: str | None = None,
    ):
        if not api_key:
            raise ValueError("API key not configured. Please set your AI API key in Settings.")
        self.api_key = api_key
        self.endpoint = endpoint or "https://api.deepseek.com"
        self.model = model or "deepseek-chat"
        self.max_tokens = max_tokens or 2048
        self.temperature = 0.7 if temperature is None else temperature
        self.system_prompt = system_prompt or _DEFAULT_SYSTEM_PROMPT
        self._client = OpenAI(api_key=self.api_key, base_url=self.endpoint)

    def query(self, prompt: str, context: dict[str, Any] | None = None) -> str:
        """Send a prompt to DeepSeek and return the text response.

        Parameters
        ----------
        prompt : str
            The user's question or instruction.
        context : dict, optional
            Optional context. A ``system_prompt`` key overrides the default
            system prompt; other keys are appended to the user message.

        Returns
        -------
        str
            The model's text response.
        """
        system_prompt = self.system_prompt
        user_content = prompt
        if context:
            if context.get("system_prompt"):
                system_prompt = context["system_prompt"]
            extras = {k: v for k, v in context.items() if k != "system_prompt" and v}
            if extras:
                detail = "\n".join(f"{k}: {v}" for k, v in extras.items())
                user_content = f"{prompt}\n\nContext:\n{detail}"

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content},
        ]

        try:
            response = self._client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
            )
            return response.choices[0].message.content or ""
        except Exception as e:
            return f"Error: {e!s}"

    def stream(self, messages: list[dict], tools: list[dict] | None = None):
        """Stream a chat completion, yielding incremental events.

        Yields dicts of the following shapes::

            {"type": "thinking", "delta": str}   # reasoning tokens (if any)
            {"type": "content",  "delta": str}   # answer tokens
            {"type": "error",    "message": str}
            {"type": "final", "content": str, "reasoning": str,
             "tool_calls": [...], "finish_reason": str}

        ``messages`` must already include the system message. When ``tools``
        is provided the model may request tool calls (returned in ``final``).
        """
        kwargs: dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "max_tokens": self.max_tokens,
            "temperature": self.temperature,
            "stream": True,
        }
        if tools:
            kwargs["tools"] = tools
            kwargs["tool_choice"] = "auto"

        try:
            response = self._client.chat.completions.create(**kwargs)
        except Exception as e:
            yield {"type": "error", "message": str(e)}
            return

        content_parts: list[str] = []
        reasoning_parts: list[str] = []
        tool_calls: dict[int, dict] = {}
        finish_reason = None

        try:
            for chunk in response:
                if not chunk.choices:
                    continue
                choice = chunk.choices[0]
                delta = choice.delta

                reasoning = getattr(delta, "reasoning_content", None)
                if reasoning:
                    reasoning_parts.append(reasoning)
                    yield {"type": "thinking", "delta": reasoning}

                if getattr(delta, "content", None):
                    content_parts.append(delta.content)
                    yield {"type": "content", "delta": delta.content}

                if getattr(delta, "tool_calls", None):
                    for tc in delta.tool_calls:
                        idx = tc.index or 0
                        slot = tool_calls.setdefault(idx, {"id": None, "name": "", "arguments": ""})
                        if tc.id:
                            slot["id"] = tc.id
                        if tc.function:
                            if tc.function.name:
                                slot["name"] += tc.function.name
                            if tc.function.arguments:
                                slot["arguments"] += tc.function.arguments

                if choice.finish_reason:
                    finish_reason = choice.finish_reason
        except Exception as e:
            yield {"type": "error", "message": str(e)}
            return

        calls = [
            {
                "id": v["id"],
                "type": "function",
                "function": {"name": v["name"], "arguments": v["arguments"] or "{}"},
            }
            for _, v in sorted(tool_calls.items())
            if v["name"]
        ]

        yield {
            "type": "final",
            "content": "".join(content_parts),
            "reasoning": "".join(reasoning_parts),
            "tool_calls": calls,
            "finish_reason": finish_reason,
        }

    def summarize_sequence(self, sequence: str) -> str:
        """Generate a summary of a protein sequence."""
        prompt = (
            f"Analyze the following protein sequence:\n\n"
            f">{'Unknown'}\n{sequence}\n\n"
            f"Please provide:\n"
            f"1. Sequence length and composition\n"
            f"2. Predicted secondary structure elements\n"
            f"3. Notable motifs or patterns (if any)\n"
            f"4. Physical-chemical properties\n"
            f"Keep the response concise and scientific."
        )
        return self.query(prompt)

    def suggest_mutations(self, sequence: str, function: str = "improve stability") -> str:
        """Suggest mutations for a given protein sequence.

        Parameters
        ----------
        sequence : str
            Amino acid sequence.
        function : str
            Desired improvement (e.g. 'improve stability', 'increase activity').

        Returns
        -------
        str
            AI-generated mutation suggestions.
        """
        prompt = (
            f"I have a protein with the following sequence:\n\n"
            f">{'Unknown'}\n{sequence}\n\n"
            f"I want to {function}. "
            f"Please suggest specific point mutations with rationale. "
            f"Consider conserved positions, hydrophobicity, charge, and known mutation trends."
        )
        return self.query(prompt)

    def extract_json(self, text: str) -> dict[str, Any] | None:
        """Try to extract a JSON object from model output."""
        import json
        match = re.search(r"```(?:json)?\s*\n?(.*?)\n?```", text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(1))
            except json.JSONDecodeError:
                pass
        # Fallback: look for top-level curly brace block
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(0))
            except json.JSONDecodeError:
                pass
        return None

