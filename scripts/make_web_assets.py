"""Build optimised web images for the StarSprout website from the final renders."""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "assets" / "web"
WEB.mkdir(parents=True, exist_ok=True)
R = ROOT / "renders"


def save_web(img, name, size, quality=86, alpha=False):
    img = img.copy()
    img.thumbnail((size, size), Image.LANCZOS)
    if alpha:
        if img.mode != "RGBA":
            img = img.convert("RGBA")
        img.save(WEB / (name + ".webp"), quality=quality, method=6, alpha_quality=95)
        img.save(WEB / (name + ".png"), optimize=True)
    else:
        img = img.convert("RGB")
        img.save(WEB / (name + ".webp"), quality=quality, method=6)
    print(name, img.size, (WEB / (name + ".webp")).stat().st_size // 1024, "KB")


# 1. main planet cutout (transparent, tightly cropped)
cut = Image.open(WEB / "planet_cutout.png").convert("RGBA")
bbox = cut.getchannel("A").getbbox()
m = 36
box = (max(0, bbox[0] - m), max(0, bbox[1] - m), min(cut.width, bbox[2] + m), min(cut.height, bbox[3] + m))
cut = cut.crop(box)
save_web(cut, "planet", 1700, quality=92, alpha=True)

# 2. full planet with starfield + close-up photographs
save_web(Image.open(R / "final_hero.png").convert("RGB"), "hero_full", 1600, quality=88)
save_web(Image.open(R / "closeup_village.png").convert("RGB"), "closeup_village", 1600, quality=86)
save_web(Image.open(R / "closeup_lake.png").convert("RGB"), "closeup_lake", 1600, quality=86)

# 3. resident portraits, cropped from the village close-up
village = Image.open(R / "closeup_village.png").convert("RGB")
for name, box in {
    "luma": (695, 690, 1025, 1102),
    "pip": (935, 795, 1265, 1207),
    "milo": (1270, 670, 1600, 1082),
}.items():
    crop = village.crop(box)
    crop = crop.resize((crop.width * 2, crop.height * 2), Image.LANCZOS)
    crop.save(WEB / f"avatar_{name}.webp", quality=90, method=6)
    print("avatar", name, crop.size, (WEB / f"avatar_{name}.webp").stat().st_size // 1024, "KB")

# 4. nine process frames
slugs = ["blockout", "bevel", "key_light", "contact", "materials", "water", "style_density", "color_grade", "local_lights"]
for i, slug in enumerate(slugs):
    src = R / "stages" / f"{i:02d}_{slug}.png"
    save_web(Image.open(src).convert("RGB"), f"stage_{i:02d}", 1100, quality=84)

# 5. process overview (for the download / bonus card)
save_web(Image.open(R / "星芽村_八步制作过程.png").convert("RGB"), "contact_sheet", 1600, quality=84)

print("web assets written to", WEB)
