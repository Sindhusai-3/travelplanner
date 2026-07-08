"""Weather, expense, booking, and page routes."""
import os, json, requests
from datetime import datetime
from flask import Blueprint, request, jsonify, render_template, redirect, url_for
from flask_jwt_extended import jwt_required, get_jwt_identity
from backend.models.models import db, Expense, Booking, Trip

weather_bp = Blueprint("weather", __name__)
expense_bp = Blueprint("expenses", __name__)
booking_bp = Blueprint("bookings", __name__)
pages_bp = Blueprint("pages", __name__)


# ── WEATHER ──────────────────────────────────────────────────────────────────

@weather_bp.route("/current", methods=["GET"])
def get_weather():
    city = request.args.get("city", "Paris")
    api_key = os.getenv("OPENWEATHERMAP_API_KEY", "")
    if not api_key:
        return jsonify({"weather": _mock_weather(city)})
    try:
        url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"
        resp = requests.get(url, timeout=5)
        if resp.ok:
            data = resp.json()
            return jsonify({"weather": {
                "city": data.get("name"),
                "country": data.get("sys", {}).get("country"),
                "temp": data.get("main", {}).get("temp"),
                "feels_like": data.get("main", {}).get("feels_like"),
                "humidity": data.get("main", {}).get("humidity"),
                "description": data.get("weather", [{}])[0].get("description", ""),
                "icon": data.get("weather", [{}])[0].get("icon", ""),
                "wind_speed": data.get("wind", {}).get("speed"),
                "visibility": data.get("visibility"),
            }})
    except Exception:
        pass
    return jsonify({"weather": _mock_weather(city)})


@weather_bp.route("/forecast", methods=["GET"])
def get_forecast():
    city = request.args.get("city", "Paris")
    api_key = os.getenv("OPENWEATHERMAP_API_KEY", "")
    if not api_key:
        return jsonify({"forecast": _mock_forecast(city)})
    try:
        url = f"https://api.openweathermap.org/data/2.5/forecast?q={city}&appid={api_key}&units=metric&cnt=5"
        resp = requests.get(url, timeout=5)
        if resp.ok:
            data = resp.json()
            items = data.get("list", [])
            return jsonify({"forecast": [{
                "date": item.get("dt_txt", ""),
                "temp": item.get("main", {}).get("temp"),
                "description": item.get("weather", [{}])[0].get("description", ""),
                "icon": item.get("weather", [{}])[0].get("icon", ""),
            } for item in items]})
    except Exception:
        pass
    return jsonify({"forecast": _mock_forecast(city)})


@weather_bp.route("/currency", methods=["GET"])
def get_currency():
    base = request.args.get("base", "INR")
    target = request.args.get("target", "INR")
    api_key = os.getenv("EXCHANGE_RATE_API_KEY", "")
    if not api_key:
        rates = {"USD": 1.0, "EUR": 0.92, "GBP": 0.79, "JPY": 149.5, "INR": 83.2, "AED": 3.67, "AUD": 1.53}
        from_rate = rates.get(base, 1.0)
        to_rate = rates.get(target, 1.0)
        return jsonify({"rate": round(to_rate / from_rate, 4), "base": base, "target": target, "source": "demo"})
    try:
        url = f"https://v6.exchangerate-api.com/v6/{api_key}/pair/{base}/{target}"
        resp = requests.get(url, timeout=5)
        if resp.ok:
            data = resp.json()
            return jsonify({"rate": data.get("conversion_rate"), "base": base, "target": target})
    except Exception:
        pass
    return jsonify({"rate": 0.92, "base": base, "target": target, "source": "fallback"})


def _mock_weather(city: str) -> dict:
    city_key = (city or "Paris").strip().lower()
    demo_weather = {
        "paris": {"city": "Paris", "country": "FR", "temp": 22, "feels_like": 20, "humidity": 65, "description": "partly cloudy", "icon": "02d", "wind_speed": 3.5},
        "tokyo": {"city": "Tokyo", "country": "JP", "temp": 27, "feels_like": 29, "humidity": 72, "description": "humid with sun", "icon": "01d", "wind_speed": 4.1},
        "bali": {"city": "Bali", "country": "ID", "temp": 30, "feels_like": 34, "humidity": 80, "description": "tropical clouds", "icon": "04d", "wind_speed": 2.8},
        "dubai": {"city": "Dubai", "country": "AE", "temp": 38, "feels_like": 41, "humidity": 42, "description": "hot and clear", "icon": "01d", "wind_speed": 5.2},
        "new york": {"city": "New York", "country": "US", "temp": 25, "feels_like": 26, "humidity": 58, "description": "clear sky", "icon": "01d", "wind_speed": 3.9},
        "barcelona": {"city": "Barcelona", "country": "ES", "temp": 28, "feels_like": 30, "humidity": 61, "description": "sunny", "icon": "01d", "wind_speed": 4.4},
        "delhi": {"city": "Delhi", "country": "IN", "temp": 34, "feels_like": 38, "humidity": 56, "description": "warm haze", "icon": "02d", "wind_speed": 3.1},
        "mumbai": {"city": "Mumbai", "country": "IN", "temp": 29, "feels_like": 35, "humidity": 84, "description": "monsoon clouds", "icon": "10d", "wind_speed": 5.8},
        "india": {"city": "Delhi", "country": "IN", "temp": 34, "feels_like": 38, "humidity": 56, "description": "warm haze", "icon": "02d", "wind_speed": 3.1},
    }
    weather = demo_weather.get(city_key)
    if not weather:
        seed = sum(ord(char) for char in city_key)
        weather = {
            "city": city,
            "country": "",
            "temp": 18 + seed % 18,
            "feels_like": 17 + seed % 19,
            "humidity": 45 + seed % 45,
            "description": "partly cloudy",
            "icon": "02d",
            "wind_speed": round(2 + (seed % 45) / 10, 1),
        }
    return {**weather, "source": "demo (add OPENWEATHERMAP_API_KEY for live data)"}


def _mock_forecast(city: str) -> list:
    days = ["Mon", "Tue", "Wed", "Thu", "Fri"]
    temps = [22, 19, 24, 21, 23]
    icons = ["01d", "10d", "01d", "02d", "01d"]
    descs = ["sunny", "light rain", "sunny", "partly cloudy", "sunny"]
    return [{"date": days[i], "temp": temps[i], "icon": icons[i], "description": descs[i]} for i in range(5)]


# ── EXPENSES ─────────────────────────────────────────────────────────────────

@expense_bp.route("/", methods=["GET"])
@jwt_required()
def get_expenses():
    user_id = int(get_jwt_identity())
    trip_id = request.args.get("trip_id", type=int)
    query = Expense.query.filter_by(user_id=user_id)
    if trip_id:
        query = query.filter_by(trip_id=trip_id)
    expenses = query.order_by(Expense.date.desc()).all()
    total = sum(e.amount for e in expenses)
    by_category = {}
    for e in expenses:
        by_category[e.category or "misc"] = by_category.get(e.category or "misc", 0) + e.amount
    return jsonify({"expenses": [e.to_dict() for e in expenses], "total": total, "by_category": by_category})


@expense_bp.route("/", methods=["POST"])
@jwt_required()
def add_expense():
    user_id = int(get_jwt_identity())
    data = request.get_json() or {}
    if not data.get("title") or not data.get("amount"):
        return jsonify({"error": "Title and amount are required"}), 400
    expense = Expense(
        user_id=user_id,
        trip_id=data.get("trip_id"),
        title=data["title"],
        amount=float(data["amount"]),
        currency=data.get("currency", "INR"),
        category=data.get("category", "misc"),
        description=data.get("description", ""),
    )
    if data.get("date"):
        try:
            from datetime import date
            expense.date = date.fromisoformat(data["date"])
        except Exception:
            pass
    db.session.add(expense)
    db.session.commit()
    return jsonify({"message": "Expense added", "expense": expense.to_dict()}), 201


@expense_bp.route("/<int:expense_id>", methods=["DELETE"])
@jwt_required()
def delete_expense(expense_id):
    user_id = int(get_jwt_identity())
    expense = Expense.query.filter_by(id=expense_id, user_id=user_id).first()
    if not expense:
        return jsonify({"error": "Expense not found"}), 404
    db.session.delete(expense)
    db.session.commit()
    return jsonify({"message": "Expense deleted"})


# ── BOOKINGS ─────────────────────────────────────────────────────────────────

@booking_bp.route("/", methods=["GET"])
@jwt_required()
def get_bookings():
    user_id = int(get_jwt_identity())
    trip_id = request.args.get("trip_id", type=int)
    query = Booking.query.filter_by(user_id=user_id)
    if trip_id:
        query = query.filter_by(trip_id=trip_id)
    bookings = query.order_by(Booking.created_at.desc()).all()
    return jsonify({"bookings": [b.to_dict() for b in bookings], "total": len(bookings)})


@booking_bp.route("/", methods=["POST"])
@jwt_required()
def add_booking():
    user_id = int(get_jwt_identity())
    data = request.get_json() or {}
    booking = Booking(
        user_id=user_id,
        trip_id=data.get("trip_id"),
        booking_type=data.get("booking_type", "hotel"),
        booking_ref=data.get("booking_ref", ""),
        provider=data.get("provider", ""),
        title=data.get("title", ""),
        amount=data.get("amount", 0.0),
        currency=data.get("currency", "INR"),
        status=data.get("status", "confirmed"),
    )
    if data.get("check_in"):
        try:
            booking.check_in = datetime.fromisoformat(data["check_in"])
        except Exception:
            pass
    if data.get("check_out"):
        try:
            booking.check_out = datetime.fromisoformat(data["check_out"])
        except Exception:
            pass
    db.session.add(booking)
    db.session.commit()
    return jsonify({"message": "Booking added", "booking": booking.to_dict()}), 201


# ── PAGE ROUTES ───────────────────────────────────────────────────────────────

@pages_bp.route("/")
def index():
    return render_template("index.html")


@pages_bp.route("/chat")
def chat():
    return render_template("chat.html")


@pages_bp.route("/login")
def login_page():
    return render_template("login.html")


@pages_bp.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


@pages_bp.route("/destinations")
def destinations():
    return render_template("destinations.html")


@pages_bp.route("/trip-planner")
def trip_planner():
    return render_template("trip_planner.html")


@pages_bp.route("/budget")
def budget():
    return render_template("budget.html")


@pages_bp.route("/explore/<path:page>")
def explore_page(page):
    valid = {"weather", "bookings", "profile", "settings", "help", "pricing", "faq", "blog", "contact"}
    template_map = {
        "weather": "weather.html",
        "bookings": "bookings.html",
        "profile": "profile.html",
        "settings": "settings.html",
        "help": "help.html",
        "pricing": "pricing.html",
        "faq": "faq.html",
        "blog": "blog.html",
        "contact": "contact.html",
    }
    if page in template_map:
        try:
            return render_template(template_map[page])
        except Exception:
            pass
    return render_template("index.html")
