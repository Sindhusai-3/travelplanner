"""
Weather page, bookings, profile, and additional utility pages.
These are simple template renders delegated from pages_routes.py
"""
from flask import Blueprint, render_template

extra_bp = Blueprint("extra_pages", __name__)

SIMPLE_PAGES = {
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
