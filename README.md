# VisionForge: Intelligent Creative Planning Framework

Pipeline: Text/Sketch -> Scene Understanding -> Creative Planning -> Story/Image/Video -> Consistency Validation

## Run
1. `cd backend && pip install -r requirements.txt`
2. Copy `.env.example` to `.env` (project root) and paste your GEMINI_API_KEY
3. `uvicorn main:app --reload` then open http://127.0.0.1:8000

## Files (for your viva)
- `scene_understanding.py`: extracts characters, objects, environment, actions, time, mood, style
- `creative_planner.py`: builds the ONE JSON plan used by every modality (the core idea)
- `story_generator.py`, `image_generator.py`, `video_generator.py`: each reads only the plan
- `providers/`: swap Gemini/Veo for other models by adding a class + one line in `__init__.py`
- `consistency_validator.py`: Gemini vision comparison (+ optional CLIP) -> Story-Image, Image-Video, Story-Video scores
- `main.py`: API routes, background jobs, progress; `db.py`: SQLite metadata; files go in `storage/`

Optional CLIP: `pip install sentence-transformers pillow opencv-python`
