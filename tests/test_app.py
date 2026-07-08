"""
Basic tests for TravelAI application.
Run: pytest tests/ -v
"""
import pytest
import json
from app import create_app
from backend.models.models import db as _db


@pytest.fixture(scope="session")
def app():
    """Create test application."""
    app = create_app("testing")
    with app.app_context():
        _db.create_all()
        yield app
        _db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def auth_headers(client):
    """Get JWT tokens for demo user."""
    res = client.post("/api/auth/demo-login", content_type="application/json")
    data = json.loads(res.data)
    token = data.get("access_token", "")
    return {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}


# ── Home Page ─────────────────────────────────────────────
class TestPages:
    def test_home_returns_200(self, client):
        res = client.get("/")
        assert res.status_code == 200

    def test_chat_page(self, client):
        res = client.get("/chat")
        assert res.status_code == 200

    def test_login_page(self, client):
        res = client.get("/login")
        assert res.status_code == 200

    def test_dashboard_page(self, client):
        res = client.get("/dashboard")
        assert res.status_code == 200

    def test_destinations_page(self, client):
        res = client.get("/destinations")
        assert res.status_code == 200

    def test_trip_planner_page(self, client):
        res = client.get("/trip-planner")
        assert res.status_code == 200

    def test_budget_page(self, client):
        res = client.get("/budget")
        assert res.status_code == 200


# ── Authentication ────────────────────────────────────────
class TestAuth:
    def test_demo_login(self, client):
        res = client.post("/api/auth/demo-login")
        assert res.status_code == 200
        data = json.loads(res.data)
        assert "access_token" in data
        assert "user" in data

    def test_register(self, client):
        res = client.post("/api/auth/register",
            json={"email": "test@example.com", "username": "testuser", "password": "Test@12345"})
        assert res.status_code in [201, 409]  # 409 if already exists

    def test_register_with_email_and_password_only(self, client):
        res = client.post("/api/auth/register",
            json={"email": "emailonly@example.com", "password": "Test@12345"})
        assert res.status_code in [201, 409]
        data = json.loads(res.data)
        if res.status_code == 201:
            assert data["user"]["email"] == "emailonly@example.com"
            assert data["user"]["username"].startswith("emailonly")

    def test_login_invalid(self, client):
        res = client.post("/api/auth/login",
            json={"email": "nonexistent@test.com", "password": "wrongpass"})
        assert res.status_code == 401

    def test_get_me_requires_auth(self, client):
        res = client.get("/api/auth/me")
        assert res.status_code == 401

    def test_get_me_with_auth(self, client, auth_headers):
        res = client.get("/api/auth/me", headers=auth_headers)
        assert res.status_code == 200
        data = json.loads(res.data)
        assert "user" in data


# ── Destinations ─────────────────────────────────────────
class TestDestinations:
    def test_get_destinations(self, client):
        res = client.get("/api/destinations/")
        assert res.status_code == 200
        data = json.loads(res.data)
        assert "destinations" in data
        assert "total" in data

    def test_get_featured(self, client):
        res = client.get("/api/destinations/featured")
        assert res.status_code == 200

    def test_get_trending(self, client):
        res = client.get("/api/destinations/trending")
        assert res.status_code == 200

    def test_search_destinations(self, client):
        res = client.get("/api/destinations/search?q=Paris")
        assert res.status_code == 200
        data = json.loads(res.data)
        assert "results" in data

    def test_search_too_short(self, client):
        res = client.get("/api/destinations/search?q=P")
        assert res.status_code == 200
        data = json.loads(res.data)
        assert data["results"] == []


# ── Trips ────────────────────────────────────────────────
class TestTrips:
    def test_get_trips_requires_auth(self, client):
        res = client.get("/api/trips/")
        assert res.status_code == 401

    def test_get_trips_with_auth(self, client, auth_headers):
        res = client.get("/api/trips/", headers=auth_headers)
        assert res.status_code == 200

    def test_create_trip(self, client, auth_headers):
        res = client.post("/api/trips/", headers=auth_headers,
            json={"title": "Test Trip to Tokyo", "destination": "Tokyo"})
        assert res.status_code == 201
        data = json.loads(res.data)
        assert "trip" in data

    def test_create_trip_missing_fields(self, client, auth_headers):
        res = client.post("/api/trips/", headers=auth_headers, json={"title": "No Destination"})
        assert res.status_code == 400


# ── Chat ─────────────────────────────────────────────────
class TestChat:
    def test_send_message_guest(self, client):
        res = client.post("/api/chat/message",
            json={"message": "Hello, can you help me plan a trip?"})
        assert res.status_code == 200
        data = json.loads(res.data)
        assert "message" in data
        assert "session_id" in data

    def test_send_empty_message(self, client):
        res = client.post("/api/chat/message", json={"message": ""})
        assert res.status_code == 400

    def test_quick_plan(self, client):
        res = client.post("/api/chat/quick-plan",
            json={"destination": "Paris", "duration_days": 5})
        assert res.status_code == 200


# ── Weather ───────────────────────────────────────────────
class TestWeather:
    def test_get_weather(self, client):
        res = client.get("/api/weather/current?city=Paris")
        assert res.status_code == 200
        data = json.loads(res.data)
        assert "weather" in data

    def test_get_currency(self, client):
        res = client.get("/api/weather/currency?base=USD&target=EUR")
        assert res.status_code == 200
        data = json.loads(res.data)
        assert "rate" in data


# ── Expenses ──────────────────────────────────────────────
class TestExpenses:
    def test_get_expenses_requires_auth(self, client):
        res = client.get("/api/expenses/")
        assert res.status_code == 401

    def test_add_expense(self, client, auth_headers):
        res = client.post("/api/expenses/", headers=auth_headers,
            json={"title": "Hotel Night 1", "amount": 120.0, "category": "hotels"})
        assert res.status_code == 201
