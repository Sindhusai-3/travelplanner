"""
Main Flask Application Entry Point — Travel Planner AI
"""
import os
import uuid
import logging
from flask import Flask, render_template, jsonify, send_from_directory
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from flask_mail import Mail
from dotenv import load_dotenv

load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)

# Extensions
jwt = JWTManager()
mail = Mail()


def create_app(config_name: str = None) -> Flask:
    """Application factory."""
    app = Flask(
        __name__,
        template_folder="frontend/templates",
        static_folder="frontend/static",
        static_url_path="/static",
    )

    # Load config
    from backend.config.settings import get_config, config_map
    cfg_name = config_name or os.getenv("FLASK_ENV", "development")
    app.config.from_object(config_map.get(cfg_name, config_map["default"])())

    # Ensure upload folder exists
    os.makedirs(app.config.get("UPLOAD_FOLDER", "frontend/static/uploads"), exist_ok=True)

    # Initialize database
    from backend.models.models import db
    db.init_app(app)

    # Initialize extensions
    jwt.init_app(app)
    mail.init_app(app)
    CORS(app, origins="*", supports_credentials=True)

    # Register blueprints
    _register_blueprints(app)

    # Register error handlers
    _register_error_handlers(app)

    # Create database tables
    with app.app_context():
        db.create_all()
        _seed_demo_data(app)

    logger.info("✅ Travel Planner AI application started successfully!")
    return app


def _register_blueprints(app: Flask):
    """Register all application blueprints."""
    from backend.routes.auth_routes import auth_bp
    from backend.routes.chat_routes import chat_bp
    from backend.routes.trip_routes import trip_bp
    from backend.routes.destination_routes import destination_bp
    from backend.routes.weather_routes import weather_bp
    from backend.routes.expense_routes import expense_bp
    from backend.routes.booking_routes import booking_bp
    from backend.routes.pages_routes import pages_bp

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(chat_bp, url_prefix="/api/chat")
    app.register_blueprint(trip_bp, url_prefix="/api/trips")
    app.register_blueprint(destination_bp, url_prefix="/api/destinations")
    app.register_blueprint(weather_bp, url_prefix="/api/weather")
    app.register_blueprint(expense_bp, url_prefix="/api/expenses")
    app.register_blueprint(booking_bp, url_prefix="/api/bookings")
    app.register_blueprint(pages_bp)


def _register_error_handlers(app: Flask):
    """Register global error handlers."""

    @app.errorhandler(404)
    def not_found(e):
        if hasattr(e, "description"):
            return jsonify({"error": "Not found", "message": str(e.description)}), 404
        return jsonify({"error": "Not found"}), 404

    @app.errorhandler(500)
    def server_error(e):
        logger.error(f"Server error: {e}")
        return jsonify({"error": "Internal server error"}), 500

    @app.errorhandler(401)
    def unauthorized(e):
        return jsonify({"error": "Unauthorized", "message": "Authentication required"}), 401

    @app.errorhandler(403)
    def forbidden(e):
        return jsonify({"error": "Forbidden", "message": "Access denied"}), 403

    @app.errorhandler(429)
    def ratelimit_handler(e):
        return jsonify({"error": "Rate limit exceeded", "message": str(e.description)}), 429


def _seed_demo_data(app: Flask):
    """Seed the database with demo destinations and admin user."""
    from backend.models.models import db, User, Destination
    import json

    # Seed admin user
    if not User.query.filter_by(email="admin@travelai.com").first():
        admin = User(
            email="admin@travelai.com",
            username="admin",
            full_name="Admin User",
            is_admin=True,
            is_verified=True,
            is_active=True,
        )
        admin.set_password("Admin@123456")
        db.session.add(admin)

    # Seed demo user
    if not User.query.filter_by(email="demo@travelai.com").first():
        demo_user = User(
            email="demo@travelai.com",
            username="demo_traveler",
            full_name="Alex Traveler",
            is_verified=True,
            is_active=True,
            travel_style="balanced",
            preferred_currency="INR",
        )
        demo_user.set_password("Demo@123456")
        db.session.add(demo_user)

    # Seed destinations
    if Destination.query.count() == 0:
        destinations_data = [
            {"name": "Paris", "country": "France", "continent": "Europe", "city": "Paris",
             "short_description": "The City of Light — romance, art, and world-class cuisine.",
             "avg_budget_per_day": 13500, "currency": "INR", "best_time_to_visit": "April–June, Sept–Oct",
             "safety_rating": 7.5, "popularity_score": 9.8, "sustainability_score": 7.0,
             "tags": json.dumps(["culture", "romance", "art", "food", "history"]),
             "highlights": json.dumps(["Eiffel Tower", "Louvre Museum", "Montmartre", "Seine River"]),
             "is_featured": True, "is_trending": False, "visa_required": False,
             "latitude": 48.8566, "longitude": 2.3522, "language": "French", "climate": "temperate"},
            {"name": "Tokyo", "country": "Japan", "continent": "Asia", "city": "Tokyo",
             "short_description": "Ultra-modern meets ancient tradition in this electric megacity.",
             "avg_budget_per_day": 10000, "currency": "INR", "best_time_to_visit": "March–May, Oct–Nov",
             "safety_rating": 9.5, "popularity_score": 9.6, "sustainability_score": 8.0,
             "tags": json.dumps(["culture", "food", "technology", "anime", "history"]),
             "highlights": json.dumps(["Senso-ji Temple", "Shibuya Crossing", "Mt. Fuji", "Tsukiji Market"]),
             "is_featured": True, "is_trending": True, "visa_required": False,
             "latitude": 35.6762, "longitude": 139.6503, "language": "Japanese", "climate": "humid subtropical"},
            {"name": "Bali", "country": "Indonesia", "continent": "Asia", "city": "Bali",
             "short_description": "Island of Gods — spiritual, scenic, and serene.",
             "avg_budget_per_day": 5000, "currency": "INR", "best_time_to_visit": "April–October",
             "safety_rating": 8.0, "popularity_score": 9.2, "sustainability_score": 6.5,
             "tags": json.dumps(["beach", "spirituality", "nature", "surf", "yoga"]),
             "highlights": json.dumps(["Tanah Lot Temple", "Ubud Rice Terraces", "Mount Agung", "Seminyak Beach"]),
             "is_featured": True, "is_trending": True, "visa_required": False,
             "latitude": -8.3405, "longitude": 115.0920, "language": "Balinese/Indonesian", "climate": "tropical"},
            {"name": "New York City", "country": "USA", "continent": "North America", "city": "New York",
             "short_description": "The city that never sleeps — iconic skyline and endless energy.",
             "avg_budget_per_day": 16600, "currency": "INR", "best_time_to_visit": "April–June, Sept–Nov",
             "safety_rating": 7.0, "popularity_score": 9.7, "sustainability_score": 6.8,
             "tags": json.dumps(["culture", "food", "nightlife", "shopping", "art"]),
             "highlights": json.dumps(["Times Square", "Central Park", "Statue of Liberty", "Broadway"]),
             "is_featured": True, "is_trending": False, "visa_required": True,
             "latitude": 40.7128, "longitude": -74.0060, "language": "English", "climate": "humid continental"},
            {"name": "Santorini", "country": "Greece", "continent": "Europe", "city": "Fira",
             "short_description": "Iconic white-washed cliffs, blue domes, and breathtaking sunsets.",
             "avg_budget_per_day": 16200, "currency": "INR", "best_time_to_visit": "May–October",
             "safety_rating": 9.0, "popularity_score": 9.4, "sustainability_score": 7.2,
             "tags": json.dumps(["romance", "beach", "architecture", "sunset", "luxury"]),
             "highlights": json.dumps(["Oia Sunset", "Caldera Views", "Red Beach", "Akrotiri Ruins"]),
             "is_featured": True, "is_trending": False, "visa_required": False,
             "latitude": 36.3932, "longitude": 25.4615, "language": "Greek", "climate": "mediterranean"},
            {"name": "Maldives", "country": "Maldives", "continent": "Asia", "city": "Malé",
             "short_description": "Paradise on Earth — crystal waters, overwater bungalows, and coral reefs.",
             "avg_budget_per_day": 29000, "currency": "INR", "best_time_to_visit": "November–April",
             "safety_rating": 8.5, "popularity_score": 9.5, "sustainability_score": 7.8,
             "tags": json.dumps(["luxury", "beach", "diving", "honeymoon", "relaxation"]),
             "highlights": json.dumps(["Overwater Bungalows", "Coral Reefs", "Bioluminescent Beach", "Whale Shark Diving"]),
             "is_featured": True, "is_trending": False, "visa_required": False,
             "latitude": 3.2028, "longitude": 73.2207, "language": "Dhivehi", "climate": "tropical"},
            {"name": "Barcelona", "country": "Spain", "continent": "Europe", "city": "Barcelona",
             "short_description": "Gaudí's architecture, world-class beaches, and legendary nightlife.",
             "avg_budget_per_day": 11700, "currency": "INR", "best_time_to_visit": "May–June, Sept–Oct",
             "safety_rating": 7.2, "popularity_score": 9.3, "sustainability_score": 7.5,
             "tags": json.dumps(["architecture", "beach", "food", "nightlife", "culture"]),
             "highlights": json.dumps(["Sagrada Família", "Park Güell", "La Boqueria Market", "Gothic Quarter"]),
             "is_featured": True, "is_trending": True, "visa_required": False,
             "latitude": 41.3851, "longitude": 2.1734, "language": "Spanish/Catalan", "climate": "mediterranean"},
            {"name": "Dubai", "country": "UAE", "continent": "Asia", "city": "Dubai",
             "short_description": "Futuristic skyline, luxury shopping, and desert adventures.",
             "avg_budget_per_day": 16600, "currency": "INR", "best_time_to_visit": "November–March",
             "safety_rating": 9.2, "popularity_score": 9.1, "sustainability_score": 5.5,
             "tags": json.dumps(["luxury", "shopping", "architecture", "desert", "beaches"]),
             "highlights": json.dumps(["Burj Khalifa", "Dubai Mall", "Desert Safari", "Palm Jumeirah"]),
             "is_featured": False, "is_trending": True, "visa_required": True,
             "latitude": 25.2048, "longitude": 55.2708, "language": "Arabic/English", "climate": "desert"},
            {"name": "Cape Town", "country": "South Africa", "continent": "Africa", "city": "Cape Town",
             "short_description": "Where mountains meet ocean — wildlife, wine, and wonder.",
             "avg_budget_per_day": 7500, "currency": "INR", "best_time_to_visit": "November–April",
             "safety_rating": 6.0, "popularity_score": 8.8, "sustainability_score": 7.0,
             "tags": json.dumps(["nature", "wildlife", "wine", "beach", "adventure"]),
             "highlights": json.dumps(["Table Mountain", "Cape of Good Hope", "Boulders Beach Penguins", "Winelands"]),
             "is_featured": False, "is_trending": True, "visa_required": False,
             "latitude": -33.9249, "longitude": 18.4241, "language": "English/Afrikaans/Zulu", "climate": "mediterranean"},
            {"name": "Kyoto", "country": "Japan", "continent": "Asia", "city": "Kyoto",
             "short_description": "Ancient temples, geisha culture, and autumn foliage perfection.",
             "avg_budget_per_day": 8300, "currency": "INR", "best_time_to_visit": "March–May, Oct–Nov",
             "safety_rating": 9.5, "popularity_score": 9.0, "sustainability_score": 8.2,
             "tags": json.dumps(["temples", "culture", "geisha", "gardens", "tradition"]),
             "highlights": json.dumps(["Fushimi Inari", "Arashiyama Bamboo", "Kinkaku-ji", "Gion District"]),
             "is_featured": False, "is_trending": False, "visa_required": False,
             "latitude": 35.0116, "longitude": 135.7681, "language": "Japanese", "climate": "humid subtropical"},
            {"name": "Tbilisi", "country": "Georgia", "continent": "Europe", "city": "Tbilisi",
             "short_description": "Europe's best-kept secret — wine, hot springs, and fairy-tale old town.",
             "avg_budget_per_day": 3700, "currency": "INR", "best_time_to_visit": "April–June, Sept–Nov",
             "safety_rating": 8.8, "popularity_score": 7.5, "sustainability_score": 6.8,
             "tags": json.dumps(["budget", "wine", "culture", "history", "food"]),
             "highlights": json.dumps(["Old Town", "Narikala Fortress", "Sulfur Baths", "Georgian Wine Tours"]),
             "is_featured": False, "is_trending": True, "visa_required": False,
             "latitude": 41.7151, "longitude": 44.8271, "language": "Georgian", "climate": "humid subtropical"},
            {"name": "Machu Picchu", "country": "Peru", "continent": "South America", "city": "Cusco",
             "short_description": "Lost city of the Incas — ancient wonder in the clouds.",
             "avg_budget_per_day": 6600, "currency": "INR", "best_time_to_visit": "May–September",
             "safety_rating": 7.8, "popularity_score": 9.3, "sustainability_score": 8.5,
             "tags": json.dumps(["history", "hiking", "archaeology", "mountains", "wonder"]),
             "highlights": json.dumps(["Inca Citadel", "Sun Gate Trek", "Huayna Picchu", "Inca Trail"]),
             "is_featured": False, "is_trending": False, "visa_required": False,
             "latitude": -13.1631, "longitude": -72.5450, "language": "Spanish/Quechua", "climate": "subtropical highland"},
        ]
        for dest_data in destinations_data:
            dest = Destination(**dest_data)
            db.session.add(dest)

    if not Destination.query.filter_by(name="India").first():
        db.session.add(Destination(
            name="India",
            country="India",
            continent="Asia",
            city="Delhi",
            short_description="A vivid mix of historic cities, Himalayan landscapes, beaches, food, and festivals.",
            avg_budget_per_day=55,
            currency="INR",
            best_time_to_visit="October-March",
            safety_rating=7.4,
            popularity_score=9.4,
            sustainability_score=7.1,
            tags=json.dumps(["culture", "food", "history", "nature", "spirituality"]),
            highlights=json.dumps(["Delhi", "Jaipur", "Agra", "Kerala Backwaters", "Goa", "Varanasi"]),
            is_featured=True,
            is_trending=True,
            visa_required=True,
            latitude=20.5937,
            longitude=78.9629,
            language="Hindi/English",
            climate="varied",
        ))

    try:
        db.session.commit()
        logger.info("✅ Demo data seeded successfully")
    except Exception as e:
        db.session.rollback()
        logger.warning(f"Demo data seeding skipped (may already exist): {e}")


# Create application instance
app = create_app()

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    debug = os.getenv("FLASK_DEBUG", "True").lower() == "true"
    logger.info(f"🚀 Starting Travel Planner AI on http://localhost:{port}")
    app.run(host="0.0.0.0", port=port, debug=debug)
