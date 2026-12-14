"""Step 2 (core): one structured creative plan that EVERY modality uses."""
import json
from config import TEXT_MODEL
from providers.gemini_client import ask_json

REQUIRED = ["title", "characters", "environment", "actions", "narrative", "image_prompt",
            "video_prompt", "camera_direction", "visual_style", "mood", "key_attributes"]

def create_plan(scene, style, mood):
    instr = f"""You are a film director. From this scene analysis build ONE creative plan as JSON with exactly these keys:
title (string), characters (array of {{name, description}} with fixed appearance details), environment (string),
actions (array of strings), narrative (2-3 sentence story outline), image_prompt (detailed, self-contained),
video_prompt (same characters/environment/style as image_prompt, but describing motion, ambient sound and sound effects),
camera_direction (string), visual_style (string), mood (string),
key_attributes (array of 6-10 short checkable facts, e.g. 'woman with orange jacket and backpack').
Style: {style}. Mood: {mood}. Keep every character and object description identical across prompts.
Scene analysis: {json.dumps(scene)}"""
    plan = ask_json(TEXT_MODEL, [{"text": instr}])
    missing = [k for k in REQUIRED if k not in plan]
    if missing:  # response validation
        raise ValueError(f"Creative plan is missing fields: {missing}")
    return plan
