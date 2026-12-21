import os
from dotenv import load_dotenv

# Load variables from a local .env file if present
load_dotenv()


class Settings:
    """Framework settings loaded from environment variables."""

    BASE_URL = os.getenv("BASE_URL", "https://restful-booker.herokuapp.com").rstrip("/")
    USERNAME = os.getenv("API_USERNAME", "admin")
    PASSWORD = os.getenv("API_PASSWORD", "password123")
    TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "15"))
