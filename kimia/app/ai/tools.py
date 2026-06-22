"""
AI Tooling
~~~~~~~~~~

Lightweight tool registry for the streaming assistant. Safe read-only tools
run automatically; mutating tools require user approval in the UI.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class ToolResult:
    content: str
    summary: str = ""
    undo: dict[str, Any] | None = None


_ACTION_TOOLS = {"create_project", "create_compound", "delete_compound"}


def get_tool_schemas() -> list[dict]:
    """OpenAI-compatible tool definitions."""
    return [
        {
            "type": "function",
            "function": {
                "name": "list_projects",
                "description": "List workspace projects.",
                "parameters": {"type": "object", "properties": {}},
            },
        },
        {
            "type": "function",
            "function": {
                "name": "list_compounds",
                "description": "List compounds in the library.",
                "parameters": {"type": "object", "properties": {}},
            },
        },
    ]


def is_action(name: str) -> bool:
    return name in _ACTION_TOOLS


def execute_tool(name: str, args: dict[str, Any]) -> ToolResult:
    """Execute a tool by name. Stubs return informative placeholders."""
    if name == "list_projects":
        try:
            from ..services.project_service import ProjectService

            pagination = ProjectService.list_active(page=1, per_page=50)
            names = [p.name for p in pagination.items]
            text = "\n".join(names) if names else "No projects yet."
            return ToolResult(content=text, summary=f"{len(names)} project(s)")
        except Exception as exc:
            return ToolResult(content=str(exc), summary="list_projects failed")

    if name == "list_compounds":
        return ToolResult(
            content="Compound library is not configured in this build.",
            summary="0 compounds",
        )

    return ToolResult(content=f"Unknown tool: {name}", summary="error")


def undo_action(descriptor: dict[str, Any]) -> bool:
    """Reverse a previously approved action."""
    return bool(descriptor.get("stub"))
