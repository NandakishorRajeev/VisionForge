# VisionForge

**An Intelligent Creative Planning Framework for AI-Assisted Multimodal Content Generation**

VisionForge turns a text prompt or a hand-drawn sketch into a consistent story, image and video. Instead of sending separate prompts to separate models, it first builds one structured creative plan and feeds that same plan to every generator, so all outputs describe the same scene.

## Pipeline

Text / Sketch → Scene Understanding → Creative Planning → Story / Image / Video → Consistency Validation

- **Scene Understanding:** extracts characters, objects, environment, actions, time, mood and style.
- **Creative Planning:** builds a single JSON plan used by every modality. This is the core idea of the project.
- **Generation:** the story, image and video generators each read only the plan.
- **Consistency Validation:** scores Story-Image, Image-Video and Story-Video agreement using Gemini vision, with optional CLIP.

## Tech Stack

- **Backend:** Python, FastAPI
- **Frontend:** HTML, CSS, JavaScript
- **Database:** SQLite (metadata)
- **Storage:** Local file system
- **AI models:** Gemini (image), Veo (video)

## Getting Started

**Prerequisites:** Python 3.10+ and a Gemini API key.

```bash
git clone https://github.com/NandakishorRajeev/VisionForge.git
cd VisionForge/backend
pip install -r requirements.txt
```

Copy `.env.example` to `.env` in the project root and add your key:

```
GEMINI_API_KEY=your_key_here
```

Start the server:

```bash
uvicorn main:app --reload
```

Open http://127.0.0.1:8000 in your browser.

**Optional CLIP scoring:**

```bash
pip install sentence-transformers pillow opencv-python
```

## Project Structure

| File | Purpose |
|---|---|
| `main.py` | API routes, background jobs, progress tracking |
| `db.py` | SQLite metadata |
| `scene_understanding.py` | Scene extraction from text or sketch |
| `creative_planner.py` | Builds the shared JSON plan |
| `story_generator.py` | Story generation |
| `image_generator.py` | Image generation |
| `video_generator.py` | Video generation |
| `consistency_validator.py` | Cross-modal consistency scoring |
| `providers/` | AI provider classes (Gemini, Veo) |
| `storage/` | Generated files |

## Adding a New AI Provider

1. Add a provider class in `providers/`.
2. Register it with one line in `providers/__init__.py`.

The generators need no changes.

## Author

**Nandakishor Rajeev**
[LinkedIn](https://www.linkedin.com/in/nandakishorrajeev) | [GitHub](https://github.com/NandakishorRajeev)
