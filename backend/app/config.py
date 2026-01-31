"""
Configuration settings for the FootImpact application.
"""
import os
from pathlib import Path

# Base directory of the project
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# Database settings
DATABASE_URL = f"sqlite:///{os.path.join(BASE_DIR, 'data', 'footimpact.db')}"

# API settings
API_PREFIX = "/api"
API_TITLE = "FootImpact API"
API_DESCRIPTION = "API for football match impact analysis"
API_VERSION = "1.0.0"

# Competition rules defaults
DEFAULT_WIN_POINTS = 3
DEFAULT_DRAW_POINTS = 1
DEFAULT_LOSS_POINTS = 0
DEFAULT_YELLOW_CARD_THRESHOLD = 2  # Number of yellow cards before suspension
DEFAULT_RED_CARD_SUSPENSION = 1  # Number of matches suspended for red card