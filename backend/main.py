"""FastAPI app: API routes + background pipeline. Run: uvicorn main:app --reload"""
import traceback
from fastapi import FastAPI, BackgroundTasks, UploadFile, File, Form, HTTPException
from fastapi.staticfiles import StaticFiles
import db, scene_understanding, creative_planner, story_generator, image_generator, video_generator, consistency_validator
from config import STORAGE, THRESHOLD, ROOT
from providers.base import ProviderError

db.init()
app = FastAPI(title="VisionForge")
STYLES = {"Cinematic", "Photoreal", "Anime", "Watercolor", "Cyberpunk", "Noir"}
MOODS = {"Epic", "Serene", "Mysterious", "Joyful", "Tense", "Melancholic"}

def path(pid, name): d = STORAGE / pid; d.mkdir(exist_ok=True); return d / name
def read(pid, name):
    p = path(pid, name); return p.read_bytes() if p.exists() else None

def run(pid, modality=None):
    """Runs the full pipeline, or only ONE modality (regeneration) using the saved creative plan."""
    try:
        p = db.get(pid); sketch = read(pid, "sketch.png")
        db.update(pid, status="running", error=None)
        if modality is None:
            db.update(pid, stage="scene", progress=5)
            scene = scene_understanding.analyze(p["prompt"], sketch, p["style"], p["mood"])
            db.update(pid, scene=scene, stage="plan", progress=20)
            plan = creative_planner.create_plan(scene, p["style"], p["mood"])
            db.update(pid, plan=plan, progress=30)
        else:
            plan = p["plan"]
        if modality in (None, "story"):
            db.update(pid, stage="story", progress=35)
            db.update(pid, story=story_generator.generate(plan))
        if modality in (None, "image"):
            db.update(pid, stage="image", progress=45)
            path(pid, "image.png").write_bytes(image_generator.generate(plan, sketch))
        if modality in (None, "video"):
            db.update(pid, stage="video", progress=60, video_error=None)
            try:  # a video failure should not lose the story and image
                path(pid, "video.mp4").write_bytes(video_generator.generate(plan, read(pid, "image.png")))
            except ProviderError as e:
                db.update(pid, video_error=str(e))
        db.update(pid, stage="validate", progress=90)
        p = db.get(pid)
        report = consistency_validator.validate(plan, p.get("story"), read(pid, "image.png"), read(pid, "video.mp4"), p["threshold"])
        db.update(pid, report=report, status="done", stage="done", progress=100)
    except Exception as e:
        traceback.print_exc()
        db.update(pid, status="error", error=str(e))

def public(p):
    for name, key in (("image.png", "image_url"), ("video.mp4", "video_url")):
        f = STORAGE / p["id"] / name
        p[key] = f"/media/{p['id']}/{name}?v={int(f.stat().st_mtime)}" if f.exists() else None
    return p

@app.post("/api/projects")
async def create(bg: BackgroundTasks, prompt: str = Form(""), style: str = Form("Cinematic"), mood: str = Form("Epic"),
                 threshold: float = Form(THRESHOLD), sketch: UploadFile = File(None)):
    data = await sketch.read() if sketch else b""
    if not prompt.strip() and not data: raise HTTPException(400, "Write a scene description or upload a sketch.")
    if len(prompt) > 5000: raise HTTPException(400, "Prompt is longer than 5,000 characters.")
    if style not in STYLES or mood not in MOODS: raise HTTPException(400, "Unknown style or mood.")
    if data and (not sketch.content_type.startswith("image/") or len(data) > 8_000_000):
        raise HTTPException(400, "Sketch must be an image under 8 MB.")
    pid = db.create(prompt=prompt.strip(), style=style, mood=mood, threshold=max(0.1, min(threshold, 1.0)))
    if data: path(pid, "sketch.png").write_bytes(data)
    bg.add_task(run, pid)
    return {"id": pid}

@app.get("/api/projects/{pid}")
def get_project(pid: str):
    p = db.get(pid)
    if not p: raise HTTPException(404, "Project not found.")
    return public(p)

@app.get("/api/projects")
def list_projects(): return db.list_all()

@app.post("/api/projects/{pid}/regenerate/{modality}")
def regenerate(pid: str, modality: str, bg: BackgroundTasks):
    p = db.get(pid)
    if not p or "plan" not in p: raise HTTPException(404, "Project has no creative plan yet.")
    if modality not in ("story", "image", "video"): raise HTTPException(400, "Modality must be story, image or video.")
    if p["status"] == "running": raise HTTPException(409, "Project is already running.")
    db.update(pid, status="running", stage=modality, progress=40)
    bg.add_task(run, pid, modality)
    return {"id": pid}

app.mount("/media", StaticFiles(directory=STORAGE), name="media")
app.mount("/", StaticFiles(directory=ROOT / "frontend", html=True), name="frontend")
