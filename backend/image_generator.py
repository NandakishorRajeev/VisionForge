from providers import image_provider

def generate(plan, sketch=None):
    return image_provider().generate(plan["image_prompt"], sketch)
