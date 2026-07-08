"""AI Chat routes — conversation with the Watsonx.ai Travel Agent."""
import uuid
import json
from datetime import datetime
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, verify_jwt_in_request
from backend.models.models import db, ChatSession, ChatMessage, User
from backend.agents.travel_agent import get_watsonx_client, AGENT_INSTRUCTIONS

chat_bp = Blueprint("chat", __name__)


def _get_or_create_session(user_id: int, session_id: str) -> ChatSession:
    session = ChatSession.query.filter_by(
        session_id=session_id, user_id=user_id
    ).first()
    if not session:
        session = ChatSession(
            user_id=user_id,
            session_id=session_id,
            title="New Conversation",
        )
        db.session.add(session)
        db.session.flush()
    return session


def _get_message_history(session: ChatSession, max_messages: int = None) -> list:
    if max_messages is None:
        max_messages = AGENT_INSTRUCTIONS.get("MAX_CONTEXT_MESSAGES", 20)
    messages = (
        ChatMessage.query
        .filter_by(session_id=session.id)
        .order_by(ChatMessage.created_at.asc())
        .limit(max_messages)
        .all()
    )
    return [{"role": m.role, "content": m.content} for m in messages]


def _build_user_context(user: User) -> dict:
    return {
        "name": user.full_name or user.username,
        "travel_style": user.travel_style,
        "currency": user.preferred_currency,
        "dietary": user.get_dietary_preferences(),
        "nationality": user.nationality,
    }


@chat_bp.route("/message", methods=["POST"])
def send_message():
    """Send a message to the AI Travel Agent (supports both authenticated and guest users)."""
    data = request.get_json() or {}
    user_message = data.get("message", "").strip()
    session_id = data.get("session_id") or str(uuid.uuid4())

    if not user_message:
        return jsonify({"error": "Message cannot be empty"}), 400
    if len(user_message) > 4000:
        return jsonify({"error": "Message too long (max 4000 characters)"}), 400

    # Try to get authenticated user (optional)
    user = None
    user_id = None
    try:
        verify_jwt_in_request(optional=True)
        identity = get_jwt_identity()
        if identity:
            user_id = int(identity)
            user = User.query.get(user_id)
    except Exception:
        pass

    # Use guest user if not authenticated
    if not user_id:
        guest = User.query.filter_by(email="demo@travelai.com").first()
        user_id = guest.id if guest else 1
        user = guest

    # Get or create session
    session = _get_or_create_session(user_id, session_id)

    # Save user message
    user_msg = ChatMessage(
        session_id=session.id,
        role="user",
        content=user_message,
    )
    db.session.add(user_msg)
    db.session.flush()

    # Build conversation history
    history = _get_message_history(session)
    history_for_ai = history[:-1]  # exclude the just-added user message for context
    history_for_ai.append({"role": "user", "content": user_message})

    # Get AI response
    user_context = _build_user_context(user) if user else None
    client = get_watsonx_client()
    result = client.generate(history_for_ai, user_context=user_context)

    ai_text = result.get("text", "I'm sorry, I couldn't generate a response. Please try again.")

    # Auto-title session based on first message
    if session.title == "New Conversation":
        title_words = user_message[:60].split()
        session.title = " ".join(title_words[:8]) + ("..." if len(title_words) > 8 else "")

    # Save assistant message
    assistant_msg = ChatMessage(
        session_id=session.id,
        role="assistant",
        content=ai_text,
        tokens_used=result.get("tokens_used", 0),
    )
    db.session.add(assistant_msg)
    from datetime import timezone
    session.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)
    db.session.commit()

    return jsonify({
        "session_id": session_id,
        "message": {
            "id": assistant_msg.id,
            "role": "assistant",
            "content": ai_text,
            "created_at": assistant_msg.created_at.isoformat(),
        },
        "model": result.get("model_id", "unknown"),
        "status": result.get("status", "success"),
    })


@chat_bp.route("/sessions", methods=["GET"])
@jwt_required()
def get_sessions():
    user_id = int(get_jwt_identity())
    sessions = (
        ChatSession.query
        .filter_by(user_id=user_id)
        .order_by(ChatSession.updated_at.desc())
        .limit(50)
        .all()
    )
    return jsonify({
        "sessions": [s.to_dict() for s in sessions],
        "total": len(sessions),
    })


@chat_bp.route("/sessions/<session_id>/messages", methods=["GET"])
@jwt_required()
def get_session_messages(session_id):
    user_id = int(get_jwt_identity())
    session = ChatSession.query.filter_by(session_id=session_id, user_id=user_id).first()
    if not session:
        return jsonify({"error": "Session not found"}), 404

    messages = (
        ChatMessage.query
        .filter_by(session_id=session.id)
        .order_by(ChatMessage.created_at.asc())
        .all()
    )
    return jsonify({
        "session": session.to_dict(),
        "messages": [m.to_dict() for m in messages],
    })


@chat_bp.route("/sessions/<session_id>", methods=["DELETE"])
@jwt_required()
def delete_session(session_id):
    user_id = int(get_jwt_identity())
    session = ChatSession.query.filter_by(session_id=session_id, user_id=user_id).first()
    if not session:
        return jsonify({"error": "Session not found"}), 404
    db.session.delete(session)
    db.session.commit()
    return jsonify({"message": "Session deleted"})


@chat_bp.route("/quick-plan", methods=["POST"])
def quick_plan():
    """Quickly generate a travel plan from form inputs."""
    data = request.get_json() or {}
    client = get_watsonx_client()
    result = client.generate_itinerary(data)
    return jsonify({
        "itinerary": result.get("text", ""),
        "model": result.get("model_id"),
        "status": result.get("status"),
    })
