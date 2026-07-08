# ✈️ TravelAI — AI-Powered Travel Planner

<div align="center">

![TravelAI Banner](https://images.unsplash.com/photo-1488085061387-422e29b40080?w=1200&h=300&fit=crop)

**An enterprise-grade AI Travel Planning SaaS platform built with Flask + IBM Watsonx.ai (Granite Models)**

[![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-3.0-green?logo=flask)](https://flask.palletsprojects.com)
[![IBM Watsonx](https://img.shields.io/badge/IBM-Watsonx.ai-0043CE?logo=ibm)](https://www.ibm.com/watsonx)
[![IBM Granite](https://img.shields.io/badge/IBM-Granite%20AI-0043CE?logo=ibm)](https://www.ibm.com/granite)
[![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-7952B3?logo=bootstrap)](https://getbootstrap.com)
[![License](https://img.shields.io/badge/License-MIT-yellow)](LICENSE)

[Live Demo](#) · [Documentation](#architecture) · [API Reference](#api-endpoints) · [Deploy](#deployment)

</div>

---

## 🌟 Features

### 🤖 AI Travel Agent (Aria)
- **IBM Watsonx.ai + Granite Models** — Real AI responses, not pre-scripted replies
- **Natural language conversations** — Ask anything about travel
- **Context-aware memory** — Remembers your preferences across the conversation
- **Personalized itineraries** — Day-by-day schedules tailored to your budget, style & interests
- **Multi-step planning** — Handles complex multi-city, multi-week trips
- **AGENT_INSTRUCTIONS system** — Fully customizable AI personality without touching app logic

### 🗺️ Trip Planning
- ✅ Create & manage unlimited trips
- ✅ AI-powered itinerary generation (hour-by-hour)
- ✅ Multi-city route optimization
- ✅ Drag & drop itinerary builder
- ✅ Day-wise activity scheduling
- ✅ Trip types: Solo, Couple, Family, Group, Business, Honeymoon, Adventure, Eco

### 💰 Budget & Finance
- ✅ Budget calculator with category breakdown
- ✅ Expense tracker with categories
- ✅ Live currency converter
- ✅ AI budget optimization tips
- ✅ Cost estimation per destination

### 🏨 Travel Services
- ✅ Hotel recommendations (via AI)
- ✅ Flight finder tips
- ✅ Restaurant suggestions
- ✅ Local attraction guides
- ✅ Hidden gems discovery

### 🛡️ Safety & Travel Essentials
- ✅ Visa requirements assistant
- ✅ Travel safety scores
- ✅ Health & vaccination advice
- ✅ Emergency contacts
- ✅ Scam alerts & local laws

### 🌦️ Intelligence
- ✅ Live weather forecasts (OpenWeatherMap)
- ✅ Weather-based recommendations
- ✅ Best time to visit analysis
- ✅ Seasonal packing suggestions

### 🌿 Sustainability
- ✅ Carbon footprint calculator
- ✅ Eco travel score
- ✅ Sustainable hotel preferences
- ✅ Green transport suggestions

---

## 🏗️ Architecture

```
travel_planner/
├── app.py                          # Flask application entry point
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env.example
│
├── backend/
│   ├── agents/
│   │   └── travel_agent.py         # IBM Watsonx.ai client + AGENT_INSTRUCTIONS
│   ├── config/
│   │   └── settings.py             # Configuration classes
│   ├── models/
│   │   └── models.py               # SQLAlchemy database models
│   └── routes/
│       ├── auth_routes.py          # JWT authentication
│       ├── chat_routes.py          # AI chat conversations
│       ├── trip_routes.py          # Trip management
│       ├── destination_routes.py   # Destination catalog
│       ├── weather_routes.py       # Weather, currency, expenses, bookings
│       ├── expense_routes.py
│       ├── booking_routes.py
│       └── pages_routes.py         # HTML page serving
│
├── frontend/
│   ├── templates/
│   │   ├── index.html              # Landing page (premium UI)
│   │   ├── chat.html               # AI Chat assistant
│   │   ├── dashboard.html          # User dashboard
│   │   ├── destinations.html       # Destination explorer
│   │   ├── trip_planner.html       # Trip management
│   │   └── budget.html             # Budget planner
│   └── static/
│       └── css/
│           └── main.css            # Premium CSS (Glassmorphism + themes)
│
└── tests/
    └── test_app.py                 # Pytest test suite
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- IBM Cloud account (free tier works!)
- IBM Watsonx.ai project (free sandbox available)

### 1. Clone & Install

```bash
git clone https://github.com/your-username/travelai.git
cd travelai/travel_planner
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` and add your credentials:

```env
# Required: IBM Watsonx.ai
IBM_API_KEY=your_ibm_cloud_api_key
IBM_PROJECT_ID=your_watsonx_project_id
IBM_WATSONX_URL=https://us-south.ml.cloud.ibm.com
IBM_MODEL_ID=ibm/granite-3-3-8b-instruct

# Optional: Enhances weather & currency features
OPENWEATHERMAP_API_KEY=your_key
EXCHANGE_RATE_API_KEY=your_key
```

> **Note**: The app works in **demo mode** without IBM credentials — it uses pre-built responses. Add IBM credentials to unlock real AI.

### 3. Run

```bash
python app.py
```

Open **http://localhost:5000** 🚀

### Using Docker

```bash
docker-compose up
```

---

## 🔑 Getting IBM Watsonx.ai Credentials (Free!)

1. Go to [IBM Cloud](https://cloud.ibm.com) → Create a free account
2. Search for **"Watson Machine Learning"** → Create instance (Lite/Free tier)
3. Go to **IBM Watsonx.ai** → [https://dataplatform.cloud.ibm.com](https://dataplatform.cloud.ibm.com)
4. Create a **Project**
5. Copy your **Project ID** from project settings
6. Go to **IBM Cloud → Manage → Access** → Create an **API Key**
7. Add both to your `.env` file

---

## 🤖 Customizing the AI Agent

The `AGENT_INSTRUCTIONS` dictionary in [`backend/agents/travel_agent.py`](backend/agents/travel_agent.py) lets you fully customize Aria's behavior:

```python
AGENT_INSTRUCTIONS = {
    # Change the AI's name & personality
    "AGENT_NAME": "Aria",
    "AGENT_PERSONA": "You are a world-class AI Travel Planner...",
    "RESPONSE_TONE": "friendly",          # formal | friendly | casual | enthusiastic
    "RESPONSE_LANGUAGE": "en",           # Default language code
    
    # Adjust travel style defaults
    "DEFAULT_TRAVEL_STYLE": "balanced",  # budget | luxury | balanced | adventure | eco
    "MAX_ACTIVITIES_PER_DAY": 4,         # Limit daily activities (respect realistic timing)
    
    # Budget allocation rules
    "HOTEL_BUDGET_RATIO": 0.40,          # 40% of budget for accommodation
    "MEAL_BUDGET_RATIO": 0.25,           # 25% for food
    "EMERGENCY_FUND_PCT": 0.10,          # Reserve 10% emergency fund
    
    # Planning behavior
    "INCLUDE_HIDDEN_GEMS": True,         # Always suggest off-beaten-path spots
    "PLANNING_DEPTH": "detailed",        # basic | detailed | ultra-detailed
    "SAFETY_THRESHOLD": 5.0,             # Warn if destination safety < this score
    
    # Safety features
    "SAFETY_WARNINGS": "always",         # always | on_request | never
    "INCLUDE_VISA_INFO": True,
    "WOMEN_SAFETY_TIPS": True,
    
    # Sustainability
    "ECO_SCORE_REQUIRED": True,
    "CARBON_OFFSET_ADVICE": True,
}
```

**No restart needed** — changes to `AGENT_INSTRUCTIONS` are picked up on the next request.

---

## 📡 API Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Create new account |
| POST | `/api/auth/login` | Login with email/password |
| GET | `/api/auth/me` | Get current user profile |
| PUT | `/api/auth/me` | Update profile |
| POST | `/api/auth/refresh` | Refresh JWT token |
| POST | `/api/auth/demo-login` | Quick demo login |

### AI Chat
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/chat/message` | Send message to Aria (AI) |
| POST | `/api/chat/quick-plan` | Generate quick itinerary |
| GET | `/api/chat/sessions` | List chat sessions |
| GET | `/api/chat/sessions/:id/messages` | Get session messages |
| DELETE | `/api/chat/sessions/:id` | Delete session |

### Trips
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/trips/` | List user trips |
| POST | `/api/trips/` | Create new trip |
| GET | `/api/trips/:id` | Get trip details |
| PUT | `/api/trips/:id` | Update trip |
| DELETE | `/api/trips/:id` | Delete trip |
| POST | `/api/trips/:id/generate-itinerary` | AI itinerary generation |
| GET | `/api/trips/:id/days` | Get itinerary days |
| GET | `/api/trips/stats` | Get user stats |

### Destinations
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/destinations/` | List destinations (paginated) |
| GET | `/api/destinations/:id` | Get destination details |
| GET | `/api/destinations/featured` | Featured destinations |
| GET | `/api/destinations/trending` | Trending destinations |
| GET | `/api/destinations/search?q=` | Autocomplete search |
| GET | `/api/destinations/continents` | Continent breakdown |

### Weather & Utilities
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/weather/current?city=` | Current weather |
| GET | `/api/weather/forecast?city=` | 5-day forecast |
| GET | `/api/weather/currency?base=&target=` | Currency conversion |

### Expenses & Bookings
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET/POST | `/api/expenses/` | Manage expenses |
| DELETE | `/api/expenses/:id` | Delete expense |
| GET/POST | `/api/bookings/` | Manage bookings |

---

## 🎨 UI Pages

| Page | URL | Description |
|------|-----|-------------|
| Landing | `/` | Hero, features, destinations, demo planner |
| AI Chat | `/chat` | Full-featured AI travel assistant |
| Dashboard | `/dashboard` | Stats, trips, weather, budget overview |
| Destinations | `/destinations` | Browse & filter world destinations |
| Trip Planner | `/trip-planner` | Create & manage trips with AI |
| Budget | `/budget` | Expense tracker & budget calculator |
| Weather | `/explore/weather` | Weather details |
| Bookings | `/explore/bookings` | Booking management |
| Profile | `/explore/profile` | User profile |
| Settings | `/explore/settings` | App settings |
| Help | `/explore/help` | Help center |
| FAQ | `/explore/faq` | Frequently asked questions |
| Blog | `/explore/blog` | Travel blog |
| Pricing | `/explore/pricing` | Pricing plans |
| Contact | `/explore/contact` | Contact page |

---

## 🚀 Deployment

### IBM Cloud Code Engine (Recommended)

```bash
# Install IBM Cloud CLI
curl -fsSL https://clis.cloud.ibm.com/install/linux | sh
ibmcloud plugin install code-engine

# Login
ibmcloud login --apikey YOUR_API_KEY -r us-south
ibmcloud ce project create --name travelai

# Deploy from Docker Hub or ICR
ibmcloud ce app create \
  --name travelai \
  --image your-registry/travelai:latest \
  --port 5000 \
  --env IBM_API_KEY=your_key \
  --env IBM_PROJECT_ID=your_project_id \
  --min-scale 1
```

### Render (Free Tier)

1. Fork the repo on GitHub
2. Go to [render.com](https://render.com) → New Web Service
3. Connect your GitHub repo
4. Set build command: `pip install -r requirements.txt`
5. Set start command: `gunicorn app:app`
6. Add environment variables from `.env.example`
7. Deploy!

### Railway

```bash
railway init
railway up
railway vars set IBM_API_KEY=your_key IBM_PROJECT_ID=your_id
```

### Vercel (Serverless)

```bash
vercel --prod
```
Add `vercel.json` with Python runtime config.

### Docker Production

```bash
docker build -t travelai .
docker run -p 5000:5000 \
  -e IBM_API_KEY=your_key \
  -e IBM_PROJECT_ID=your_id \
  travelai
```

---

## 🧪 Running Tests

```bash
# Run all tests
pytest tests/ -v

# With coverage
pytest tests/ -v --cov=backend --cov-report=html
```

---

## 🔧 Development

```bash
# Install dev dependencies
pip install -r requirements.txt

# Run in debug mode
FLASK_ENV=development python app.py

# Format code
black backend/ app.py

# Lint
flake8 backend/ app.py --max-line-length=120
```

---

## 📊 Database Models

| Model | Description |
|-------|-------------|
| `User` | User accounts, preferences, travel style |
| `Trip` | Trip plans with AI-generated itineraries |
| `ItineraryDay` | Day-by-day schedule items |
| `Expense` | Expense tracking with categories |
| `Booking` | Flight, hotel, activity bookings |
| `SavedPlace` | Wishlist destinations |
| `ChatSession` | AI conversation sessions |
| `ChatMessage` | Individual messages with AI responses |
| `Notification` | User alerts and reminders |
| `Destination` | Curated destination catalog (12+ seeded) |

---

## 🌐 IBM Cloud Services Used

| Service | Purpose | Tier |
|---------|---------|------|
| **IBM Watsonx.ai** | AI model inference (Granite) | Free sandbox |
| **IBM Granite 3.3 8B** | Travel planning AI | Included |
| **IBM Cloud Code Engine** | App deployment | Free 100K vCPU-s |
| **IBM Cloud Object Storage** | File/image storage | Lite (25 GB) |

---

## 🤝 Demo Credentials

| Role | Email | Password |
|------|-------|----------|
| Admin | admin@travelai.com | Admin@123456 |
| Demo User | demo@travelai.com | Demo@123456 |

Or use the **"Demo Login"** button via `/api/auth/demo-login`

---

## 📜 License

MIT License — see [LICENSE](LICENSE) for details.

---

## 🙏 Built With

- **[Flask](https://flask.palletsprojects.com)** — Python web framework
- **[IBM Watsonx.ai](https://www.ibm.com/watsonx)** — Enterprise AI platform
- **[IBM Granite](https://www.ibm.com/granite)** — Foundation AI models
- **[Bootstrap 5](https://getbootstrap.com)** — Frontend framework
- **[SQLAlchemy](https://sqlalchemy.org)** — Database ORM
- **[Flask-JWT-Extended](https://flask-jwt-extended.readthedocs.io)** — JWT authentication

---

<div align="center">
Made with ❤️ using IBM Watsonx.ai & Flask | TravelAI 2025
</div>
