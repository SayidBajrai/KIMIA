"""
AI Blueprint
~~~~~~~~~~~~

Routes for the AI Research Assistant chat interface and API.
"""

from flask import Blueprint, jsonify, render_template, request

from ..ai import AIAssistant, create_provider_from_settings

ai_bp = Blueprint("ai", __name__, url_prefix="/ai")


@ai_bp.route("/")
def chat_page():
    """Render the AI assistant chat interface."""
    return render_template("ai/chat.html")


@ai_bp.route("/api/chat", methods=["POST"])
def chat_api():
    """JSON endpoint: send a message to the AI assistant.

    Request body::

        {"message": "...", "context": {"sequence": "...", "protein_name": "..."}}
    """
    from flask import current_app

    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()
    context = data.get("context") or {}

    if not message:
        return jsonify({"error": "Message is required."}), 400

    provider = create_provider_from_settings(current_app)
    assistant = AIAssistant(provider=provider)

    try:
        reply = assistant.ask(message, context=context)
        return jsonify({"reply": reply})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@ai_bp.route("/api/summarize", methods=["POST"])
def summarize_api():
    """JSON endpoint: summarise a protein sequence."""
    from flask import current_app

    data = request.get_json(silent=True) or {}
    sequence = (data.get("sequence") or "").strip()

    if not sequence:
        return jsonify({"error": "Sequence is required."}), 400

    provider = create_provider_from_settings(current_app)
    assistant = AIAssistant(provider=provider)

    try:
        summary = assistant.summarize(sequence)
        return jsonify({"summary": summary})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@ai_bp.route("/api/mutations", methods=["POST"])
def mutations_api():
    """JSON endpoint: suggest mutations for a protein sequence."""
    from flask import current_app

    data = request.get_json(silent=True) or {}
    sequence = (data.get("sequence") or "").strip()
    goal = (data.get("goal") or "stability").strip()

    if not sequence:
        return jsonify({"error": "Sequence is required."}), 400

    provider = create_provider_from_settings(current_app)
    assistant = AIAssistant(provider=provider)

    try:
        suggestions = assistant.recommend_mutations(sequence, goal=goal)
        return jsonify({"suggestions": suggestions})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500
