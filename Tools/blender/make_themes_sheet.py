# Rebuild the prestige-theme comparison sheet with all 6 themes.
# Layout matches the old 2x2 sheet: 832x624 panels, 50px black label strip
# under each panel, white bold CJK text, 2 columns; now 3 rows.
from PIL import Image, ImageDraw, ImageFont
import os
BASE = os.path.expanduser("~/workspace/PocketMiner-VRChat/Assets/PocketMiner/Models/PC")
PANELS = [
    ("factory_theme0.png", "転生0：標準"),
    ("factory_theme1.png", "転生1：ラスト惑星"),
    ("factory_theme2.png", "転生2：アイス惑星"),
    ("factory_theme3.png", "転生3：トキシック惑星"),
    ("factory_theme4.png", "転生4：ラヴァ惑星"),
    ("factory_theme5.png", "転生5+：ゴールド"),
]
W, H, STRIP = 832, 624, 50
COLS = 2
ROWS = (len(PANELS) + COLS - 1) // COLS
sheet = Image.new("RGB", (COLS * W, ROWS * (H + STRIP)), (0, 0, 0))
draw = ImageDraw.Draw(sheet)
try:
    font = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 32)
except Exception:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 32)
for i, (fname, label) in enumerate(PANELS):
    im = Image.open(os.path.join(BASE, fname)).convert("RGB")
    x = (i % COLS) * W
    y = (i // COLS) * (H + STRIP)
    sheet.paste(im, (x, y))
    draw.text((x + W // 2, y + H + STRIP // 2), label, font=font,
              fill=(255, 255, 255), anchor="mm")
sheet.save(os.path.join(BASE, "factory_themes_sheet.png"))
print("sheet saved:", sheet.size, "panels:", len(PANELS))
