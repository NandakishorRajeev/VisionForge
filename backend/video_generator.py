from providers import video_provider

def generate(plan, image_bytes=None):
    prompt = f"{plan['video_prompt']} Camera: {plan['camera_direction']}. Style: {plan['visual_style']}. Mood: {plan['mood']}."
    return video_provider().generate(prompt, image_bytes)
