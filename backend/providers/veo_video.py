import base64, time, requests
from config import KEY, BASE, VIDEO_MODEL
from .base import VideoProvider, ProviderError

class VeoVideo(VideoProvider):
    """Veo 3.1 Fast. Long-running job: start -> poll -> download. Audio is generated natively."""
    H = {"x-goog-api-key": KEY}

    def generate(self, prompt, first_frame=None):
        if not KEY: raise ProviderError("GEMINI_API_KEY is missing in .env")
        inst = {"prompt": prompt}
        if first_frame:  # start from the generated image so the character/scene stay identical
            inst["image"] = {"bytesBase64Encoded": base64.b64encode(first_frame).decode(), "mimeType": "image/png"}
        body = {"instances": [inst], "parameters": {"aspectRatio": "16:9", "resolution": "720p", "durationSeconds": 6}}
        r = requests.post(f"{BASE}/models/{VIDEO_MODEL}:predictLongRunning", json=body, headers=self.H, timeout=60)
        if r.status_code != 200: raise ProviderError(f"Veo error {r.status_code}: {r.text[:300]}")
        op = r.json()["name"]
        for _ in range(60):  # poll up to ~10 minutes
            time.sleep(10)
            s = requests.get(f"{BASE}/{op}", headers=self.H, timeout=60).json()
            if s.get("error"): raise ProviderError(f"Veo failed: {s['error'].get('message')}")
            if s.get("done"):
                try:
                    uri = s["response"]["generateVideoResponse"]["generatedSamples"][0]["video"]["uri"]
                except (KeyError, IndexError):
                    raise ProviderError("Video was blocked by safety filters. Try a softer prompt.")
                v = requests.get(uri, headers=self.H, timeout=120)
                if v.status_code != 200: raise ProviderError("Could not download the video.")
                return v.content
        raise ProviderError("Video generation timed out.")
