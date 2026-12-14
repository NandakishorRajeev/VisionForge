"""Registry: change IMAGE_PROVIDER / VIDEO_PROVIDER in .env to swap models. Nothing else changes."""
from config import IMAGE_PROVIDER, VIDEO_PROVIDER
from .gemini_image import GeminiImage
from .veo_video import VeoVideo

IMAGE_PROVIDERS = {"gemini": GeminiImage}
VIDEO_PROVIDERS = {"veo": VeoVideo}

def image_provider(): return IMAGE_PROVIDERS[IMAGE_PROVIDER]()
def video_provider(): return VIDEO_PROVIDERS[VIDEO_PROVIDER]()
