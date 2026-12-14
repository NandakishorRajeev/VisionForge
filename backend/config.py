"""All settings come from the .env file. Keys never reach the frontend."""
import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")
KEY = os.getenv("GEMINI_API_KEY", "")
TEXT_MODEL = os.getenv("TEXT_MODEL", "gemini-2.5-flash")
IMAGE_MODEL = os.getenv("IMAGE_MODEL", "gemini-3.1-flash-image-preview")
VIDEO_MODEL = os.getenv("VIDEO_MODEL", "veo-3.1-fast-generate-preview")
IMAGE_PROVIDER = os.getenv("IMAGE_PROVIDER", "gemini")
VIDEO_PROVIDER = os.getenv("VIDEO_PROVIDER", "veo")
THRESHOLD = float(os.getenv("CONSISTENCY_THRESHOLD", "0.7"))
BASE = "https://generativelanguage.googleapis.com/v1beta"
STORAGE = ROOT / "storage"
DB_PATH = STORAGE / "visionforge.db"
STORAGE.mkdir(exist_ok=True)
