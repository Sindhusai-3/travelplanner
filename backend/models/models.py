"""
Database Models for Travel Planner AI
Comprehensive SQLAlchemy models covering all entities.
"""
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import json

db = SQLAlchemy()


class User(db.Model):
    """User account model."""
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(255))
    full_name = db.Column(db.String(200))
    avatar_url = db.Column(db.String(500))
    phone = db.Column(db.String(20))
    nationality = db.Column(db.String(100))
    preferred_currency = db.Column(db.String(10), default="INR")
    preferred_language = db.Column(db.String(10), default="en")
    travel_style = db.Column(db.String(50), default="balanced")  # budget, luxury, balanced, adventure
    dietary_preferences = db.Column(db.Text, default="[]")  # JSON list
    accessibility_needs = db.Column(db.Text, default="[]")  # JSON list
    is_active = db.Column(db.Boolean, default=True)
    is_verified = db.Column(db.Boolean, default=False)
    is_admin = db.Column(db.Boolean, default=False)
    google_id = db.Column(db.String(100), unique=True, nullable=True)
    two_factor_enabled = db.Column(db.Boolean, default=False)
    two_factor_secret = db.Column(db.String(32))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = db.Column(db.DateTime)

    # Relationships
    trips = db.relationship("Trip", backref="user", lazy="dynamic", cascade="all, delete-orphan")
    expenses = db.relationship("Expense", backref="user", lazy="dynamic", cascade="all, delete-orphan")
    saved_places = db.relationship("SavedPlace", backref="user", lazy="dynamic", cascade="all, delete-orphan")
    chat_sessions = db.relationship("ChatSession", backref="user", lazy="dynamic", cascade="all, delete-orphan")
    notifications = db.relationship("Notification", backref="user", lazy="dynamic", cascade="all, delete-orphan")

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def get_dietary_preferences(self):
        try:
            return json.loads(self.dietary_preferences)
        except Exception:
            return []

    def to_dict(self):
        return {
            "id": self.id,
            "email": self.email,
            "username": self.username,
            "full_name": self.full_name,
            "avatar_url": self.avatar_url,
            "phone": self.phone,
            "nationality": self.nationality,
            "preferred_currency": self.preferred_currency,
            "preferred_language": self.preferred_language,
            "travel_style": self.travel_style,
            "dietary_preferences": self.get_dietary_preferences(),
            "is_admin": self.is_admin,
            "is_verified": self.is_verified,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Trip(db.Model):
    """Trip planning model."""
    __tablename__ = "trips"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    title = db.Column(db.String(300), nullable=False)
    description = db.Column(db.Text)
    destination = db.Column(db.String(300), nullable=False)
    destinations_list = db.Column(db.Text, default="[]")  # JSON list for multi-city
    origin = db.Column(db.String(200))
    start_date = db.Column(db.Date)
    end_date = db.Column(db.Date)
    duration_days = db.Column(db.Integer)
    num_travelers = db.Column(db.Integer, default=1)
    trip_type = db.Column(db.String(50), default="leisure")  # leisure, business, adventure, honeymoon
    travel_category = db.Column(db.String(50), default="solo")  # solo, family, couple, group
    budget_total = db.Column(db.Float, default=0.0)
    budget_currency = db.Column(db.String(10), default="INR")
    budget_per_day = db.Column(db.Float, default=0.0)
    accommodation_type = db.Column(db.String(50), default="hotel")
    transport_mode = db.Column(db.String(50), default="flight")
    interests = db.Column(db.Text, default="[]")  # JSON list
    status = db.Column(db.String(30), default="planning")  # planning, booked, ongoing, completed, cancelled
    is_public = db.Column(db.Boolean, default=False)
    cover_image = db.Column(db.String(500))
    ai_itinerary = db.Column(db.Text)  # Full AI-generated itinerary JSON
    ai_summary = db.Column(db.Text)
    ai_tips = db.Column(db.Text)
    ai_packing_list = db.Column(db.Text)
    sustainability_score = db.Column(db.Float, default=0.0)
    carbon_footprint = db.Column(db.Float, default=0.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    itinerary_days = db.relationship("ItineraryDay", backref="trip", lazy="dynamic", cascade="all, delete-orphan")
    expenses = db.relationship("Expense", backref="trip", lazy="dynamic", cascade="all, delete-orphan")
    bookings = db.relationship("Booking", backref="trip", lazy="dynamic", cascade="all, delete-orphan")

    def get_destinations(self):
        try:
            return json.loads(self.destinations_list)
        except Exception:
            return [self.destination]

    def get_interests(self):
        try:
            return json.loads(self.interests)
        except Exception:
            return []

    def get_ai_itinerary(self):
        try:
            return json.loads(self.ai_itinerary) if self.ai_itinerary else {}
        except Exception:
            return {}

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "destination": self.destination,
            "destinations_list": self.get_destinations(),
            "origin": self.origin,
            "start_date": self.start_date.isoformat() if self.start_date else None,
            "end_date": self.end_date.isoformat() if self.end_date else None,
            "duration_days": self.duration_days,
            "num_travelers": self.num_travelers,
            "trip_type": self.trip_type,
            "travel_category": self.travel_category,
            "budget_total": self.budget_total,
            "budget_currency": self.budget_currency,
            "budget_per_day": self.budget_per_day,
            "accommodation_type": self.accommodation_type,
            "transport_mode": self.transport_mode,
            "interests": self.get_interests(),
            "status": self.status,
            "sustainability_score": self.sustainability_score,
            "carbon_footprint": self.carbon_footprint,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class ItineraryDay(db.Model):
    """Day-wise itinerary model."""
    __tablename__ = "itinerary_days"

    id = db.Column(db.Integer, primary_key=True)
    trip_id = db.Column(db.Integer, db.ForeignKey("trips.id"), nullable=False)
    day_number = db.Column(db.Integer, nullable=False)
    date = db.Column(db.Date)
    title = db.Column(db.String(300))
    description = db.Column(db.Text)
    location = db.Column(db.String(300))
    activities = db.Column(db.Text, default="[]")  # JSON list of activities
    accommodation = db.Column(db.Text)  # JSON
    meals = db.Column(db.Text, default="[]")  # JSON list
    transport = db.Column(db.Text)  # JSON
    estimated_cost = db.Column(db.Float, default=0.0)
    notes = db.Column(db.Text)
    weather_forecast = db.Column(db.Text)  # JSON
    order = db.Column(db.Integer, default=0)

    def get_activities(self):
        try:
            return json.loads(self.activities)
        except Exception:
            return []

    def to_dict(self):
        return {
            "id": self.id,
            "trip_id": self.trip_id,
            "day_number": self.day_number,
            "date": self.date.isoformat() if self.date else None,
            "title": self.title,
            "description": self.description,
            "location": self.location,
            "activities": self.get_activities(),
            "estimated_cost": self.estimated_cost,
            "notes": self.notes,
        }


class Expense(db.Model):
    """Expense tracking model."""
    __tablename__ = "expenses"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    trip_id = db.Column(db.Integer, db.ForeignKey("trips.id"), nullable=True)
    title = db.Column(db.String(300), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    currency = db.Column(db.String(10), default="INR")
    category = db.Column(db.String(50))  # flights, hotels, food, transport, activities, shopping, misc
    date = db.Column(db.Date, default=datetime.utcnow().date)
    description = db.Column(db.Text)
    receipt_url = db.Column(db.String(500))
    is_shared = db.Column(db.Boolean, default=False)
    paid_by = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "amount": self.amount,
            "currency": self.currency,
            "category": self.category,
            "date": self.date.isoformat() if self.date else None,
            "description": self.description,
        }


class SavedPlace(db.Model):
    """Saved places / wishlist model."""
    __tablename__ = "saved_places"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    name = db.Column(db.String(300), nullable=False)
    place_type = db.Column(db.String(50))  # destination, hotel, restaurant, attraction
    country = db.Column(db.String(100))
    city = db.Column(db.String(100))
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    description = db.Column(db.Text)
    image_url = db.Column(db.String(500))
    rating = db.Column(db.Float)
    notes = db.Column(db.Text)
    tags = db.Column(db.Text, default="[]")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "place_type": self.place_type,
            "country": self.country,
            "city": self.city,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "description": self.description,
            "image_url": self.image_url,
            "rating": self.rating,
            "notes": self.notes,
        }


class Booking(db.Model):
    """Booking management model."""
    __tablename__ = "bookings"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    trip_id = db.Column(db.Integer, db.ForeignKey("trips.id"), nullable=True)
    booking_type = db.Column(db.String(30), nullable=False)  # flight, hotel, car, activity, tour
    booking_ref = db.Column(db.String(100))
    provider = db.Column(db.String(200))
    title = db.Column(db.String(300))
    details = db.Column(db.Text)  # JSON
    amount = db.Column(db.Float)
    currency = db.Column(db.String(10), default="INR")
    status = db.Column(db.String(30), default="pending")  # pending, confirmed, cancelled, completed
    check_in = db.Column(db.DateTime)
    check_out = db.Column(db.DateTime)
    confirmation_url = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "booking_type": self.booking_type,
            "booking_ref": self.booking_ref,
            "provider": self.provider,
            "title": self.title,
            "amount": self.amount,
            "currency": self.currency,
            "status": self.status,
            "check_in": self.check_in.isoformat() if self.check_in else None,
            "check_out": self.check_out.isoformat() if self.check_out else None,
        }


class ChatSession(db.Model):
    """AI Chat session model."""
    __tablename__ = "chat_sessions"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    session_id = db.Column(db.String(100), unique=True, nullable=False, index=True)
    title = db.Column(db.String(300), default="New Chat")
    context = db.Column(db.Text, default="{}")  # JSON context/memory
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    messages = db.relationship("ChatMessage", backref="session", lazy="dynamic", cascade="all, delete-orphan")

    def get_context(self):
        try:
            return json.loads(self.context)
        except Exception:
            return {}

    def to_dict(self):
        return {
            "id": self.id,
            "session_id": self.session_id,
            "title": self.title,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class ChatMessage(db.Model):
    """Individual chat message model."""
    __tablename__ = "chat_messages"

    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.Integer, db.ForeignKey("chat_sessions.id"), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # user, assistant, system
    content = db.Column(db.Text, nullable=False)
    msg_metadata = db.Column(db.Text, default="{}")  # JSON metadata (tool calls, etc.)
    tokens_used = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "role": self.role,
            "content": self.content,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Notification(db.Model):
    """User notification model."""
    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    title = db.Column(db.String(300), nullable=False)
    message = db.Column(db.Text)
    notification_type = db.Column(db.String(50))  # alert, reminder, info, warning, success
    category = db.Column(db.String(50))  # trip, weather, flight, hotel, budget, visa, general
    is_read = db.Column(db.Boolean, default=False)
    action_url = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "message": self.message,
            "notification_type": self.notification_type,
            "category": self.category,
            "is_read": self.is_read,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Destination(db.Model):
    """Curated destinations catalog model."""
    __tablename__ = "destinations"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    country = db.Column(db.String(100), nullable=False)
    continent = db.Column(db.String(50))
    city = db.Column(db.String(100))
    description = db.Column(db.Text)
    short_description = db.Column(db.String(500))
    image_url = db.Column(db.String(500))
    cover_image = db.Column(db.String(500))
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    avg_budget_per_day = db.Column(db.Float)
    currency = db.Column(db.String(10))
    best_time_to_visit = db.Column(db.String(200))
    climate = db.Column(db.String(100))
    visa_required = db.Column(db.Boolean, default=False)
    language = db.Column(db.String(100))
    timezone = db.Column(db.String(50))
    safety_rating = db.Column(db.Float, default=7.0)
    popularity_score = db.Column(db.Float, default=5.0)
    sustainability_score = db.Column(db.Float, default=5.0)
    tags = db.Column(db.Text, default="[]")  # JSON list: beach, mountain, culture, etc.
    highlights = db.Column(db.Text, default="[]")  # JSON list
    is_featured = db.Column(db.Boolean, default=False)
    is_trending = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def get_tags(self):
        try:
            return json.loads(self.tags)
        except Exception:
            return []

    def get_highlights(self):
        try:
            return json.loads(self.highlights)
        except Exception:
            return []

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "country": self.country,
            "continent": self.continent,
            "city": self.city,
            "description": self.description,
            "short_description": self.short_description,
            "image_url": self.image_url,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "avg_budget_per_day": self.avg_budget_per_day,
            "currency": self.currency,
            "best_time_to_visit": self.best_time_to_visit,
            "safety_rating": self.safety_rating,
            "popularity_score": self.popularity_score,
            "tags": self.get_tags(),
            "highlights": self.get_highlights(),
            "is_featured": self.is_featured,
            "is_trending": self.is_trending,
        }
