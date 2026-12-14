from config import TEXT_MODEL
from providers.gemini_client import ask_text
import json

def generate(plan):
    return ask_text(TEXT_MODEL, [{"text": "Write a vivid ~180 word story (3 short paragraphs) that follows this creative plan exactly. "
        "Keep the same characters, environment, actions and mood. Plan:\n" + json.dumps(plan)}])
