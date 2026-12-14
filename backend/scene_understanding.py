"""Step 1: turn a text prompt (or sketch) into structured scene attributes."""
from config import TEXT_MODEL
from providers.gemini_client import ask_json, inline

KEYS = ["characters", "objects", "environment", "actions", "time_of_day", "mood", "style", "weather", "lighting", "colors"]

def analyze(prompt, sketch, style, mood):
    instr = (f"You are a scene analyst. Extract scene attributes as JSON with keys {KEYS}. "
             "characters, objects, actions, colors are arrays of short strings; the rest are short strings. "
             f"Preferred style: {style}. Preferred mood: {mood}. Infer sensible values for anything missing.\n"
             f"User description: {prompt or '(none - describe the attached sketch)'}")
    parts = [{"text": instr}]
    if sketch: parts.insert(0, inline(sketch, "image/png"))
    scene = ask_json(TEXT_MODEL, parts)
    return {k: scene.get(k, [] if k in ("characters", "objects", "actions", "colors") else "unspecified") for k in KEYS}
