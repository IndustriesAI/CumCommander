"""
API blueprint for external integrations
"""
from flask import Blueprint

bp = Blueprint('api', __name__)

from app.api import routes