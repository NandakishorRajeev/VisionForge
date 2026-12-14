import base64
from config import IMAGE_MODEL
from .base import ImageProvider, ProviderError
from .gemini_client import call, inline

class GeminiImage(ImageProvider):
    """Nano Banana 2 (Gemini 3.1 Flash Image)."""
    def generate(self, prompt, reference=None):
        parts = [{"text": prompt}]
        if reference:  # sketch guides the composition
            parts = [inline(reference, "image/png"), {"text": "Use this sketch as the composition guide. " + prompt}]
        for p in call(IMAGE_MODEL, parts, image_out=True):
            d = p.get("inlineData") or p.get("inline_data")
            if d: return base64.b64decode(d["data"])
        raise ProviderError("The image model returned no image.")
