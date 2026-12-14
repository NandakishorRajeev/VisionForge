"""Provider interfaces. To add a new model, subclass these and register it in __init__.py."""
from abc import ABC, abstractmethod

class ProviderError(Exception):
    pass

class ImageProvider(ABC):
    @abstractmethod
    def generate(self, prompt: str, reference: bytes | None = None) -> bytes:
        """Return PNG/JPEG bytes."""

class VideoProvider(ABC):
    @abstractmethod
    def generate(self, prompt: str, first_frame: bytes | None = None) -> bytes:
        """Return MP4 bytes (with audio where the model supports it)."""
