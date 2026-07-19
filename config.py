import os
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Database Configuration
DB_URL = os.getenv("DB_URL", f"sqlite:///{os.path.join(BASE_DIR, 'pending_tasks.db')}")

# Gemini Configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Playwright Auth State Paths
LINKEDIN_AUTH_STATE = os.path.join(BASE_DIR, "linkedin_state.json")
TWITTER_AUTH_STATE = os.path.join(BASE_DIR, "twitter_state.json")

MAX_POSTS_PER_SCRAPE = 5
