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

from .assistant import AIAssistant, create_provider_from_settings
from .deepseek_provider import DeepSeekProvider

__all__ = ["AIAssistant", "DeepSeekProvider", "create_provider_from_settings"]
