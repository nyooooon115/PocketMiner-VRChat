"""Generate v3.0 frameless transparent digits, E-label, 5-tab Japanese Tablet UI, Pride banner, and VFX sprites.

Run:
  python -I Tools/textures/build_v3_ui_and_vfx.py
"""
import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
ASSETS_PM = REPO_ROOT / "Assets" / "PocketMiner"
MAT_DIR = ASSETS_PM / "Materials"
FAC_MAT_DIR = MAT_DIR / "factory"
ICONS_DIR = ASSETS_PM / "Icons"
OUT_LAYOUT = Path(__file__).resolve().parent / "tablet_touch_layout.json"

W, H = 1280, 800

# Palette
BG = (12, 22, 27)
PANEL = (25, 40, 44)
PANEL_DARK = (9, 17, 25)
CY = (114, 231, 209)
LINE = (65, 89, 90)
DIVIDER = (18, 66, 88)
GOLD = (255, 205, 65)
OR = (255, 136, 30)
GREEN = (42, 224, 120)
GREEN_DARK = (10, 74, 42)
PURPLE = (186, 110, 255)
PURPLE_DARK = (54, 28, 92)
BLUE_DARK = (10, 56, 84)
GOLD_DARK = (86, 58, 10)
GRAY_TEXT = (155, 175, 190)
WHITE_TEXT = (232, 246, 252)

FONT_CANDIDATES = [
    r"C:\Windows\Fonts\NotoSansJP-Bold.ttf",
    r"C:\Windows\Fonts\NotoSansJP-SemiBold.ttf",
    r"C:\Windows\Fonts\meiryob.ttc",
    r"C:\Windows\Fonts\YuGothB.ttc",
]
MONO_FONT_CANDIDATES = [
    r"C:\Windows\Fonts\consolab.ttf",
    r"C:\Windows\Fonts\segoeuib.ttf",
    r"C:\Windows\Fonts\arialbd.ttf",
]
_FONT_CACHE = {}


def font(sz: int, mono: bool = False) -> ImageFont.FreeTypeFont:
    key = (sz, mono)
    if key not in _FONT_CACHE:
        cands = MONO_FONT_CANDIDATES if mono else FONT_CANDIDATES
        chosen = None
        for fp in cands:
            if Path(fp).is_file():
                chosen = fp
                break
        _FONT_CACHE[key] = ImageFont.truetype(chosen, sz) if chosen else ImageFont.load_default()
    return _FONT_CACHE[key]


# Shared frameless top-bar live slot pixel rectangles & touch regions
TOP_SLOTS = {
    # Row 1: y in [16..52] (height 36 px; exact 1.25:1 -> 45 px, exact 0.75:1 -> 27 px)
    "Tab_MoneyMant": [272, 16, 317, 52],
    "Tab_MoneyE":    [317, 16, 344, 52],
    "Tab_MoneyExp":  [344, 16, 389, 52],
    "Tab_IncMant":   [504, 16, 549, 52],
    "Tab_IncE":      [549, 16, 576, 52],
    "Tab_IncExp":    [576, 16, 621, 52],
    "Tab_AreaNum":   [754, 16, 799, 52],
    # Row 2: y in [61..95] (height 34 px; exact 1.25:1 -> 42.5 -> 42 px)
    "Tab_ShardNum":  [152, 61, 194, 95],
    "Tab_PrestNum":  [298, 61, 340, 95],
    "Tab_AscNum":    [464, 61, 506, 95],
    "Tab_ContNum":   [610, 61, 652, 95],
    "Tab_FeverNum":  [816, 61, 858, 95],
}

TAB_RECTS = [
    [16 + i * 252, 716, 16 + i * 252 + 234, 786]
    for i in range(5)
]

ACT_RECTS = [
    [890, 128 + i * 140, 1244, 128 + i * 140 + 116]
    for i in range(4)
]


def make_transparent_digits_strip() -> None:
    """8000x64 RGBA strip (00..99, 80x64 cell -> W/H=1.250) with transparent cyan chroma background."""
    cw, ch = 80, 64
    w, h = cw * 100, ch
    alpha_mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(alpha_mask)
    f = font(58, mono=True)
    for n in range(100):
        s = f"{n:02d}"
        cx = n * cw + cw * 0.5
        cy = ch * 0.5
        # Verify horizontal bounds stay well inside cell (padding >= 6px per side)
        bb = md.textbbox((cx, cy), s, font=f, anchor="mm")
        assert bb[0] >= n * cw + 6 and bb[2] <= (n + 1) * cw - 6, f"Digit '{s}' too wide: {bb}"
        md.text((cx, cy), s, font=f, fill=255, anchor="mm")

    glow_alpha = alpha_mask.filter(ImageFilter.GaussianBlur(radius=2.2))
    out = Image.new("RGBA", (w, h), (0, 235, 255, 0))
    opx = out.load()
    apx = alpha_mask.load()
    gpx = glow_alpha.load()
    for y in range(h):
        for x in range(w):
            core = apx[x, y]
            glow = gpx[x, y]
            if core == 0 and glow == 0:
                continue
            t = core / 255.0
            a = min(255, int(max(core, glow * 0.72)))
            r = int(0 * (1.0 - t) + 215 * t)
            g = int(235 * (1.0 - t) + 253 * t)
            b = 255
            opx[x, y] = (r, g, b, a)
    out.save(MAT_DIR / "digits_strip.png")


# Modern Japanese short-scale groups. After 無量大数, show the multiplier on a second line.
UNITS = ("", "万", "億", "兆", "京", "垓", "秭", "穣", "溝", "澗", "正", "載",
         "極", "恒河沙", "阿僧祇", "那由他", "不可思議", "無量大数")


def currency_suffix(code):
    if code >= 100:
        return f"{code - 100:02}", ""
    group, remainder = divmod(code, 4)
    if group >= len(UNITS):
        return "0" * remainder + UNITS[group - 17], "×無量大数"
    return "0" * remainder + UNITS[group], ""


def make_currency_strips():
    color = (208, 255, 251, 255)
    leading = Image.new("RGBA", (8000, 64))
    for value in range(100):
        tile = Image.new("RGBA", (80, 64))
        ImageDraw.Draw(tile).text((78, 32), str(value), font=font(49, mono=True),
                                  fill=color, anchor="rm")
        leading.paste(tile, (value * 80, 0))
    leading.save(MAT_DIR / "amount_digits.png")

    # The former middle and right quads together occupy two screen heights in width.
    # Split each finished label at the existing mesh seam to preserve the tablet and factory UVs.
    middle = Image.new("RGBA", (24 * 200, 32))
    right = Image.new("RGBA", (40 * 200, 32))
    for code in range(200):
        upper, lower = currency_suffix(code)
        tile = Image.new("RGBA", (64, 32))
        draw = ImageDraw.Draw(tile)
        for label, y, size in [(upper, 8 if lower else 16, 17 if lower else 24), (lower, 24, 14)]:
            if not label:
                continue
            face = font(size, mono=label.isascii())
            while draw.textlength(label, font=face) > 62:
                size -= 1
                face = font(size, mono=label.isascii())
            draw.text((1, y), label, font=face, fill=color, anchor="lm")
        middle.paste(tile.crop((0, 0, 24, 32)), (code * 24, 0))
        right.paste(tile.crop((24, 0, 64, 32)), (code * 40, 0))
    middle.save(MAT_DIR / "amount_middle.png")
    right.save(MAT_DIR / "amount_right.png")


def make_transparent_label_e() -> None:
    """96x128 RGBA 'E' glyph (W/H=0.750, 2x stroke/cap-height match to 80x64 digits) with transparent cyan background."""
    FAC_MAT_DIR.mkdir(parents=True, exist_ok=True)
    w, h = 96, 128
    alpha_mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(alpha_mask)
    f = font(116, mono=True)
    md.text((w * 0.5, h * 0.5), "E", font=f, fill=255, anchor="mm")
    glow_alpha = alpha_mask.filter(ImageFilter.GaussianBlur(radius=4.4))

    out = Image.new("RGBA", (w, h), (0, 235, 255, 0))
    opx = out.load()
    apx = alpha_mask.load()
    gpx = glow_alpha.load()
    for y in range(h):
        for x in range(w):
            core = apx[x, y]
            glow = gpx[x, y]
            if core == 0 and glow == 0:
                continue
            t = core / 255.0
            a = min(255, int(max(core, glow * 0.72)))
            r = int(0 * (1.0 - t) + 215 * t)
            g = int(235 * (1.0 - t) + 253 * t)
            b = 255
            opx[x, y] = (r, g, b, a)
    out.save(FAC_MAT_DIR / "label_e.png")


def rr(d: ImageDraw.ImageDraw, rect, fill=None, outline=None, r=12, width=3):
    d.rounded_rectangle(rect, radius=r, fill=fill, outline=outline, width=width)


def txt(d: ImageDraw.ImageDraw, x, y, s, sz, col=WHITE_TEXT, anchor="la"):
    d.text((x, y), s, font=font(sz), fill=col, anchor=anchor)


def bar(d: ImageDraw.ImageDraw, x, y, w, h, frac, col, bg=(26, 40, 52)):
    rr(d, [x, y, x + w, y + h], fill=bg, r=max(2, h // 2), width=0)
    fw = int(w * max(0.0, min(1.0, frac)))
    if fw > 4:
        rr(d, [x, y, x + fw, y + h], fill=col, r=max(2, h // 2), width=0)


def draw_chrome(d: ImageDraw.ImageDraw, active_tab: int):
    # Sleek unified frameless top status bar (ZERO inner boxes/outlines around numbers)
    rr(d, [16, 10, W - 16, 102], fill=PANEL, outline=LINE, r=12, width=2)

    # Row 1 labels (open flat dark panel space behind every digit quad)
    txt(d, 32, 34, "POCKET MINER  4.3", 19, CY, anchor="lm")
    d.line([236, 18, 236, 50], fill=DIVIDER, width=2)

    txt(d, 266, 34, "$", 28, GOLD, anchor="rm")
    d.line([414, 18, 414, 50], fill=DIVIDER, width=2)

    txt(d, 498, 34, "/秒", 20, CY, anchor="rm")
    d.line([644, 18, 644, 50], fill=DIVIDER, width=2)

    txt(d, 748, 34, "AREA", 19, (165, 225, 255), anchor="rm")
    d.line([824, 18, 824, 50], fill=DIVIDER, width=2)

    txt(d, 1240, 34, ["採掘", "設備", "研究・超越", "地質調査", "実績・設定", "遠征基地"][active_tab],
        22, WHITE_TEXT, anchor="rm")

    # Hairline separator
    d.line([28, 56, W - 28, 56], fill=DIVIDER, width=1)

    # Row 2 labels (all frameless)
    txt(d, 144, 78, "シャード ◆", 18, PURPLE, anchor="rm")
    d.line([224, 63, 224, 94], fill=DIVIDER, width=2)

    txt(d, 290, 78, "転生", 18, OR, anchor="rm")
    d.line([370, 63, 370, 94], fill=DIVIDER, width=2)

    txt(d, 456, 78, "遠征周回" if active_tab == 5 else "報告済", 18, GOLD, anchor="rm")
    d.line([536, 63, 536, 94], fill=DIVIDER, width=2)

    txt(d, 602, 78, "契約", 18, GREEN, anchor="rm")
    txt(d, 658, 78, "%", 18, GREEN, anchor="lm")
    d.line([704, 63, 704, 94], fill=DIVIDER, width=2)

    txt(d, 808, 78, "試料", 18, GOLD, anchor="rm")
    txt(d, 864, 78, "個", 18, GOLD, anchor="lm")
    d.line([910, 63, 910, 94], fill=DIVIDER, width=2)

    txt(d, 1240, 78, "下のグリップを握って移動", 17, GRAY_TEXT, anchor="rm")

    # Bottom 5-tab bar
    labels = ["採掘", "設備", "研究・超越", "地質調査", "実績・設定"]
    for i, lb in enumerate(labels):
        rect = TAB_RECTS[i]
        is_act = (i == active_tab)
        rr(
            d,
            rect,
            fill=(0, 82, 114) if is_act else PANEL,
            outline=CY if is_act else LINE,
            r=12,
            width=4 if is_act else 2,
        )
        cx = (rect[0] + rect[2]) // 2
        cy = (rect[1] + rect[3]) // 2
        txt(d, cx, cy, lb, 24, CY if is_act else WHITE_TEXT, anchor="mm")
        if is_act:
            d.rounded_rectangle([cx - 24, rect[3] - 10, cx + 24, rect[3] - 6], radius=2, fill=CY)


def draw_action_buttons(d: ImageDraw.ImageDraw, specs):
    for rect, (title, sub, fill_c, out_c, title_col) in zip(ACT_RECTS, specs):
        x, y, right, bottom = rect
        rr(d, rect, fill=fill_c, r=12)
        d.rounded_rectangle([x + 1, y + 18, x + 5, bottom - 18], radius=2, fill=out_c)
        txt(d, x + 22, y + 42, title, 26, title_col, anchor="lm")
        txt(d, x + 22, y + 83, sub, 17, WHITE_TEXT, anchor="lm")


def make_tab0_mine():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    draw_chrome(d, active_tab=0)
    rr(d, [16, 128, 872, 500], fill=(25, 52, 53), r=14)
    # Geological contours around the mineral specimen.
    for ring in range(8):
        pts = []
        for step in range(145):
            angle = step * math.tau / 144
            radius = 50 + ring * 14 + 10 * math.sin(3 * angle) + 6 * math.cos(5 * angle)
            pts.append((650 + radius * 1.25 * math.cos(angle), 306 + radius * math.sin(angle)))
        d.line(pts, fill=(44, 77, 75), width=2)
    txt(d, 48, 164, "鉱石図鑑   /   AREA 14", 22, CY)
    txt(d, 42, 230, "時空結晶", 76, WHITE_TEXT)
    txt(d, 48, 352, "深層エリアの最終標本", 25, WHITE_TEXT)
    txt(d, 48, 421, "採掘で資金を集め、次の鉱区へ。", 20, (176, 205, 198))
    ore = Image.open(ICONS_DIR / "ore_spacetime.png").convert("RGBA")
    img.paste(ore, (522, 176), ore)

    rr(d, [16, 516, 872, 690], fill=PANEL, r=12)
    txt(d, 38, 527, "序盤の鉱石", 21, CY)
    ores = [("coal", "石炭"), ("iron", "鉄鉱石"), ("copper", "銅鉱石"),
            ("silver", "銀鉱石"), ("gold", "金鉱石")]
    for index, (key, name) in enumerate(ores):
        x = 35 + index * 166
        if index:
            d.line([x - 8, 576, x - 8, 666], fill=LINE)
        ore = Image.open(ICONS_DIR / f"ore_{key}.png").convert("RGBA").resize((66, 66), Image.Resampling.LANCZOS)
        img.paste(ore, (x, 586), ore)
        txt(d, x + 68, 588, f"AREA {index + 1}", 16, GRAY_TEXT)
        txt(d, x + 68, 621, name, 22)
    draw_action_buttons(d, [
        ("手動採掘", "売却して資金と進捗を獲得", (25, 93, 77), GREEN, WHITE_TEXT),
        ("次のエリアへ", "資金を使って鉱区を開放", BLUE_DARK, CY, WHITE_TEXT),
        ("地質調査手帳", "次の依頼と報酬を確認", GOLD_DARK, GOLD, GOLD),
        ("遠征基地", "作戦表・調査完了後の遠征", PURPLE_DARK, PURPLE, WHITE_TEXT),
    ])
    img.save(MAT_DIR / "tablet_tab0_mine.png")
    img.save(MAT_DIR / "tablet_ui_main.png")


def make_tab1_equip():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    draw_chrome(d, active_tab=1)

    rr(d, [16, 124, 872, 696], fill=PANEL, outline=LINE, r=12)
    txt(d, 36, 144, "工場設備ライン (全7種 / 各Lv99・指数価格)", 24, CY)

    equips = [
        ("1. 採掘機", "主力生産(+2段階)・電力消費1・外装3段階進化", "初 $10〜", 0.72, OR),
        ("2. 精錬炉", "精錬倍率(+1段階)・電力消費1・補助炉＆煙突進化", "初 $25〜", 0.56, OR),
        ("3. ベルトコンベア", "契約進捗の自動充填を加速 (Lv3/Lv8で2倍・3倍速)", "初 $40〜", 0.64, CY),
        ("4. 発電機", "電力供給 +3/Lv (過負荷+6で収益x1.58 / 不足で停電)", "初 $63〜", 0.80, GREEN),
        ("5. 採掘ドローン", "試料の採集を加速・3機編隊・電力消費2", "初 $250〜", 0.42, CY),
        ("6. 倉庫サイロ", "納品契約の報酬ボーナス強化・左翼タンク増設", "初 $100〜", 0.50, GOLD),
        ("7. 研究所", "研究ツリー上限解放 (2 + 2xLv, 最大20段)・電力消費2", "初 $630〜", 0.34, PURPLE),
    ]
    y = 184
    for title, desc, cost, frac, col in equips:
        rr(d, [32, y, 854, y + 66], fill=PANEL_DARK, outline=(25, 70, 95), r=10, width=2)
        txt(d, 48, y + 18, title, 20, WHITE_TEXT)
        txt(d, 48, y + 46, desc, 15, GRAY_TEXT)

        txt(d, 838, y + 32, cost, 19, GOLD, anchor="rm")
        y += 72

    draw_action_buttons(d, [
        ("採掘機を強化", "主力生産アップ (Lv連動指数価格)", GREEN_DARK, GREEN, (220, 255, 235)),
        ("精錬炉を強化", "精錬ラインアップ (Lv連動指数価格)", GREEN_DARK, GREEN, (220, 255, 235)),
        ("コンベアを強化", "納品契約の進行を加速", BLUE_DARK, CY, WHITE_TEXT),
        ("ドローンを強化", "試料の採集を加速", PURPLE_DARK, PURPLE, (240, 220, 255)),
    ])
    img.save(MAT_DIR / "tablet_tab1_equip.png")


def make_tab2_research():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    draw_chrome(d, active_tab=2)

    rr(d, [16, 124, 872, 404], fill=PANEL, outline=LINE, r=12)
    txt(d, 36, 142, "研究ツリー (4系統 × 最大20段階・研究所Lvで解放)", 22, CY)
    tracks = [
        ("採掘研究ライン", "掘削倍率強化 (+2段階/Lv・指数コスト)", CY, 0.65),
        ("精錬研究ライン", "精錬効率強化 (+2段階/Lv・指数コスト)", OR, 0.45),
        ("物流研究ライン", "供給ライン加速 (+1段階/Lv・契約効率)", GREEN, 0.75),
        ("電力研究ライン", "電網容量 +4/Lv＆過負荷維持補助", GOLD, 0.55),
    ]
    y = 180
    for title, desc, col, frac in tracks:
        rr(d, [32, y, 854, y + 48], fill=PANEL_DARK, outline=(25, 70, 95), r=8, width=2)
        txt(d, 48, y + 14, title, 19, col)
        txt(d, 252, y + 24, desc, 16, GRAY_TEXT, anchor="lm")

        y += 54

    rr(d, [16, 418, 872, 696], fill=PANEL, outline=(160, 110, 40), r=12)
    txt(d, 36, 438, "試料加工   /   調査の報告数でレシピを解放", 22, GOLD)
    metas = [
        ("6件  ｜  選鉱", "試料20個 → 契約進捗＋30%。契約が69%以下で加工。", PURPLE),
        ("18件  ｜  結晶精製", "試料48個 → 銀河シャード1個。恒久強化の材料に。", GOLD),
        ("36件＋次元超越1回  ｜  星核合成", "試料96個 → スターコア1個。各加工はメニューの「研究・試料加工」から。", CY),
    ]
    y = 480
    for title, desc, col in metas:
        rr(d, [32, y, 854, y + 60], fill=PANEL_DARK, outline=(95, 70, 35), r=8, width=2)
        txt(d, 48, y + 12, title, 18, col)
        txt(d, 48, y + 38, desc, 16, WHITE_TEXT)
        y += 68

    draw_action_buttons(d, [
        ("採掘を研究", "採掘倍率を強化", BLUE_DARK, CY, WHITE_TEXT),
        ("物流を研究", "供給ラインを強化", BLUE_DARK, CY, WHITE_TEXT),
        ("生産コアを強化", "シャード消費 (累積価格 2+3xLv)", PURPLE_DARK, PURPLE, (240, 220, 255)),
        ("無限生産コアを強化", "スターコアを使って生産を強化", GOLD_DARK, GOLD, GOLD),
    ])
    img.save(MAT_DIR / "tablet_tab2_research.png")


def make_tab3_contract():
    chapters = json.loads((ASSETS_PM / "Editor/survey_catalog.json").read_text("utf8"))["chapters"]
    equipment = dict(LvA="採掘機", LvB="精錬炉", LvConv="コンベア", LvGen="発電機",
                     LvDrone="ドローン", LvStore="倉庫", LvLab="研究所")
    for index in range(len(chapters) + 1):
        img = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(img)
        draw_chrome(d, active_tab=3)
        rr(d, [16, 128, 872, 694], fill=(225, 221, 197), r=14)
        ink = (32, 52, 48)
        if index < len(chapters):
            chapter = chapters[index]
            txt(d, 46, 148, f"地質調査手帳   /   AREA {index + 1:02d}", 23, ink)
            txt(d, 40, 192, chapter["site"], 62, ink)
            ore = Image.open(ICONS_DIR / ("ore_" + chapter["ore"] + ".png")).convert("RGBA")
            ore.thumbnail((140, 140), Image.Resampling.LANCZOS)
            img.paste(ore, (686, 140), ore)
            txt(d, 46, 287, "現在エリアがこの鉱区以上で報告できます。", 21, ink)
            for offset, job in enumerate(chapter["jobs"]):
                y = 341 + offset * 90
                d.line([46, y, 838, y], fill=(140, 152, 130), width=2)
                txt(d, 49, y + 13, f'{index * 3 + offset + 1:02d}', 31, (65, 102, 83))
                txt(d, 125, y + 7, job["title"], 26, ink)
                gear = "設備不要" if job["level"] == 0 else f'{equipment[job["gear"]]} Lv{job["level"]}以上'
                txt(d, 126, y + 48, f'試料 {job["cost"]}個   /   {gear}', 20, ink)
                txt(d, 825, y + 40, f'◆ +{job["reward"]}', 26, (78, 66, 108), anchor="rm")
            txt(d, 46, 623, "「報告済」の次の番号から順番に提出。", 22, ink)
            txt(d, 46, 658, "報酬の空きが足りないときは、研究画面でシャードを使用。", 17, ink)
        else:
            txt(d, 50, 192, "地質調査手帳   /   全巻収録", 24, ink)
            txt(d, 45, 263, "時空地図、完成。", 63, ink)
            txt(d, 50, 390, "14鉱区・42件の調査をすべて記録しました。", 27, ink)
            txt(d, 50, 486, "鉱石の標本は「実績・設定」で見返せます。", 22, ink)
        draw_action_buttons(d, [
            ("納品契約を完了", "契約99%で資金を獲得", GREEN_DARK, GREEN, WHITE_TEXT),
            ("調査を報告" if index < len(chapters) else "全調査完了",
             "条件を満たした次の1件を提出" if index < len(chapters) else "42件を記録しました", BLUE_DARK, CY, WHITE_TEXT),
            ("惑星移転（転生）", "資金条件達成で次の周回へ", GOLD_DARK, GOLD, GOLD),
            ("次元超越を実行", "転生4回以上＋資金条件", PURPLE_DARK, PURPLE, WHITE_TEXT),
        ])
        name = "tablet_tab3_contract.png" if index == 0 else f"survey_{index:02d}.png"
        img.save(MAT_DIR / name)


def make_expeditions():
    legs = json.loads((ASSETS_PM / "Editor/expeditions.json").read_text("utf8"))["legs"]
    gear = dict(LvA="採掘機", LvB="精錬炉", LvConv="コンベア", LvGen="発電機",
                LvDrone="ドローン", LvStore="倉庫", LvLab="研究所")
    names = ["掘削", "精製", "観測"]
    accents = [OR, GREEN, CY]
    for leg, region in enumerate(legs):
        img = Image.new("RGB", (W,H), BG)
        d = ImageDraw.Draw(img)
        draw_chrome(d, 5)
        rr(d,[16,128,872,690],fill=(21,39,46),r=12)
        txt(d,40,147, f"遠征作戦表   /   航路 {leg+1}・全4区間",22,CY)
        txt(d,37,187,region["site"],54)
        ore = Image.open(ICONS_DIR / ("ore_"+region["ore"]+".png")).convert("RGBA")
        ore.thumbnail((100,100),Image.Resampling.LANCZOS)
        img.paste(ore,(732,145),ore)
        txt(d,42,274,"地質調査42件で出発。下の3件から1件を選んで次の区間へ。",20,WHITE_TEXT)
        actions = []
        for i, job in enumerate(region["jobs"]):
            y=329+i*89
            rr(d,[37,y,850,y+76], fill=PANEL_DARK,r=9)
            txt(d,54,y+13,names[i],22,accents[i])
            txt(d,135,y+7,job["title"],24)
            txt(d,136,y+44,f'試料 {job["cost"]}個  /  {gear[job["gear"]]} Lv{job["level"]}以上',18,GRAY_TEXT)
            txt(d,819,y+37,f'◆ +{1+i}',23,accents[i],anchor="rm")
            actions.append((names[i]+"を実行",job["title"],[GOLD_DARK,GREEN_DARK,BLUE_DARK][i],accents[i],WHITE_TEXT))
        txt(d,42,610,"3周目完了で試料＋10・設備Lv＋2・報酬◆＋1。",18,GRAY_TEXT)
        txt(d,42,643,"12周目完了で試料＋20・設備Lv＋4・報酬◆＋2（基準値比）。",18,GRAY_TEXT)
        actions.append(("手帳に戻る","地質調査と納品契約",PURPLE_DARK,PURPLE,WHITE_TEXT))
        draw_action_buttons(d,actions)
        img.save(MAT_DIR/f"expedition_{leg}.png")


def make_tab4_achieve():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    draw_chrome(d, active_tab=4)

    rr(d, [16, 124, 872, 468], fill=PANEL, outline=LINE, r=12)
    txt(d, 36, 144, "鉱石コレクション標本 (全14種・工場右翼に展示)", 22, CY)
    all_ores = [
        ("coal", "石炭"), ("iron", "鉄"), ("copper", "銅"), ("silver", "銀"),
        ("gold", "金"), ("crystal", "クリスタル"), ("platinum", "プラチナ"), ("mithril", "ミスリル"),
        ("adamant", "アダマン"), ("orihalcum", "オリハルコン"), ("starcore", "星核"),
        ("darkmatter", "ダークマター"), ("antimatter", "反物質"), ("spacetime", "時空結晶"),
    ]
    for idx, (key, label) in enumerate(all_ores):
        col_i = idx % 5
        row_i = idx // 5
        bx = 34 + col_i * 166
        by = 186 + row_i * 90
        rr(d, [bx, by, bx + 154, by + 80], fill=PANEL_DARK, outline=(32, 82, 108), r=8, width=2)
        ip = ICONS_DIR / f"ore_{key}.png"
        if ip.is_file():
            ic = Image.open(ip).convert("RGBA").resize((42, 42), Image.Resampling.LANCZOS)
            img.paste(ic, (bx + 8, by + 19), ic)
        txt(d, bx + 56, by + 22, f"#{idx + 1}", 14, GOLD)
        txt(d, bx + 56, by + 48, label, 13, WHITE_TEXT)

    rr(d, [16, 482, 872, 696], fill=PANEL, outline=GOLD, r=12)
    txt(d, 36, 502, "実績トロフィー (全6種・右翼上段ラックへ自動設置)", 22, GOLD)
    trophies = [
        "1. 初採掘の証", "2. 量産体制のカップ", "3. 自動化オベリスク",
        "4. 初転生の王冠", "5. 深層開拓の星", "6. 時空制覇オーブ",
    ]
    for i, tp in enumerate(trophies):
        col_i = i % 3
        row_i = i // 3
        bx = 34 + col_i * 276
        by = 544 + row_i * 68
        rr(d, [bx, by, bx + 262, by + 54], fill=PANEL_DARK, outline=(120, 92, 30), r=8, width=2)
        txt(d, bx + 131, by + 27, tp, 18, WHITE_TEXT, anchor="mm")

    draw_action_buttons(d, [
        ("地質調査手帳", "調査の条件と報酬を見る", PURPLE_DARK, PURPLE, (240, 220, 255)),
        ("フレンド数値表示", "ショーケース数値の公開切替", BLUE_DARK, CY, WHITE_TEXT),
        ("次テーマへ切替", "11種テーマ外観を切替", GOLD_DARK, GOLD, GOLD),
        ("効果音 ON / OFF", "工場サウンド・効果音切替", GREEN_DARK, GREEN, (220, 255, 235)),
    ])
    img.save(MAT_DIR / "tablet_tab4_achieve.png")


def make_pride_banner():
    """1024x384 RGBA hologram banner with ZERO inner boxes/frames around live digits."""
    w, h = 1024, 384
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    d.rounded_rectangle([8, 8, w - 8, h - 8], radius=28, fill=(10, 18, 28, 226), outline=(255, 198, 60, 255), width=6)
    d.rounded_rectangle([22, 22, w - 22, h - 22], radius=20, fill=None, outline=(0, 225, 255, 175), width=2)

    txt(d, w // 2, 58, "POCKET MINER — 生涯実績ホログラム", 34, GOLD, anchor="mm")
    d.line([48, 92, w - 48, 92], fill=(0, 180, 220, 190), width=3)

    # Clean frameless left & right backing cards (NO inner rounded border boxes around the numbers!)
    d.rounded_rectangle([48, 120, 620, 336], radius=16, fill=(12, 24, 36, 236), outline=(0, 170, 210, 190), width=2)
    txt(d, 334, 152, "生涯累計獲得額", 26, (180, 235, 255), anchor="mm")
    txt(d, 198, 231, "$", 58, GOLD, anchor="rm")

    d.rounded_rectangle([648, 120, 976, 336], radius=16, fill=(12, 24, 36, 236), outline=(155, 105, 230, 190), width=2)
    txt(d, 812, 152, "現在エリア", 26, (225, 195, 255), anchor="mm")
    txt(d, 778, 231, "LV", 36, PURPLE, anchor="rm")

    img.save(MAT_DIR / "pride_banner.png")


def make_vfx_sprites():
    sz = 256
    c = (sz - 1) * 0.5

    smoke = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    px = smoke.load()
    for y in range(sz):
        for x in range(sz):
            dx = (x - c) / (sz * 0.46)
            dy = (y - c) / (sz * 0.46)
            r = math.sqrt(dx * dx + dy * dy)
            a = max(0.0, 1.0 - r * r) ** 2.1
            px[x, y] = (230, 236, 245, int(255 * a))
    smoke.save(MAT_DIR / "vfx_smoke.png")

    spark = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    px = spark.load()
    for y in range(sz):
        for x in range(sz):
            dx = abs(x - c) / (sz * 0.46)
            dy = abs(y - c) / (sz * 0.46)
            core = max(0.0, 1.0 - math.sqrt(dx * dx + dy * dy)) ** 3.0
            cross = max(0.0, 1.0 - dx * 4.5) * max(0.0, 1.0 - dy * 1.1) + max(0.0, 1.0 - dy * 4.5) * max(0.0, 1.0 - dx * 1.1)
            a = min(1.0, core * 1.1 + cross * 0.75)
            px[x, y] = (255, 245, 200, int(255 * a))
    spark.save(MAT_DIR / "vfx_spark.png")

    star = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    px = star.load()
    for y in range(sz):
        for x in range(sz):
            dx = abs(x - c) / (sz * 0.45)
            dy = abs(y - c) / (sz * 0.45)
            r = math.sqrt(dx * dx + dy * dy)
            spike = max(0.0, 1.0 - dx * 5.2) * max(0.0, 1.0 - dy * 1.05) + max(0.0, 1.0 - dy * 5.2) * max(0.0, 1.0 - dx * 1.05)
            core = max(0.0, 1.0 - r * 1.8) ** 2.2
            a = min(1.0, spike * 1.15 + core * 0.95)
            px[x, y] = (255, 240, 150, int(255 * a))
    star.save(MAT_DIR / "vfx_star.png")

    heart = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    px = heart.load()
    for y in range(sz):
        for x in range(sz):
            nx = (x - c) / (sz * 0.36)
            ny = -(y - c * 1.05) / (sz * 0.36)
            ay = ny - 0.55 * math.sqrt(abs(nx) + 1e-6)
            d = math.sqrt(nx * nx + ay * ay) - 0.72
            a = max(0.0, min(1.0, 0.5 - d * 9.0))
            glow = max(0.0, min(1.0, 1.0 - max(0.0, d) * 3.5)) * 0.45
            alpha = min(1.0, max(a, glow))
            px[x, y] = (255, 105, 185, int(255 * alpha))
    heart.save(MAT_DIR / "vfx_heart.png")


def export_layout_json():
    def rect_uv(r):
        cx = 0.5 * (r[0] + r[2]) / W
        cy_top = 0.5 * (r[1] + r[3]) / H
        rw = (r[2] - r[0]) / W
        rh = (r[3] - r[1]) / H
        return {
            "px": r,
            "u_center": round(cx, 5),
            "v_center": round(1.0 - cy_top, 5),
            "u_size": round(rw, 5),
            "v_size": round(rh, 5),
        }

    layout = {
        "image_size": [W, H],
        "top_slots": {k: rect_uv(v) for k, v in TOP_SLOTS.items()},
        "tabs": {f"TouchRef_Tab{i}": rect_uv(r) for i, r in enumerate(TAB_RECTS)},
        "actions": {f"TouchRef_Act{i}": rect_uv(r) for i, r in enumerate(ACT_RECTS)},
    }
    OUT_LAYOUT.write_text(json.dumps(layout, indent=2, ensure_ascii=False), encoding="utf-8")


def main():
    MAT_DIR.mkdir(parents=True, exist_ok=True)
    make_transparent_digits_strip()
    make_transparent_label_e()
    make_currency_strips()
    make_tab0_mine()
    make_tab1_equip()
    make_tab2_research()
    make_tab3_contract()
    make_tab4_achieve()
    make_expeditions()
    make_pride_banner()
    make_vfx_sprites()
    export_layout_json()
    print("Generated v3.0 transparent digits_strip (4000x64 RGBA), label_e (64x96 RGBA), 5 tabs, frameless Pride banner, and 12-slot layout JSON.")


if __name__ == "__main__":
    main()
