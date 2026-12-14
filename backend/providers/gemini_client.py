"""Tiny helper around the Gemini REST API (plain `requests`, easy to read)."""
import base64, json, requests
from config import KEY, BASE
from .base import ProviderError

def inline(data: bytes, mime: str):
    return {"inline_data": {"mime_type": mime, "data": base64.b64encode(data).decode()}}

def call(model, parts, json_mode=False, image_out=False):
    if not KEY:
        raise ProviderError("GEMINI_API_KEY is missing. Add it to the .env file and restart the server.")
    cfg = {}
    if json_mode: cfg["responseMimeType"] = "application/json"
    if image_out: cfg["responseModalities"] = ["TEXT", "IMAGE"]
    body = {"contents": [{"parts": parts}]}
    if cfg: body["generationConfig"] = cfg
    try:
        r = requests.post(f"{BASE}/models/{model}:generateContent", json=body,
                          headers={"x-goog-api-key": KEY}, timeout=180)
    except requests.RequestException as e:
        raise ProviderError(f"Network error: {e}")
    if r.status_code != 200:
        raise ProviderError(f"Gemini API error {r.status_code}: {r.text[:300]}")
    try:
        return r.json()["candidates"][0]["content"]["parts"]
    except (KeyError, IndexError):
        raise ProviderError("Gemini returned an empty or blocked response. Try rewording the prompt.")

def ask_text(model, parts):
    return "".join(p.get("text", "") for p in call(model, parts)).strip()

def ask_json(model, parts):
    txt = "".join(p.get("text", "") for p in call(model, parts, json_mode=True))
    try:
        return json.loads(txt.strip().removeprefix("```json").removesuffix("```"))
    except json.JSONDecodeError:
        raise ProviderError("The model did not return valid JSON.")
