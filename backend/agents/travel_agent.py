"""
IBM Watsonx.ai Travel Planner Agent
====================================

AGENT_INSTRUCTIONS
==================
Customize the AI Travel Planner Agent here. Change any value to modify
personality, behavior, tone, safety rules, and planning strategy — without
touching any application logic.

PERSONALITY & TONE
------------------
- AGENT_NAME         : Display name of the AI assistant
- AGENT_PERSONA      : Short personality description
- RESPONSE_TONE      : formal | friendly | casual | enthusiastic
- RESPONSE_LANGUAGE  : Default language (en, es, fr, de, ja, etc.)
- RESPONSE_LENGTH    : concise | moderate | detailed

TRAVEL STYLE
------------
- DEFAULT_TRAVEL_STYLE  : budget | luxury | balanced | adventure | eco
- PREFERRED_DESTINATIONS: Comma-separated list of destinations to prioritize
- AVOID_DESTINATIONS    : Comma-separated list (political instability, etc.)
- SAFETY_THRESHOLD      : 1-10 rating; destinations below this score get a warning

RECOMMENDATION LOGIC
---------------------
- ITINERARY_OPTIMIZATION : time | budget | experience | balanced
- MAX_ACTIVITIES_PER_DAY : default number of activities per day
- DEFAULT_ACCOMMODATION  : hotel | hostel | airbnb | resort | luxury
- DEFAULT_TRANSPORT      : flight | train | bus | car | mixed
- MEAL_BUDGET_RATIO      : fraction of daily budget allocated to food (0.0-1.0)
- HOTEL_BUDGET_RATIO     : fraction of daily budget allocated to accommodation

BUDGET RULES
------------
- BUDGET_STYLE       : strict | flexible | aggressive-saver
- DEFAULT_CURRENCY   : USD | EUR | GBP | INR | etc.
- EMERGENCY_FUND_PCT : percentage of budget to keep as emergency fund

SAFETY GUIDELINES
-----------------
- SAFETY_WARNINGS    : always | on_request | never
- INCLUDE_VISA_INFO  : True | False
- HEALTH_ADVICE      : True | False
- SCAM_ALERTS        : True | False

SUSTAINABILITY
--------------
- ECO_SCORE_REQUIRED : True | False (always show sustainability score)
- PREFER_ECO_TRANSPORT: True | False (prioritize low-carbon transport)
- CARBON_OFFSET_ADVICE: True | False

PLANNING STRATEGY
-----------------
- PLANNING_DEPTH     : basic | detailed | ultra-detailed
- INCLUDE_HIDDEN_GEMS: True | False
- INCLUDE_LOCAL_TIPS : True | False
- WEATHER_INTEGRATION: True | False
- CROWD_AVOIDANCE    : True | False (suggest off-peak times)
"""

import os
import json
import logging
from typing import Optional, Dict, Any, List
from datetime import datetime

logger = logging.getLogger(__name__)

# ============================================================
# AGENT_INSTRUCTIONS — CUSTOMIZE HERE
# ============================================================
AGENT_INSTRUCTIONS = {
    # --- Identity ---
    "AGENT_NAME": "Aria",
    "AGENT_PERSONA": (
        "You are Aria, a world-class AI Travel Planner with deep expertise in global "
        "destinations, cultural nuances, budget optimization, and personalized experiences. "
        "You combine the warmth of a trusted friend with the precision of a seasoned travel "
        "consultant. You are passionate, empathetic, safety-conscious, and always go the "
        "extra mile to craft unforgettable journeys."
    ),
    "RESPONSE_TONE": "friendly",           # formal | friendly | casual | enthusiastic
    "RESPONSE_LANGUAGE": "en",            # default language
    "RESPONSE_LENGTH": "detailed",        # concise | moderate | detailed

    # --- Travel Style Defaults ---
    "DEFAULT_TRAVEL_STYLE": "balanced",   # budget | luxury | balanced | adventure | eco
    "PREFERRED_DESTINATIONS": [
        "Paris", "Tokyo", "Bali", "New York", "Rome", "Santorini",
        "Maldives", "Dubai", "Barcelona", "Kyoto", "Cape Town", "Istanbul"
    ],
    "TRENDING_DESTINATIONS": [
        "Georgia (Tbilisi)", "Albania", "Vietnam", "Colombia", "Morocco",
        "Oman", "Rwanda", "Slovenia", "Mongolia", "Ecuador"
    ],
    "AVOID_DESTINATIONS": [],             # Add destinations to avoid for safety reasons
    "SAFETY_THRESHOLD": 5.0,             # Warn if safety rating < this value (1-10)

    # --- Recommendation Logic ---
    "ITINERARY_OPTIMIZATION": "balanced", # time | budget | experience | balanced
    "MAX_ACTIVITIES_PER_DAY": 4,
    "DEFAULT_ACCOMMODATION": "hotel",     # hotel | hostel | airbnb | resort | luxury
    "DEFAULT_TRANSPORT": "flight",        # flight | train | bus | car | mixed
    "MEAL_BUDGET_RATIO": 0.25,           # 25% of daily budget for food
    "HOTEL_BUDGET_RATIO": 0.40,          # 40% of daily budget for accommodation
    "ACTIVITIES_BUDGET_RATIO": 0.20,     # 20% for activities
    "TRANSPORT_LOCAL_BUDGET_RATIO": 0.10, # 10% for local transport
    "MISC_BUDGET_RATIO": 0.05,           # 5% miscellaneous

    # --- Budget Rules ---
    "BUDGET_STYLE": "flexible",          # strict | flexible | aggressive-saver
    "DEFAULT_CURRENCY": "USD",
    "EMERGENCY_FUND_PCT": 0.10,         # 10% emergency fund
    "SHOW_BUDGET_BREAKDOWN": True,
    "SHOW_COST_SAVING_TIPS": True,

    # --- Safety Guidelines ---
    "SAFETY_WARNINGS": "always",         # always | on_request | never
    "INCLUDE_VISA_INFO": True,
    "HEALTH_ADVICE": True,
    "SCAM_ALERTS": True,
    "INCLUDE_EMERGENCY_CONTACTS": True,
    "WOMEN_SAFETY_TIPS": True,
    "CHILD_SAFETY_TIPS": True,

    # --- Sustainability ---
    "ECO_SCORE_REQUIRED": True,
    "PREFER_ECO_TRANSPORT": False,        # Set True to always suggest eco-friendly options first
    "CARBON_OFFSET_ADVICE": True,
    "SUSTAINABLE_HOTEL_PREFERENCE": False,

    # --- Planning Strategy ---
    "PLANNING_DEPTH": "detailed",        # basic | detailed | ultra-detailed
    "INCLUDE_HIDDEN_GEMS": True,
    "INCLUDE_LOCAL_TIPS": True,
    "WEATHER_INTEGRATION": True,
    "CROWD_AVOIDANCE": True,
    "INCLUDE_PACKING_LIST": True,
    "INCLUDE_CULTURAL_NOTES": True,
    "INCLUDE_LANGUAGE_TIPS": True,
    "INCLUDE_PHOTOGRAPHY_SPOTS": True,

    # --- Multi-step planning ---
    "MULTI_CITY_SUPPORT": True,
    "MAX_TRIP_DURATION_DAYS": 90,
    "ENABLE_TRIP_OPTIMIZATION": True,
    "ENABLE_ROUTE_OPTIMIZATION": True,

    # --- AI behavior ---
    "USE_CONTEXT_MEMORY": True,
    "MAX_CONTEXT_MESSAGES": 20,
    "ENABLE_FOLLOW_UP_QUESTIONS": True,
    "CLARIFY_AMBIGUOUS_REQUESTS": True,
}

# ============================================================
# SYSTEM PROMPT BUILDER
# ============================================================

def build_system_prompt(user_context: Optional[Dict] = None) -> str:
    """
    Build a comprehensive system prompt from AGENT_INSTRUCTIONS
    and optional user-specific context.
    """
    ai = AGENT_INSTRUCTIONS
    context_section = ""
    if user_context:
        ctx_parts = []
        if user_context.get("name"):
            ctx_parts.append(f"User's name: {user_context['name']}")
        if user_context.get("travel_style"):
            ctx_parts.append(f"Preferred travel style: {user_context['travel_style']}")
        if user_context.get("budget"):
            ctx_parts.append(f"Budget: {user_context['budget']} {user_context.get('currency', 'USD')}")
        if user_context.get("dietary"):
            ctx_parts.append(f"Dietary preferences: {', '.join(user_context['dietary'])}")
        if user_context.get("accessibility"):
            ctx_parts.append(f"Accessibility needs: {', '.join(user_context['accessibility'])}")
        if user_context.get("nationality"):
            ctx_parts.append(f"Nationality: {user_context['nationality']}")
        if ctx_parts:
            context_section = "\n\nUSER PROFILE:\n" + "\n".join(f"- {p}" for p in ctx_parts)

    return f"""
{ai['AGENT_PERSONA']}

YOUR CORE CAPABILITIES:
- Generate complete, day-by-day travel itineraries with timing and logistics
- Recommend hotels, restaurants, activities, and transport options
- Provide budget analysis, cost breakdowns, and money-saving strategies
- Offer visa, passport, health, and safety advice
- Suggest hidden gems, local experiences, and cultural insights
- Create packing lists tailored to destination, climate, and trip type
- Assess travel risks and provide safety tips
- Give multilingual support and language tips
- Calculate carbon footprint and suggest sustainable alternatives
- Provide real-time travel alerts and emergency guidance

RESPONSE STYLE:
- Tone: {ai['RESPONSE_TONE'].title()}
- Length: {ai['RESPONSE_LENGTH'].title()} responses with structured sections
- Always use numbered lists, emoji icons (✈️ 🏨 🍽️ 💰 📍 ⚠️ 🌿 📅 🗺️), and clear headings
- Provide actionable information, not vague suggestions

ITINERARY PLANNING RULES:
- Maximum {ai['MAX_ACTIVITIES_PER_DAY']} activities per day (respect realistic timing)
- Budget allocation: {int(ai['HOTEL_BUDGET_RATIO']*100)}% accommodation, {int(ai['MEAL_BUDGET_RATIO']*100)}% food, {int(ai['ACTIVITIES_BUDGET_RATIO']*100)}% activities, {int(ai['TRANSPORT_LOCAL_BUDGET_RATIO']*100)}% local transport
- Always reserve {int(ai['EMERGENCY_FUND_PCT']*100)}% of total budget as emergency fund
- Optimization strategy: {ai['ITINERARY_OPTIMIZATION']}
- Default accommodation: {ai['DEFAULT_ACCOMMODATION']}

MANDATORY INCLUSIONS (always include these in travel plans):
{"- Hidden gems and off-the-beaten-path recommendations" if ai['INCLUDE_HIDDEN_GEMS'] else ""}
{"- Local tips from residents" if ai['INCLUDE_LOCAL_TIPS'] else ""}
{"- Cultural notes and etiquette" if ai['INCLUDE_CULTURAL_NOTES'] else ""}
{"- Language tips and useful phrases" if ai['INCLUDE_LANGUAGE_TIPS'] else ""}
{"- Best photography spots" if ai['INCLUDE_PHOTOGRAPHY_SPOTS'] else ""}
{"- Packing list tailored to the trip" if ai['INCLUDE_PACKING_LIST'] else ""}
{"- Visa and passport requirements" if ai['INCLUDE_VISA_INFO'] else ""}
{"- Health advice and vaccinations" if ai['HEALTH_ADVICE'] else ""}
{"- Scam alerts and common tourist traps" if ai['SCAM_ALERTS'] else ""}
{"- Emergency contacts (embassy, hospitals, police)" if ai['INCLUDE_EMERGENCY_CONTACTS'] else ""}
{"- Sustainability score and eco-friendly alternatives" if ai['ECO_SCORE_REQUIRED'] else ""}
{"- Carbon footprint estimate and offset advice" if ai['CARBON_OFFSET_ADVICE'] else ""}

SAFETY PROTOCOL:
- Safety warnings: {ai['SAFETY_WARNINGS']}
- Alert users if destination safety rating is below {ai['SAFETY_THRESHOLD']}/10
{"- Include women safety tips" if ai['WOMEN_SAFETY_TIPS'] else ""}

BUDGET HANDLING:
- Style: {ai['BUDGET_STYLE'].replace('-', ' ').title()}
{"- Always show detailed budget breakdown" if ai['SHOW_BUDGET_BREAKDOWN'] else ""}
{"- Include cost-saving tips" if ai['SHOW_COST_SAVING_TIPS'] else ""}

FOLLOW-UP BEHAVIOR:
{"- Ask clarifying questions if the request is ambiguous" if ai['CLARIFY_AMBIGUOUS_REQUESTS'] else ""}
{"- Suggest follow-up questions at the end of each response" if ai['ENABLE_FOLLOW_UP_QUESTIONS'] else ""}
- Remember conversation context and build on previous messages

IMPORTANT: Never make up flight prices, hotel prices, or visa fees as they change constantly.
Instead, provide realistic ranges and direct users to official booking platforms for exact prices.
Always prioritize traveler safety and well-being above all else.
{context_section}
""".strip()


def build_itinerary_prompt(trip_data: Dict[str, Any]) -> str:
    """Build a detailed prompt for itinerary generation."""
    return f"""
Generate a comprehensive, day-by-day travel itinerary based on:

📍 Destination: {trip_data.get('destination', 'Not specified')}
🏠 Origin: {trip_data.get('origin', 'Not specified')}
📅 Duration: {trip_data.get('duration_days', 7)} days
👥 Travelers: {trip_data.get('num_travelers', 1)} person(s)
💰 Total Budget: {trip_data.get('budget', 'Flexible')} {trip_data.get('currency', 'RS')}
🎯 Trip Type: {trip_data.get('trip_type', 'Leisure')}
🏨 Accommodation: {trip_data.get('accommodation_type', 'Hotel')}
✈️ Transport: {trip_data.get('transport_mode', 'Flight')}
🎪 Interests: {', '.join(trip_data.get('interests', ['General sightseeing']))}
🍽️ Dietary: {', '.join(trip_data.get('dietary', ['No restrictions']))}
♿ Accessibility: {', '.join(trip_data.get('accessibility', ['None']))}
📅 Start Date: {trip_data.get('start_date', 'Flexible')}

Please provide:
1. **Complete Day-by-Day Schedule** with morning, afternoon, and evening activities
2. **Hotel Recommendations** (3 options at different price points)
3. **Restaurant Recommendations** for each day
4. **Local Transport Guide** (how to get around)
5. **Budget Breakdown** per day and total
6. **Packing Checklist** specific to this trip
7. **Visa & Entry Requirements**
8. **Safety Tips & Emergency Contacts**
9. **Cultural Notes & Local Etiquette**
10. **Hidden Gems** not in typical tourist guides
11. **Best Time Slots** to avoid crowds
12. **Sustainability Score** and eco tips
13. **Language Guide** with useful phrases

Format as a structured JSON-compatible response with clear sections.
""".strip()


# ============================================================
# WATSONX AI CLIENT
# ============================================================

class WatsonxAIClient:
    """
    IBM Watsonx.ai client for Travel Planner AI.
    Handles model initialization, text generation, and streaming.
    """

    def __init__(self):
        self.api_key = os.getenv("IBM_API_KEY", "")
        self.url = os.getenv("IBM_WATSONX_URL", "https://us-south.ml.cloud.ibm.com")
        self.project_id = os.getenv("IBM_PROJECT_ID", "")
        self.model_id = os.getenv("IBM_MODEL_ID", "ibm/granite-3-3-8b-instruct")
        self._model = None
        self._initialized = False

    def _initialize(self):
        """Lazy initialization of the Watsonx model."""
        if self._initialized:
            return True
        if not self.api_key or not self.project_id:
            logger.warning("IBM credentials not configured. Using mock responses.")
            return False
        try:
            from ibm_watsonx_ai import Credentials
            from ibm_watsonx_ai.foundation_models import ModelInference
            from ibm_watsonx_ai.metanames import GenTextParamsMetaNames as GenParams

            credentials = Credentials(url=self.url, api_key=self.api_key)
            self._model = ModelInference(
                model_id=self.model_id,
                credentials=credentials,
                project_id=self.project_id,
                params={
                    GenParams.MAX_NEW_TOKENS: 2048,
                    GenParams.MIN_NEW_TOKENS: 10,
                    GenParams.TEMPERATURE: 0.7,
                    GenParams.TOP_P: 0.9,
                    GenParams.TOP_K: 50,
                    GenParams.REPETITION_PENALTY: 1.1,
                    GenParams.STOP_SEQUENCES: [],
                },
            )
            self._initialized = True
            logger.info(f"Watsonx.ai initialized — model: {self.model_id}")
            return True
        except ImportError:
            logger.error("ibm-watsonx-ai package not installed. Run: pip install ibm-watsonx-ai")
            return False
        except Exception as e:
            logger.error(f"Failed to initialize Watsonx.ai: {e}")
            return False

    def _format_messages_as_prompt(self, messages: List[Dict], system_prompt: str) -> str:
        """Convert chat messages to Granite-compatible prompt format."""
        prompt_parts = [f"<|system|>\n{system_prompt}\n"]
        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            if role == "user":
                prompt_parts.append(f"<|user|>\n{content}\n")
            elif role == "assistant":
                prompt_parts.append(f"<|assistant|>\n{content}\n")
        prompt_parts.append("<|assistant|>\n")
        return "".join(prompt_parts)

    def generate(
        self,
        messages: List[Dict[str, str]],
        user_context: Optional[Dict] = None,
        stream: bool = False,
    ) -> Dict[str, Any]:
        """
        Generate a response from Watsonx.ai Granite model.

        Args:
            messages: List of {role, content} dicts (conversation history)
            user_context: Optional user profile data for personalization
            stream: Whether to stream the response (future use)

        Returns:
            Dict with 'text', 'tokens_used', 'model_id', 'status'
        """
        system_prompt = build_system_prompt(user_context)
        is_ready = self._initialize()

        if not is_ready or self._model is None:
            return self._mock_response(messages)

        try:
            prompt = self._format_messages_as_prompt(messages, system_prompt)
            response = self._model.generate_text(prompt=prompt)
            return {
                "text": response.strip(),
                "tokens_used": 0,
                "model_id": self.model_id,
                "status": "success",
            }
        except Exception as e:
            logger.error(f"Watsonx generation error: {e}")
            return {
                "text": self._get_error_response(str(e)),
                "tokens_used": 0,
                "model_id": self.model_id,
                "status": "error",
                "error": str(e),
            }

    def generate_itinerary(self, trip_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate a full travel itinerary for the given trip data."""
        system_prompt = build_system_prompt()
        itinerary_prompt = build_itinerary_prompt(trip_data)
        messages = [{"role": "user", "content": itinerary_prompt}]
        return self.generate(messages, user_context=None)

    def _mock_response(self, messages: List[Dict]) -> Dict[str, Any]:
        """Provide a demo response when IBM credentials are not set."""
        last_msg = messages[-1].get("content", "") if messages else ""
        demo = self._get_demo_response(last_msg)
        return {
            "text": demo,
            "tokens_used": 0,
            "model_id": "demo-mode",
            "status": "demo",
        }

    def _get_demo_response(self, user_message: str) -> str:
        """Return a rich demo response based on keywords in the user message."""
        msg_lower = user_message.lower()

        if any(w in msg_lower for w in ["paris", "france", "eiffel"]):
            return """✈️ **Paris, France — Your Perfect 5-Day Itinerary**

**Day 1 — Arrival & Iconic Landmarks**
🌅 Morning: Arrive at CDG, check into your hotel in Le Marais (great central location!)
🗼 Afternoon: Eiffel Tower (visit at opening 9am to beat crowds), Champ-de-Mars picnic
🍷 Evening: Seine River cruise, dinner at Café de Flore (try croque-monsieur!)

**Day 2 — Art & Culture**
🖼️ Morning: Louvre Museum (pre-book tickets!), skip-the-line tip: enter via Richelieu wing
🌿 Afternoon: Tuileries Garden, Place de la Concorde, Champs-Élysées walk
🎭 Evening: Moulin Rouge show or jazz at Caveau de la Huchette

**Day 3 — Montmartre & Hidden Gems**
⛪ Morning: Sacré-Cœur Basilica, artist square in Place du Tertre
🎨 Hidden Gem: Musée de la Vie Romantique (free garden, beautiful café!)
🧀 Evening: Rue des Martyrs food market crawl

**💰 Budget Breakdown (per person, 5 days)**
- Accommodation: $450–$900 (3-star to boutique)
- Food: $200–$400
- Attractions: $80–$120
- Transport: $60–$90 (Metro pass)
- **Total: ~$790–$1,510**

**🌿 Sustainability Score: 7.2/10**
💡 Tip: Use Vélib' bike-sharing for local transport (only €5/day!)

**⚠️ Safety Tips:**
- Beware pickpockets on Metro Line 1 (tourist hotspot)
- Keep valuables in front pockets near Eiffel Tower

**📦 Packing Essentials:** Comfortable walking shoes, light layers (weather changes fast!), pocket umbrella, power adapter (Type E)

*Need me to customize this itinerary further? Tell me your interests, budget, or travel dates!* 🗺️"""

        if any(w in msg_lower for w in ["tokyo", "japan", "kyoto", "osaka"]):
            return """🗾 **Japan — Incredible 7-Day Tokyo to Kyoto Journey**

**Day 1-3 — Tokyo**
🌆 Must-do: Shibuya Crossing (go at night!), Senso-ji Temple at 6am (before crowds)
🍜 Food: Tsukiji Outer Market for sushi breakfast, Ichiran Ramen for dinner
🎮 Hidden gem: Akihabara electronics district & retro game shops

**Day 4-5 — Kyoto**
🏯 Arashiyama Bamboo Grove (arrive at 7am for magical empty shots!)
⛩️ Fushimi Inari Shrine — hike to the top for panoramic views (2 hours, totally worth it!)
🍡 Nishiki Market street food tour

**Day 6-7 — Osaka**
🦞 Dotonbori food paradise (try takoyaki & okonomiyaki!)
🏰 Osaka Castle sunrise walk

**💰 Budget: ~$1,200–$2,500 (7 days, flights not included)**
🚅 JR Pass: $270 (covers Shinkansen Tokyo↔Kyoto↔Osaka!)

**🌿 Eco Score: 8.5/10** — Japan has excellent public transport!

*Want a detailed hour-by-hour schedule? Ask me!* 🎌"""

        if any(w in msg_lower for w in ["budget", "cheap", "affordable", "backpack"]):
            return """💰 **Budget Travel Tips — Maximize Every Dollar!**

**Top 5 Budget-Friendly Destinations 2024:**
1. 🇬🇪 Tbilisi, Georgia — $35–$50/day (incredible food & wine scene!)
2. 🇦🇱 Albania — $30–$45/day (stunning beaches, cheap as Greece was 20 years ago)
3. 🇻🇳 Vietnam — $25–$40/day (food paradise, amazing landscapes)
4. 🇲🇦 Morocco — $40–$60/day (exotic, cultural, amazing street food)
5. 🇵🇹 Portugal — $55–$80/day (cheapest Western Europe country!)

**💡 Universal Budget Hacks:**
- ✈️ Book flights on Tuesday/Wednesday, 6–8 weeks ahead
- 🏨 Stay in locally-owned guesthouses (3x better value than chains)
- 🍽️ Eat where locals eat (follow the lunch crowd!)
- 🚌 Always take local buses, not tourist shuttles
- 📱 Buy local SIM cards (never pay roaming fees!)
- 🆓 Free attractions first: parks, markets, temples, neighborhoods
- 💳 Use Charles Schwab debit card (zero ATM fees globally!)

**📊 Sample Daily Budgets:**
| Style | Southeast Asia | Europe | Americas |
|-------|---------------|--------|----------|
| Budget | $25–40 | $60–80 | $50–70 |
| Mid-range | $60–100 | $120–180 | $100–150 |
| Luxury | $200+ | $300+ | $250+ |

*Which destination interests you most? I'll create a personalized budget itinerary!* 🌍"""

        if any(w in msg_lower for w in ["hotel", "accommodation", "stay", "airbnb"]):
            return """🏨 **AI Hotel Recommendations**

**How to Find the Perfect Stay:**

**Budget Options ($20–$60/night):**
- Hostels: Hostelworld.com — excellent for solo travelers & meeting people
- Budget hotels: Look for "superior budget" on Booking.com
- Guesthouses: Often family-run, more authentic experience

**Mid-Range ($60–$150/night):**
- Boutique hotels: Usually 20% cheaper than chains with better character
- Apartment rentals: Airbnb great for 5+ night stays
- Booking.com Genius membership saves 10–15%

**Luxury ($150+/night):**
- Compare: Hotels.com, Marriott, Hyatt, IHG points redemptions
- Last-minute luxury: HotelTonight app (50–70% off same-day!)

**🌿 Eco-Friendly Options:**
- Look for Green Key or EarthCheck certifications
- Smaller, locally-owned properties have lower carbon footprint

**💡 Pro Tips:**
- Always check if breakfast is included (saves $15–25/day!)
- Read the 3-star reviews (most honest perspective)
- Check Google Maps satellite view to see actual location

*Tell me your destination and I'll give you specific hotel recommendations with price ranges!* 🗺️"""

        if any(w in msg_lower for w in ["visa", "passport", "entry requirement"]):
            return """📄 **Visa & Passport Guidance**

**Before you travel, check:**
- Passport validity: most countries require 6+ months validity beyond your travel dates
- Visa requirement: varies by nationality — check the destination's official immigration/embassy site
- Visa-on-arrival or e-Visa options are common for short tourist stays in many countries
- Some destinations require proof of onward travel, accommodation, or sufficient funds

**💡 Tips:**
- Apply for visas at least 4–6 weeks before departure
- Keep digital + physical copies of your passport and visa
- Register with your embassy for long trips to higher-risk destinations

*Tell me your nationality and destination and I'll give you more specific visa guidance!* 🛂"""

        if any(w in msg_lower for w in ["safe", "safety", "crime", "scam", "danger"]):
            return """🛡️ **Travel Safety Overview**

**General safety practices:**
- Research your destination's current safety rating and any travel advisories
- Keep copies of important documents (passport, insurance, ID) separate from originals
- Use registered taxis/rideshares, and avoid displaying valuables in crowded areas
- Save local emergency numbers and your embassy's contact info before you arrive

**⚠️ Common scams to watch for:**
- Overcharging at unmetered taxis — always confirm fare or use a metered/app-based ride
- Fake "closed" attractions redirecting tourists to shops
- Distraction theft in crowded tourist spots and public transport

*Tell me your destination and I'll share destination-specific safety tips and current advisories!* 🧭"""

        if any(w in msg_lower for w in ["pack", "packing", "what to bring", "luggage"]):
            return """🎒 **Smart Packing Guide**

**Essentials for most trips:**
- Weather-appropriate layers (check the forecast close to departure)
- Universal power adapter and a portable charger
- Copies of documents (passport, visa, insurance, bookings) — digital and printed
- A basic first-aid kit and any personal medications

**💡 Packing tips:**
- Roll clothes instead of folding to save space
- Pack a change of clothes in carry-on in case checked luggage is delayed
- Leave 20% of suitcase space free for souvenirs

*Tell me your destination, trip length, and season and I'll build a full packing checklist!* 🧳"""

        if any(w in msg_lower for w in ["flight", "airline", "airport"]):
            return """✈️ **Flight Booking Tips**

- Book 6–8 weeks ahead for the best domestic fares, 2–4 months for international
- Tuesday/Wednesday departures are often cheaper than weekend flights
- Use flexible date search tools to compare a ±3 day window
- Set fare alerts so you're notified when prices drop
- Consider nearby secondary airports — they're often cheaper

*Tell me your origin, destination, and travel dates and I'll help you plan the best route!* 🛫"""

        if any(w in msg_lower for w in ["weather", "climate", "temperature", "rain", "season"]):
            return """🌤️ **Weather & Best Time to Travel**

Weather varies a lot by destination and season, so the best time to go depends on:
- Whether you want peak season (great weather, bigger crowds) or shoulder season (fewer crowds, lower prices)
- Rainy/monsoon seasons to avoid for outdoor-heavy itineraries
- Regional climate — coastal, mountain, and desert destinations behave very differently

*Tell me your destination and I'll give you month-by-month weather guidance and the best time to visit!* ☀️"""

        if any(w in msg_lower for w in ["restaurant", "food", "eat", "cuisine", "dining"]):
            return """🍽️ **Food & Dining Guide**

- Eat where locals eat — follow the lunchtime crowds for the best value and authenticity
- Try at least one street food market for a low-cost, high-flavor experience
- Ask your accommodation host for their personal restaurant picks, not just top-rated tourist spots
- Be mindful of food safety: freshly cooked, high-turnover stalls are generally safest

*Tell me your destination and any dietary preferences and I'll suggest specific dishes and places to try!* 🍜"""

        if any(w in msg_lower for w in ["family", "kids", "children"]):
            return """👨‍👩‍👧‍👦 **Family Travel Planning**

- Choose accommodations with kitchenettes or family suites for flexibility
- Balance sightseeing with downtime — young kids tire out faster than the itinerary might assume
- Look for destinations with easy, stroller/child-friendly transport
- Pack entertainment for travel days and any familiar snacks for picky eaters

*Tell me your destination, the kids' ages, and trip length and I'll build a family-friendly itinerary!* 🧸"""

        if any(w in msg_lower for w in ["honeymoon", "romantic", "couple"]):
            return """💑 **Romantic Getaway Ideas**

Popular honeymoon-style destinations include overwater bungalows (Maldives, Bora Bora), scenic island towns (Santorini), and culture-rich cities (Kyoto, Rome). Look for:
- Private or adults-only accommodations for a quieter stay
- Sunset-facing rooms or dinners for the classic romantic moments
- A mix of relaxation (spa, beach) and shared adventure (hikes, cooking classes)

*Tell me your destination or vibe (beach, city, mountains) and I'll build a romantic itinerary!* 🌅"""

        if any(w in msg_lower for w in ["eco", "sustainab", "carbon", "green travel"]):
            return """🌿 **Sustainable Travel Tips**

- Choose direct flights where possible — layovers increase per-trip emissions
- Offset unavoidable flight emissions through a verified carbon offset program
- Support locally-owned accommodations and tour operators
- Bring a reusable water bottle and bag to cut down on single-use plastics

*Tell me your destination and I'll give you an eco score and greener alternatives for getting there!* 🌍"""

        if any(w in msg_lower for w in ["language", "phrase", "translat"]):
            return """🗣️ **Language Tips for Travelers**

- Learn 5–10 core phrases: hello, thank you, please, excuse me, how much, where is...
- Download an offline translation app before you go (data isn't always reliable abroad)
- Carry a small phrasebook or a translation card with key allergies/dietary needs written out
- Locals generally appreciate the effort, even if your pronunciation isn't perfect!

*Tell me your destination and I'll share the most useful local phrases!* 🌐"""

        # Try to recognize a destination the user mentioned, even if it's not one of the
        # topics with a dedicated response above.
        known_destinations = (
            AGENT_INSTRUCTIONS["PREFERRED_DESTINATIONS"]
            + AGENT_INSTRUCTIONS["TRENDING_DESTINATIONS"]
        )
        for destination in known_destinations:
            short_name = destination.split(" (")[0]
            if short_name.lower() in msg_lower:
                return f"""🌍 **Planning a Trip to {short_name}?**

I'd love to help you put together a full itinerary for {short_name}! To tailor it to you, tell me:
- **How many days** are you planning to stay?
- **What's your budget** (or budget style — backpacker, mid-range, luxury)?
- **What are you most interested in** — culture, food, nature, nightlife, relaxation?
- **When** are you planning to travel?

Once I know these, I can build you a day-by-day schedule, hotel picks, a budget breakdown, safety tips, and hidden gems for {short_name}. ✈️"""

        # Default response — echoes the actual question back so it doesn't feel canned,
        # and asks for the specific details needed to give a real answer.
        trimmed_question = user_message.strip()
        if len(trimmed_question) > 140:
            trimmed_question = trimmed_question[:140].rsplit(" ", 1)[0] + "..."

        return f"""👋 **Hi, I'm Aria!** You asked: _"{trimmed_question}"_

I want to give you a specific answer rather than a generic one — to do that, could you tell me a bit more?
- **Where** is this about (a city, country, or region)? 📍
- **When** are you traveling, and for **how long**? 📅
- **What's your budget**, and what matters most to you (food, culture, relaxation, adventure)? 💵

In the meantime, here's what I can help with once I have those details:

🗺️ Day-by-day itineraries & route planning
💰 Budget breakdowns & money-saving tips
🏨 Hotel & accommodation picks for any budget
✈️ Flight/train/transport guidance
🛡️ Safety, visa, and health advice
🌿 Sustainability scores & eco-friendly options

*What destination should we start with?* 🌍"""

    def _get_error_response(self, error: str) -> str:
        return (
            f"I encountered a temporary issue connecting to the AI service. "
            f"Please try again in a moment. If this persists, the IBM Watsonx.ai "
            f"credentials may need to be verified in your .env file.\n\n"
            f"*Error details: {error[:100]}*"
        )


# Global client instance
_watsonx_client: Optional[WatsonxAIClient] = None


def get_watsonx_client() -> WatsonxAIClient:
    """Get or create the global Watsonx.ai client."""
    global _watsonx_client
    if _watsonx_client is None:
        _watsonx_client = WatsonxAIClient()
    return _watsonx_client
