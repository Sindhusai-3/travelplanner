"""Authentication routes — register, login, profile, JWT."""
import uuid
from datetime import datetime
from flask import Blueprint, request, jsonify
from flask_jwt_extended import (
    create_access_token, create_refresh_token,
    jwt_required, get_jwt_identity, get_jwt
)
from backend.models.models import db, User

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json() or {}
    required = ["email", "password"]
    for field in required:
        if not data.get(field):
            return jsonify({"error": f"'{field}' is required"}), 400

    email = data["email"].lower().strip()
    if User.query.filter_by(email=email).first():
        return jsonify({"error": "Email already registered"}), 409
    if len(data["password"]) < 8:
        return jsonify({"error": "Password must be at least 8 characters"}), 400

    username = (data.get("username") or email.split("@")[0]).strip()
    username = "".join(char for char in username if char.isalnum() or char in ("_", "-")) or "traveler"
    base_username = username[:90]
    username = base_username
    suffix = 1
    while User.query.filter_by(username=username).first():
        suffix += 1
        username = f"{base_username[:85]}_{suffix}"

    user = User(
        email=email,
        username=username,
        full_name=data.get("full_name", ""),
        preferred_currency=data.get("currency", "INR"),
        travel_style=data.get("travel_style", "balanced"),
        is_verified=True,  # Auto-verify for demo; enable email flow via feature flag
    )
    user.set_password(data["password"])
    db.session.add(user)
    db.session.commit()

    access_token = create_access_token(identity=str(user.id))
    refresh_token = create_refresh_token(identity=str(user.id))
    return jsonify({
        "message": "Account created successfully!",
        "user": user.to_dict(),
        "access_token": access_token,
        "refresh_token": refresh_token,
    }), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json() or {}
    email = data.get("email", "").lower().strip()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({"error": "Email and password are required"}), 400

    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        return jsonify({"error": "Invalid email or password"}), 401
    if not user.is_active:
        return jsonify({"error": "Account is deactivated"}), 403

    user.last_login = datetime.utcnow()
    db.session.commit()

    access_token = create_access_token(identity=str(user.id))
    refresh_token = create_refresh_token(identity=str(user.id))
    return jsonify({
        "message": "Login successful!",
        "user": user.to_dict(),
        "access_token": access_token,
        "refresh_token": refresh_token,
    })


@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def get_me():
    user_id = int(get_jwt_identity())
    user = db.session.get(User, user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    return jsonify({"user": user.to_dict()})


@auth_bp.route("/me", methods=["PUT"])
@jwt_required()
def update_profile():
    user_id = int(get_jwt_identity())
    user = db.session.get(User, user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404

    data = request.get_json() or {}
    allowed_fields = [
        "full_name", "phone", "nationality", "preferred_currency",
        "preferred_language", "travel_style", "dietary_preferences", "avatar_url"
    ]
    import json
    for field in allowed_fields:
        if field in data:
            if field == "dietary_preferences" and isinstance(data[field], list):
                setattr(user, field, json.dumps(data[field]))
            else:
                setattr(user, field, data[field])
    db.session.commit()
    return jsonify({"message": "Profile updated", "user": user.to_dict()})


@auth_bp.route("/refresh", methods=["POST"])
@jwt_required(refresh=True)
def refresh():
    user_id = get_jwt_identity()
    access_token = create_access_token(identity=user_id)
    return jsonify({"access_token": access_token})


@auth_bp.route("/demo-login", methods=["POST"])
def demo_login():
    """Quick demo login for hackathon/evaluation purposes."""
    user = User.query.filter_by(email="demo@travelai.com").first()
    if not user:
        return jsonify({"error": "Demo user not found"}), 404
    access_token = create_access_token(identity=str(user.id))
    refresh_token = create_refresh_token(identity=str(user.id))
    return jsonify({
        "message": "Demo login successful!",
        "user": user.to_dict(),
        "access_token": access_token,
        "refresh_token": refresh_token,
    })
