"""
Monetization blueprint for Stripe integration
"""
from flask import Blueprint

bp = Blueprint('monetization', __name__)

from app.monetization import routes