"""
AI Blueprint
~~~~~~~~~~~~

Routes for the AI Research Assistant: a legacy non-streaming chat API plus a
streaming, tool-using assistant with permissioned, undoable actions.
"""

import json

from flask import (
    Blueprint,
    Response,
    current_app,
    jsonify,
    render_template,
    request,
    stream_with_context,
)

from ..ai import (
    AIAssistant,
    StubProvider,
    create_provider_from_settings,
    execute_tool,
    get_tool_schemas,
    is_action,
    undo_action,
)
from ..services.chat_history_service import ChatHistoryService

ai_bp = Blueprint("ai", __name__, url_prefix="/ai")


SYSTEM_PROMPT = (
    "You are KIMIA AI, an expert research assistant for chemistry, protein "
    "engineering, and structural biology, embedded in the KIMIA platform.\n\n"
    "You can use tools to: search the internet (web_search, fetch_url), inspect "
    "the local workspace (list_projects, list_compounds), run cheminformatics "
    "(compute_properties), look up databases (search_pubchem, search_chembl), and "
    "modify workspace data (create_project, create_compound, delete_compound).\n\n"
    "Guidelines:\n"
    "- When a question needs current or external information, use web_search and "
    "then fetch_url to read the most relevant page.\n"
    "- Prefer the local tools when the user refers to their projects or compounds.\n"
    "- For data-modifying actions, briefly state what you intend to do; the platform "
    "will ask the user to approve each action before it runs.\n"
    "- Format answers in clear Markdown. Cite source URLs when you used the web."
)

MAX_TOOL_ROUNDS = 6


@ai_bp.route("/")
def chat_page():
    """Render the AI assistant chat interface."""
    return render_template("ai/chat.html")


# ----------------------------------------------------------------------
# Chat history persistence (instance/chat_history.json)
# ----------------------------------------------------------------------
@ai_bp.route("/api/chats", methods=["GET"])
def list_chats_api():
    """Return chat summaries and the active chat id."""
    return jsonify(ChatHistoryService.list_chats(current_app))


@ai_bp.route("/api/chats", methods=["POST"])
def create_chat_api():
    """Create a new empty chat and make it active."""
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip() or None
    chat = ChatHistoryService.create_chat(current_app, title=title)
    return jsonify(chat), 201


@ai_bp.route("/api/chats/<chat_id>", methods=["GET"])
def get_chat_api(chat_id):
    """Return a single chat including message history."""
    chat = ChatHistoryService.get_chat(current_app, chat_id)
    if not chat:
        return jsonify({"error": "Chat not found."}), 404
    return jsonify(chat)


@ai_bp.route("/api/chats/<chat_id>", methods=["PUT"])
def update_chat_api(chat_id):
    """Update chat messages, title, and/or active selection."""
    data = request.get_json(silent=True) or {}
    messages = data.get("messages")
    if messages is not None and not isinstance(messages, list):
        return jsonify({"error": "messages must be a list."}), 400

    title = data.get("title")
    if title is not None:
        title = str(title).strip()

    chat = ChatHistoryService.update_chat(
        current_app,
        chat_id,
        messages=messages,
        title=title if title else None,
        set_active=bool(data.get("active")),
    )
    if not chat:
        return jsonify({"error": "Chat not found."}), 404
    return jsonify(chat)


@ai_bp.route("/api/chats/<chat_id>", methods=["DELETE"])
def delete_chat_api(chat_id):
    """Delete a chat; returns the updated chat list."""
    result = ChatHistoryService.delete_chat(current_app, chat_id)
    if result is None:
        return jsonify({"error": "Chat not found."}), 404
    return jsonify(result)


# ----------------------------------------------------------------------
# Legacy non-streaming endpoints (kept for the full-page chat + protein tools)
# ----------------------------------------------------------------------
@ai_bp.route("/api/chat", methods=["POST"])
def chat_api():
    """JSON endpoint: send a single message to the AI assistant."""
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()
    context = data.get("context") or {}
    if not message:
        return jsonify({"error": "Message is required."}), 400

    assistant = AIAssistant(provider=create_provider_from_settings(current_app))
    try:
        reply = assistant.ask(message, context=context)
        return jsonify({"reply": reply})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@ai_bp.route("/api/summarize", methods=["POST"])
def summarize_api():
    """JSON endpoint: summarise a protein sequence."""
    data = request.get_json(silent=True) or {}
    sequence = (data.get("sequence") or "").strip()
    if not sequence:
        return jsonify({"error": "Sequence is required."}), 400

    assistant = AIAssistant(provider=create_provider_from_settings(current_app))
    try:
        return jsonify({"summary": assistant.summarize(sequence)})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@ai_bp.route("/api/mutations", methods=["POST"])
def mutations_api():
    """JSON endpoint: suggest mutations for a protein sequence."""
    data = request.get_json(silent=True) or {}
    sequence = (data.get("sequence") or "").strip()
    goal = (data.get("goal") or "stability").strip()
    if not sequence:
        return jsonify({"error": "Sequence is required."}), 400

    assistant = AIAssistant(provider=create_provider_from_settings(current_app))
    try:
        return jsonify({"suggestions": assistant.recommend_mutations(sequence, goal=goal)})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


# ----------------------------------------------------------------------
# Streaming assistant with tools, permissioned actions, and undo
# ----------------------------------------------------------------------
def _sse(obj: dict) -> str:
    return f"data: {json.dumps(obj)}\n\n"


@ai_bp.route("/api/stream", methods=["POST"])
def stream_api():
    """SSE endpoint: stream the assistant's reply, running tools as needed.

    Request body::

        {"messages": [ ...chat history without system... ],
         "auto_approve": bool}

    Safe (read-only) tools run automatically. Action (mutating) tools pause for
    approval unless ``auto_approve`` is set, emitting an ``action_request`` event.
    """
    data = request.get_json(silent=True) or {}
    client_messages = data.get("messages") or []
    auto_approve = bool(data.get("auto_approve"))
    provider = create_provider_from_settings(current_app)

    @stream_with_context
    def generate():
        if isinstance(provider, StubProvider):
            yield _sse({"type": "content", "delta": "AI is not configured. Add an API key in Settings to enable the assistant."})
            yield _sse({"type": "done"})
            return

        messages = [{"role": "system", "content": SYSTEM_PROMPT}] + client_messages
        new_messages: list[dict] = []
        tools = get_tool_schemas()

        for _round in range(MAX_TOOL_ROUNDS):
            final = None
            for ev in provider.stream(messages, tools=tools):
                etype = ev.get("type")
                if etype in ("thinking", "content"):
                    yield _sse(ev)
                elif etype == "error":
                    yield _sse(ev)
                    yield _sse({"type": "done"})
                    return
                elif etype == "final":
                    final = ev
            if final is None:
                break

            calls = final.get("tool_calls") or []
            assistant_msg: dict = {"role": "assistant", "content": final.get("content") or ""}
            if calls:
                assistant_msg["tool_calls"] = calls
            messages.append(assistant_msg)
            new_messages.append(assistant_msg)

            if not calls:
                break

            pending = []
            for call in calls:
                name = call["function"]["name"]
                try:
                    args = json.loads(call["function"]["arguments"] or "{}")
                except json.JSONDecodeError:
                    args = {}

                if is_action(name) and not auto_approve:
                    pending.append({"call_id": call["id"], "name": name, "args": args})
                    continue

                yield _sse({"type": "tool_start", "name": name, "args": args, "action": is_action(name)})
                result = execute_tool(name, args)
                tool_msg = {"role": "tool", "tool_call_id": call["id"], "content": result.content}
                messages.append(tool_msg)
                new_messages.append(tool_msg)
                done_ev = {"type": "tool_result", "name": name, "summary": result.summary, "action": is_action(name)}
                if result.undo:
                    done_ev["undo"] = result.undo
                yield _sse(done_ev)

            if pending:
                # Pause for user approval; hand the conversation delta to the client.
                yield _sse({
                    "type": "action_request",
                    "pending": pending,
                    "append_messages": new_messages,
                })
                yield _sse({"type": "done", "reason": "awaiting_approval"})
                return

        yield _sse({"type": "done"})

    return Response(generate(), mimetype="text/event-stream", headers={"X-Accel-Buffering": "no", "Cache-Control": "no-cache"})


@ai_bp.route("/api/act", methods=["POST"])
def act_api():
    """Execute a single approved action tool and return its undo descriptor."""
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    args = data.get("args") or {}
    if not is_action(name):
        return jsonify({"error": f"'{name}' is not an approvable action."}), 400

    result = execute_tool(name, args)
    return jsonify({"summary": result.summary, "content": result.content, "undo": result.undo})


@ai_bp.route("/api/undo", methods=["POST"])
def undo_api():
    """Reverse a previously executed action via its undo descriptor."""
    data = request.get_json(silent=True) or {}
    descriptor = data.get("undo")
    if not descriptor:
        return jsonify({"error": "Nothing to undo."}), 400
    ok = undo_action(descriptor)
    return jsonify({"ok": bool(ok)})
