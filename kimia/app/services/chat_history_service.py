"""
Chat History Service
~~~~~~~~~~~~~~~~~~~~

Persists floating / panel assistant conversations in instance/chat_history.json.
"""

from __future__ import annotations

import json
import os
import uuid
from datetime import datetime, timezone
from typing import Any

from flask import Flask


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class ChatHistoryService:
    """JSON-backed multi-chat history for the AI panel."""

    @staticmethod
    def _path(app: Flask) -> str:
        return os.path.join(app.instance_path, "chat_history.json")

    @staticmethod
    def _load(app: Flask) -> dict[str, Any]:
        path = ChatHistoryService._path(app)
        if not os.path.isfile(path):
            return {"active_id": None, "chats": []}
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)

    @staticmethod
    def _save(app: Flask, data: dict[str, Any]) -> None:
        path = ChatHistoryService._path(app)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2)

    @staticmethod
    def list_chats(app: Flask) -> dict[str, Any]:
        data = ChatHistoryService._load(app)
        if not data.get("chats"):
            chat = ChatHistoryService.create_chat(app, title="New chat")
            return {"active_id": chat["id"], "chats": [chat]}
        return {
            "active_id": data.get("active_id"),
            "chats": [
                {
                    "id": c["id"],
                    "title": c.get("title") or "New chat",
                    "updated_at": c.get("updated_at"),
                }
                for c in data["chats"]
            ],
        }

    @staticmethod
    def create_chat(app: Flask, title: str | None = None) -> dict[str, Any]:
        data = ChatHistoryService._load(app)
        chat = {
            "id": str(uuid.uuid4()),
            "title": title or "New chat",
            "messages": [],
            "created_at": _utc_now(),
            "updated_at": _utc_now(),
        }
        data.setdefault("chats", []).insert(0, chat)
        data["active_id"] = chat["id"]
        ChatHistoryService._save(app, data)
        return chat

    @staticmethod
    def get_chat(app: Flask, chat_id: str) -> dict[str, Any] | None:
        data = ChatHistoryService._load(app)
        for chat in data.get("chats", []):
            if chat["id"] == chat_id:
                return chat
        return None

    @staticmethod
    def update_chat(
        app: Flask,
        chat_id: str,
        *,
        messages: list[dict] | None = None,
        title: str | None = None,
        set_active: bool = False,
    ) -> dict[str, Any] | None:
        data = ChatHistoryService._load(app)
        for chat in data.get("chats", []):
            if chat["id"] != chat_id:
                continue
            if messages is not None:
                chat["messages"] = messages
            if title:
                chat["title"] = title
            chat["updated_at"] = _utc_now()
            if set_active:
                data["active_id"] = chat_id
            ChatHistoryService._save(app, data)
            return chat
        return None

    @staticmethod
    def delete_chat(app: Flask, chat_id: str) -> dict[str, Any] | None:
        data = ChatHistoryService._load(app)
        chats = data.get("chats", [])
        data["chats"] = [c for c in chats if c["id"] != chat_id]
        if data.get("active_id") == chat_id:
            data["active_id"] = data["chats"][0]["id"] if data["chats"] else None
        if not data["chats"]:
            chat = ChatHistoryService.create_chat(app)
            return {"active_id": chat["id"], "chats": [chat]}
        ChatHistoryService._save(app, data)
        return ChatHistoryService.list_chats(app)
