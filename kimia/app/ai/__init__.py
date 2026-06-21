"""
AI Research Assistant
~~~~~~~~~~~~~~~~~~~~~

Architecture for AI-powered features:

* Experiment suggestions
* Mutation recommendations
* Protein summarization
* Literature insights
* Research Q&A
* Automated report generation

Concrete providers:
* ``DeepSeekProvider`` - uses DeepSeek's OpenAI-compatible API (default)
* ``StubProvider``     - returns placeholder responses (useful for testing)
"""

from .assistant import AIAssistant, StubProvider, create_provider_from_settings
from .deepseek_provider import DeepSeekProvider
from .tools import execute_tool, get_tool_schemas, is_action, undo_action

__all__ = [
    "AIAssistant",
    "StubProvider",
    "DeepSeekProvider",
    "create_provider_from_settings",
    "get_tool_schemas",
    "execute_tool",
    "is_action",
    "undo_action",
]
