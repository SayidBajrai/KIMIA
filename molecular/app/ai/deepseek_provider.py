"""
DeepSeek AI Provider
~~~~~~~~~~~~~~~~~~~~~~

OpenAI-compatible provider for DeepSeek's API.
Uses the standard OpenAI Python SDK with a custom base URL.
"""

import json
import re
from typing import Any

from openai import OpenAI

from ..services.settings_service import SettingsService


class DeepSeekProvider:
    """AI provider for DeepSeek Chat API (OpenAI-compatible)."""

    def __init__(self, app):
        self.app = app
        self._client = None
        self._current_api_key = None
        self._current_endpoint = None

    def _get_client(self):
        settings = SettingsService.load(self.app)
        api_key = settings.get("ai_api_key", "") or ""
        endpoint = settings.get("ai_api_endpoint", "https://api.deepseek.com") or "https://api.deepseek.com"

        if self._client is None or api_key != self._current_api_key or endpoint != self._current_endpoint:
            if not api_key:
                raise ValueError("API key not configured. Please set your AI API key in Settings.")
            self._client = OpenAI(api_key=api_key, base_url=endpoint)
            self._current_api_key = api_key
            self._current_endpoint = endpoint
        return self._client

    def query(self, prompt: str, system_prompt: str | None = None) -> str:
        """Send a prompt to DeepSeek and return the text response.

        Parameters
        ----------
        prompt : str
            The user's question or instruction.
        system_prompt : str, optional
            Override the default system prompt.

        Returns
        -------
        str
            The model's text response.
        """
        client = self._get_client()
        settings = SettingsService.load(self.app)

        messages = [
            {
                "role": "system",
                "content": system_prompt or settings.get(
                    "ai_system_prompt",
                    "You are Molecular AI, a helpful research assistant.",
                ),
            },
            {"role": "user", "content": prompt},
        ]

        try:
            response = client.chat.completions.create(
                model=settings.get("ai_model", "deepseek-chat"),
                messages=messages,
                max_tokens=settings.get("ai_max_tokens", 2048),
                temperature=settings.get("ai_temperature", 0.7),
            )
            return response.choices[0].message.content or ""
        except Exception as e:
            return f"Error: {e!s}"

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

