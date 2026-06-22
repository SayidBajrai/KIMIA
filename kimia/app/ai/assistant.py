"""
AI Assistant
~~~~~~~~~~~~

Defines the abstract provider interface, a stub implementation, and a
factory function that wires up a real provider from user settings.
"""

from abc import ABC, abstractmethod
from typing import Any

from flask import Flask


class AIProvider(ABC):
    """Abstract interface for an AI/LLM provider."""

    @abstractmethod
    def query(self, prompt: str, context: dict[str, Any] | None = None) -> str:
        """Send a prompt to the AI model and return the response."""
        ...

    @abstractmethod
    def summarize_sequence(self, sequence: str) -> str:
        """Return a plain-text summary of a protein sequence."""
        ...

    @abstractmethod
    def suggest_mutations(self, sequence: str, goal: str = "stability") -> list[dict]:
        """Return a list of suggested mutations with rationales."""
        ...


class StubProvider(AIProvider):
    """Stub AI provider that returns placeholder responses.

    Useful for testing or when no API key is configured.
    """

    def query(self, prompt: str, context: dict[str, Any] | None = None) -> str:
        return (
            f"[Stub AI] Received prompt: '{prompt[:80]}...'\n"
            "AI integration not yet connected. Configure your API key in Settings."
        )

    def summarize_sequence(self, sequence: str) -> str:
        return f"[Stub] Sequence of length {len(sequence)} -- summary pending."

    def suggest_mutations(self, sequence: str, goal: str = "stability") -> list[dict]:
        return [
            {
                "position": 0,
                "original": sequence[0] if sequence else "?",
                "suggested": "A",
                "rationale": f"[Stub] Suggested for {goal} improvement.",
                "confidence": 0.0,
            }
        ]

    def stream(self, messages: list[dict], tools: list[dict] | None = None):
        """Yield a single stub response for the streaming assistant."""
        last = ""
        for msg in reversed(messages):
            if msg.get("role") == "user" and msg.get("content"):
                last = str(msg["content"])
                break
        text = (
            "AI is not configured. Add an API key in **Settings** to enable "
            "streaming responses.\n\n"
            f"_Received: {last[:120]}{'…' if len(last) > 120 else ''}_"
        )
        yield {"type": "content", "delta": text}
        yield {
            "type": "final",
            "content": text,
            "reasoning": "",
            "tool_calls": [],
            "finish_reason": "stop",
        }


def create_provider_from_settings(app: Flask) -> AIProvider:
    """Read user settings and return a configured AI provider.

    Falls back to ``StubProvider`` when no API key is set.
    """
    from ..services.settings_service import SettingsService

    settings = SettingsService.load(app)
    api_key = settings.get("ai_api_key", "")

    if not api_key:
        return StubProvider()

    provider_name = settings.get("ai_provider", "deepseek")

    if provider_name == "deepseek":
        from .deepseek_provider import DeepSeekProvider

        return DeepSeekProvider(
            api_key=api_key,
            endpoint=settings.get("ai_api_endpoint", "https://api.deepseek.com"),
            model=settings.get("ai_model", "deepseek-chat"),
            max_tokens=settings.get("ai_max_tokens", 2048),
            temperature=settings.get("ai_temperature", 0.7),
            system_prompt=settings.get("ai_system_prompt"),
        )

    return StubProvider()


class AIAssistant:
    """High-level assistant that delegates to a configured AI provider."""

    def __init__(self, provider: AIProvider | None = None):
        self._provider = provider or StubProvider()

    @property
    def provider(self) -> AIProvider:
        return self._provider

    @provider.setter
    def provider(self, p: AIProvider) -> None:
        self._provider = p

    def ask(self, question: str, context: dict[str, Any] | None = None) -> str:
        """Ask a free-form research question."""
        return self._provider.query(question, context)

    def summarize(self, sequence: str) -> str:
        """Get a textual summary of a protein sequence."""
        return self._provider.summarize_sequence(sequence)

    def recommend_mutations(
        self, sequence: str, goal: str = "stability"
    ) -> list[dict]:
        """Get mutation suggestions from the AI provider."""
        return self._provider.suggest_mutations(sequence, goal)
