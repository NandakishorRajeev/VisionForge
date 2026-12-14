"""Step 4: compare story / image / video against the plan. CLIP (optional) + Gemini vision LLM."""
import io, json
from config import TEXT_MODEL
from providers.gemini_client import ask_json, inline

_clip = None

def clip_score(image_bytes, text):
    """CLIP image-text similarity scaled to 0-1. Returns None if CLIP libs are not installed."""
    global _clip
    try:
        from sentence_transformers import SentenceTransformer, util
        from PIL import Image
        _clip = _clip or SentenceTransformer("clip-ViT-B-32")
        s = float(util.cos_sim(_clip.encode(Image.open(io.BytesIO(image_bytes))), _clip.encode(text[:200])))
        return round(max(0.0, min(1.0, (s - 0.15) / 0.2)), 2)
    except Exception:
        return None

def video_frame(video_bytes):
    try:
        import cv2, tempfile
        with tempfile.NamedTemporaryFile(suffix=".mp4") as f:
            f.write(video_bytes); f.flush()
            cap = cv2.VideoCapture(f.name); cap.set(cv2.CAP_PROP_POS_FRAMES, cap.get(cv2.CAP_PROP_FRAME_COUNT) // 2)
            ok, frame = cap.read()
            return cv2.imencode(".png", frame)[1].tobytes() if ok else None
    except Exception:
        return None

def _compare(plan, label, a, b):
    """a, b are Gemini parts (text or media). Returns {score, matched, mismatches}."""
    instr = (f"Compare {label}. Expected scene attributes: {json.dumps(plan['key_attributes'])}. "
             "Check characters, objects, environment, actions, time, mood and style. Reply as JSON: "
             '{"score": number 0-1, "matched": [strings], "mismatches": [{"attribute": str, "expected": str, "found": str}]}')
    r = ask_json(TEXT_MODEL, [{"text": instr}, a, b])
    return {"score": round(float(r.get("score", 0)), 2), "matched": r.get("matched", []), "mismatches": r.get("mismatches", [])}

def validate(plan, story, image, video, threshold):
    pairs, txt = {}, lambda t: {"text": "STORY:\n" + t}
    img = inline(image, "image/png") if image else None
    vid = inline(video, "video/mp4") if video else None
    if story and img:
        pairs["story_image"] = _compare(plan, "the STORY and the IMAGE", txt(story), img)
        pairs["story_image"]["clip"] = clip_score(image, plan["image_prompt"])
    if img and vid:
        pairs["image_video"] = _compare(plan, "the IMAGE and the VIDEO", img, vid)
        frame = video_frame(video)
        pairs["image_video"]["clip"] = clip_score(frame, plan["image_prompt"]) if frame else None
    if story and vid:
        pairs["story_video"] = _compare(plan, "the STORY and the VIDEO", txt(story), vid)
    # blend CLIP into the score where available (30%)
    for p in pairs.values():
        if p.get("clip") is not None: p["score"] = round(0.7 * p["score"] + 0.3 * p["clip"], 2)
    # which modality is the weak one? average the pairs it belongs to
    members = {"story": ["story_image", "story_video"], "image": ["story_image", "image_video"], "video": ["image_video", "story_video"]}
    per = {}
    for m, ks in members.items():
        v = [pairs[k]["score"] for k in ks if k in pairs]
        if v: per[m] = round(sum(v) / len(v), 2)
    overall = round(sum(p["score"] for p in pairs.values()) / len(pairs), 2) if pairs else 0
    return {"pairs": pairs, "modalities": per, "overall": overall, "threshold": threshold,
            "flagged": [m for m, s in per.items() if s < threshold], "passed": overall >= threshold}
