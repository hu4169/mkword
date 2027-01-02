"""Compose the 9-stage (00 baseline + 01–08 requested steps) presentation sheet."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random
import math

ROOT = Path(__file__).resolve().parent.parent
STAGES = ROOT / "renders" / "stages"
OUTS = [ROOT / "renders" / "星芽村_八步制作过程.png", ROOT / "renders" / "process_contact_sheet.png"]
PREVIEW = ROOT / "preview"

ITEMS = [
    ("00", "初始白模", "无倒角，只搭体块与比例", "blockout"),
    ("01", "一些倒角，增加受光面", "圆角积木语言，边缘出现细窄高光带", "bevel"),
    ("02", "明确主光，保留暗部", "暖色主光定方向，暗部留给宇宙冷光", "key_light"),
    ("03", "加强接触位置的层次", "环境遮蔽压住墙脚、树根与人物落地", "contact"),
    ("04", "区分一下粗糙度与反射", "草地、雪、岩石、陶瓦、玻璃、金属建立触感差异", "materials"),
    ("05", "为水面添加波纹、反射与边缘过渡", "法线波纹 + 清漆反射 + 深浅水色 + 岸线泡沫", "water"),
    ("06", "统一风格，拉开疏密", "聚簇森林与留白草甸，云朵与村庄小品补足节奏", "style_density"),
    ("07", "统一冷暖与饱和度", "冷暗部、暖高光，色彩收敛成同一个故事", "color_grade"),
    ("08", "开远近补足局部光", "暖窗 / 篝火 / 路灯 + 近景暖补光 + 远景冷轮廓与晶灯", "local_lights"),
]

FONT_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"
FONT_REG = r"C:\Windows\Fonts\msyh.ttc"


def load_font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


def rounded_image(im, radius):
    mask = Image.new("L", im.size, 0)
    d = ImageDraw.Draw(mask)
    d.rounded_rectangle((0, 0, im.size[0] - 1, im.size[1] - 1), radius=radius, fill=255)
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.paste(im, (0, 0), mask)
    return out


def make_background(W, H):
    top = (8, 16, 32)
    bot = (4, 8, 18)
    bg = Image.new("RGB", (W, H), top)
    px = bg.load()
    for y in range(H):
        t = y / max(1, H - 1)
        c = tuple(int(top[i] * (1 - t) + bot[i] * t) for i in range(3))
        for x in range(W):
            px[x, y] = c
    # soft nebula washes
    glow = Image.new("RGB", (W, H), (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((-400, -500, 1500, 900), fill=(9, 36, 46))
    gd.ellipse((1600, -300, 3400, 1100), fill=(18, 20, 48))
    gd.ellipse((400, 2300, 2300, 4200), fill=(16, 15, 38))
    glow = glow.filter(ImageFilter.GaussianBlur(180))
    bg = Image.blend(bg, Image.blend(bg, glow, 0.45), 0.6)
    # sparse stars
    d = ImageDraw.Draw(bg)
    rng = random.Random(2027)
    for _ in range(340):
        x = rng.randrange(W)
        y = rng.randrange(H)
        r = rng.choice([1, 1, 1, 2, 2, 3])
        a = rng.randrange(40, 150)
        col = rng.choice([(180, 210, 255), (255, 230, 200), (255, 255, 255), (160, 220, 230)])
        d.ellipse((x - r, y - r, x + r, y + r), fill=tuple(int(c * a / 255) for c in col))
    return bg


def main():
    W = 3000
    margin_x = 84
    gap_x = 46
    gap_y = 44
    cols = 3
    tile_w = (W - margin_x * 2 - gap_x * (cols - 1)) // cols
    img_h = tile_w
    cap_h = 142
    header_h = 310
    footer_h = 124
    rows = 3
    H = header_h + rows * (img_h + cap_h) + (rows - 1) * gap_y + footer_h
    bg = make_background(W, H)
    draw = ImageDraw.Draw(bg)

    # Header
    f_title = load_font(FONT_BOLD, 108)
    f_sub = load_font(FONT_REG, 44)
    f_small = load_font(FONT_REG, 28)
    f_badge = load_font(FONT_BOLD, 28)
    draw.text((margin_x, 60), "星芽村 · StarSprout", font=f_title, fill=(247, 238, 222))
    draw.text((margin_x + 4, 190), "Roblox 风格微型星球 · 八步制作过程", font=f_sub, fill=(113, 214, 206))
    draw.text((margin_x + 4, 252), "一颗漂浮在星海里的手工感小星球：从白模体块到远近局部光，九张图按顺序展示每一步的增量。", font=f_small, fill=(158, 175, 194))
    # right badge
    badge = "BLENDER 5.3  ·  CYCLES  ·  PROCEDURAL"
    bb = draw.textbbox((0, 0), badge, font=f_badge)
    bw = bb[2] - bb[0] + 44
    draw.rounded_rectangle((W - margin_x - bw, 92, W - margin_x, 148), radius=28, fill=(16, 34, 50), outline=(46, 115, 128), width=2)
    draw.text((W - margin_x - bw + 22, 106), badge, font=f_badge, fill=(150, 227, 220))

    f_code = load_font(FONT_BOLD, 30)
    f_cap = load_font(FONT_BOLD, 35)
    f_note = load_font(FONT_REG, 25)
    for idx, (code, title, note, slug) in enumerate(ITEMS):
        row, col = divmod(idx, cols)
        x = margin_x + col * (tile_w + gap_x)
        y = header_h + row * (img_h + cap_h + gap_y)
        # tile card background
        draw.rounded_rectangle((x - 14, y - 14, x + tile_w + 14, y + img_h + cap_h + 4), radius=30,
                               fill=(10, 18, 32), outline=(29, 46, 66), width=2)
        if idx == 8:
            p = ROOT / "renders" / "final_hero.png"
            if not p.exists():
                p = STAGES / "08_local_lights.png"
        else:
            p = STAGES / f"{code}_{slug}.png"
        if not p.exists():
            p = PREVIEW / f"stage_{int(code)}_test.png"
        im = Image.open(p).convert("RGB").resize((tile_w, img_h), Image.LANCZOS)
        im = rounded_image(im, 22)
        bg.paste(im, (x, y), im)
        # code pill + title
        pill_col = (232, 96, 79) if idx == 8 else ((113, 214, 206) if idx % 2 else (238, 180, 100))
        code_txt = f"{code}"
        cb = draw.textbbox((0, 0), code_txt, font=f_code)
        cw = cb[2] - cb[0] + 28
        draw.rounded_rectangle((x + 4, y + img_h + 18, x + 4 + cw, y + img_h + 62), radius=22, fill=pill_col)
        draw.text((x + 18, y + img_h + 23), code_txt, font=f_code, fill=(10, 18, 28))
        draw.text((x + cw + 18, y + img_h + 16), title, font=f_cap, fill=(246, 238, 224))
        draw.text((x + 6, y + img_h + 76), note, font=f_note, fill=(158, 178, 198))
        # thin ruler marks at top-left inside image
        # (subtle detail)
        draw.rectangle((x + 20, y + 20, x + 64, y + 24), fill=(247, 238, 222))

    # Footer
    fy = H - footer_h + 28
    draw.line((margin_x, fy, W - margin_x, fy), fill=(32, 54, 72), width=2)
    draw.text((margin_x, fy + 22), "每一步都真实叠加在同一个 Blender 场景中；00 为额外提供的白模基准，01–08 对应八步要求。", font=f_small, fill=(150, 168, 188))
    draw.text((W - margin_x - 360, fy + 22), "StarSprout · 星芽村", font=load_font(FONT_BOLD, 28), fill=(113, 214, 206))

    for out in OUTS:
        bg.save(out, optimize=True)
        print("saved", out)


if __name__ == "__main__":
    main()
