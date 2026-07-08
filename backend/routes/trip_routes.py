"""Trip management routes — CRUD for trips and itineraries."""
import json
from datetime import datetime, date
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from backend.models.models import db, Trip, ItineraryDay, User
from backend.agents.travel_agent import get_watsonx_client

trip_bp = Blueprint("trips", __name__)


@trip_bp.route("/", methods=["GET"])
@jwt_required()
def get_trips():
    user_id = int(get_jwt_identity())
    status_filter = request.args.get("status")
    query = Trip.query.filter_by(user_id=user_id)
    if status_filter:
        query = query.filter_by(status=status_filter)
    trips = query.order_by(Trip.created_at.desc()).all()
    return jsonify({"trips": [t.to_dict() for t in trips], "total": len(trips)})


@trip_bp.route("/", methods=["POST"])
@jwt_required()
def create_trip():
    user_id = int(get_jwt_identity())
    data = request.get_json() or {}

    if not data.get("title") or not data.get("destination"):
        return jsonify({"error": "Title and destination are required"}), 400

    start_date = None
    end_date = None
    if data.get("start_date"):
        try:
            start_date = date.fromisoformat(data["start_date"])
        except ValueError:
            pass
    if data.get("end_date"):
        try:
            end_date = date.fromisoformat(data["end_date"])
        except ValueError:
            pass

    duration = data.get("duration_days")
    if not duration and start_date and end_date:
        duration = (end_date - start_date).days + 1

    trip = Trip(
        user_id=user_id,
        title=data["title"],
        description=data.get("description", ""),
        destination=data["destination"],
        destinations_list=json.dumps(data.get("destinations_list", [data["destination"]])),
        origin=data.get("origin", ""),
        start_date=start_date,
        end_date=end_date,
        duration_days=duration or 7,
        num_travelers=data.get("num_travelers", 1),
        trip_type=data.get("trip_type", "leisure"),
        travel_category=data.get("travel_category", "solo"),
        budget_total=data.get("budget_total", 0.0),
        budget_currency=data.get("budget_currency", "INR"),
        accommodation_type=data.get("accommodation_type", "hotel"),
        transport_mode=data.get("transport_mode", "flight"),
        interests=json.dumps(data.get("interests", [])),
        status="planning",
    )
    db.session.add(trip)
    db.session.commit()
    return jsonify({"message": "Trip created!", "trip": trip.to_dict()}), 201


@trip_bp.route("/<int:trip_id>", methods=["GET"])
@jwt_required()
def get_trip(trip_id):
    user_id = int(get_jwt_identity())
    trip = Trip.query.filter_by(id=trip_id, user_id=user_id).first()
    if not trip:
        return jsonify({"error": "Trip not found"}), 404
    trip_data = trip.to_dict()
    # Include itinerary days
    days = ItineraryDay.query.filter_by(trip_id=trip_id).order_by(ItineraryDay.day_number).all()
    trip_data["itinerary_days"] = [d.to_dict() for d in days]
    return jsonify({"trip": trip_data})


@trip_bp.route("/<int:trip_id>", methods=["PUT"])
@jwt_required()
def update_trip(trip_id):
    user_id = int(get_jwt_identity())
    trip = Trip.query.filter_by(id=trip_id, user_id=user_id).first()
    if not trip:
        return jsonify({"error": "Trip not found"}), 404

    data = request.get_json() or {}
    updatable = [
        "title", "description", "destination", "status", "budget_total",
        "budget_currency", "num_travelers", "accommodation_type", "transport_mode",
        "trip_type", "travel_category", "is_public", "cover_image", "ai_tips",
    ]
    for field in updatable:
        if field in data:
            setattr(trip, field, data[field])
    if "interests" in data:
        trip.interests = json.dumps(data["interests"])
    db.session.commit()
    return jsonify({"message": "Trip updated", "trip": trip.to_dict()})


@trip_bp.route("/<int:trip_id>", methods=["DELETE"])
@jwt_required()
def delete_trip(trip_id):
    user_id = int(get_jwt_identity())
    trip = Trip.query.filter_by(id=trip_id, user_id=user_id).first()
    if not trip:
        return jsonify({"error": "Trip not found"}), 404
    db.session.delete(trip)
    db.session.commit()
    return jsonify({"message": "Trip deleted"})


@trip_bp.route("/<int:trip_id>/generate-itinerary", methods=["POST"])
@jwt_required()
def generate_itinerary(trip_id):
    """Use AI to generate a complete itinerary for the trip."""
    user_id = int(get_jwt_identity())
    trip = Trip.query.filter_by(id=trip_id, user_id=user_id).first()
    if not trip:
        return jsonify({"error": "Trip not found"}), 404

    trip_data = {
        "destination": trip.destination,
        "origin": trip.origin,
        "duration_days": trip.duration_days or 7,
        "num_travelers": trip.num_travelers,
        "budget": trip.budget_total,
        "currency": trip.budget_currency,
        "trip_type": trip.trip_type,
        "accommodation_type": trip.accommodation_type,
        "transport_mode": trip.transport_mode,
        "interests": trip.get_interests(),
        "start_date": trip.start_date.isoformat() if trip.start_date else None,
    }

    client = get_watsonx_client()
    result = client.generate_itinerary(trip_data)

    trip.ai_itinerary = json.dumps({"raw": result.get("text", "")})
    trip.ai_summary = result.get("text", "")[:500]
    db.session.commit()

    return jsonify({
        "message": "Itinerary generated!",
        "itinerary": result.get("text", ""),
        "model": result.get("model_id"),
    })


@trip_bp.route("/<int:trip_id>/days", methods=["GET"])
@jwt_required()
def get_itinerary_days(trip_id):
    user_id = int(get_jwt_identity())
    trip = Trip.query.filter_by(id=trip_id, user_id=user_id).first()
    if not trip:
        return jsonify({"error": "Trip not found"}), 404
    days = ItineraryDay.query.filter_by(trip_id=trip_id).order_by(ItineraryDay.day_number).all()
    return jsonify({"days": [d.to_dict() for d in days]})


@trip_bp.route("/<int:trip_id>/days", methods=["POST"])
@jwt_required()
def add_itinerary_day(trip_id):
    user_id = int(get_jwt_identity())
    trip = Trip.query.filter_by(id=trip_id, user_id=user_id).first()
    if not trip:
        return jsonify({"error": "Trip not found"}), 404

    data = request.get_json() or {}
    day = ItineraryDay(
        trip_id=trip_id,
        day_number=data.get("day_number", 1),
        title=data.get("title", f"Day {data.get('day_number', 1)}"),
        description=data.get("description", ""),
        location=data.get("location", trip.destination),
        activities=json.dumps(data.get("activities", [])),
        estimated_cost=data.get("estimated_cost", 0.0),
        notes=data.get("notes", ""),
    )
    db.session.add(day)
    db.session.commit()
    return jsonify({"message": "Day added", "day": day.to_dict()}), 201


@trip_bp.route("/stats", methods=["GET"])
@jwt_required()
def get_trip_stats():
    """Get user trip statistics for dashboard."""
    user_id = int(get_jwt_identity())
    from sqlalchemy import func
    total_trips = Trip.query.filter_by(user_id=user_id).count()
    upcoming = Trip.query.filter_by(user_id=user_id, status="planning").count()
    completed = Trip.query.filter_by(user_id=user_id, status="completed").count()
    ongoing = Trip.query.filter_by(user_id=user_id, status="ongoing").count()

    return jsonify({
        "total_trips": total_trips,
        "upcoming": upcoming,
        "completed": completed,
        "ongoing": ongoing,
        "countries_visited": 0,  # Can be computed from trip destinations
    })
