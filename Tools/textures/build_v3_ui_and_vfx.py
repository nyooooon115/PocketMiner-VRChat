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
BG = (8, 14, 20)
PANEL = (13, 25, 36)
PANEL_DARK = (9, 17, 25)
CY = (0, 224, 255)
LINE = (0, 125, 160)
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


def draw_chrome(d: ImageDraw.ImageDraw, active_tab: int, badge_tab: int = 3):
    # Sleek unified frameless top status bar (ZERO inner boxes/outlines around numbers)
    rr(d, [16, 10, W - 16, 102], fill=PANEL, outline=LINE, r=12, width=2)

    # Row 1 labels (open flat dark panel space behind every digit quad)
    txt(d, 32, 34, "POCKET MINER v3.1", 19, CY, anchor="lm")
    d.line([236, 18, 236, 50], fill=DIVIDER, width=2)

    txt(d, 266, 34, "$", 28, GOLD, anchor="rm")
    d.line([414, 18, 414, 50], fill=DIVIDER, width=2)

    txt(d, 498, 34, "/秒", 20, CY, anchor="rm")
    d.line([644, 18, 644, 50], fill=DIVIDER, width=2)

    txt(d, 748, 34, "AREA", 19, (165, 225, 255), anchor="rm")
    d.line([824, 18, 824, 50], fill=DIVIDER, width=2)

    txt(d, 936, 34, "FRIEND x2", 16, GREEN, anchor="mm")
    txt(d, 1068, 34, "TOUCH", 16, CY, anchor="mm")
    txt(d, 1246, 34, "E98対応", 15, GOLD, anchor="rm")

    # Hairline separator
    d.line([28, 56, W - 28, 56], fill=DIVIDER, width=1)

    # Row 2 labels (all frameless)
    txt(d, 144, 78, "シャード ◆", 18, PURPLE, anchor="rm")
    d.line([224, 63, 224, 94], fill=DIVIDER, width=2)

    txt(d, 290, 78, "転生", 18, OR, anchor="rm")
    d.line([370, 63, 370, 94], fill=DIVIDER, width=2)

    txt(d, 456, 78, "超越 ★", 18, GOLD, anchor="rm")
    d.line([536, 63, 536, 94], fill=DIVIDER, width=2)

    txt(d, 602, 78, "契約", 18, GREEN, anchor="rm")
    txt(d, 658, 78, "%", 18, GREEN, anchor="lm")
    d.line([704, 63, 704, 94], fill=DIVIDER, width=2)

    txt(d, 808, 78, "ラッシュ", 18, GOLD, anchor="rm")
    txt(d, 864, 78, "%", 18, GOLD, anchor="lm")
    d.line([910, 63, 910, 94], fill=DIVIDER, width=2)

    txt(d, 932, 78, "電網過負荷・鉱脈イベント稼働中", 16, GRAY_TEXT, anchor="lm")

    # Accent line
    bar(d, 16, 109, W - 32, 7, 0.78, GOLD, bg=(28, 32, 24))

    # Bottom 5-tab bar
    labels = ["採掘", "設備", "研究・超越", "契約・転生", "実績・設定"]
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
        if i == badge_tab and not is_act:
            d.ellipse([rect[2] - 26, rect[1] + 10, rect[2] - 12, rect[1] + 24], fill=(255, 70, 70))


def draw_action_buttons(d: ImageDraw.ImageDraw, specs):
    for i, (title, sub, fill_c, out_c, title_col) in enumerate(specs):
        rect = ACT_RECTS[i]
        rr(d, rect, fill=fill_c, outline=out_c, r=14, width=3)
        cx = (rect[0] + rect[2]) // 2
        txt(d, cx, rect[1] + 38, title, 24, title_col, anchor="mm")
        txt(d, cx, rect[1] + 78, sub, 17, WHITE_TEXT, anchor="mm")


def make_tab0_mine():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    draw_chrome(d, active_tab=0)

    rr(d, [16, 124, 300, 696], fill=PANEL, outline=LINE, r=12)
    txt(d, 34, 144, "採掘・鉱石一覧", 22, CY)
    ores = [
        ("石炭", "Area 1", "coal"),
        ("鉄鉱石", "Area 2 (x3.16)", "iron"),
        ("銅鉱石", "Area 3 (x10)", "copper"),
        ("銀鉱石", "Area 4 (x31)", "silver"),
        ("金鉱石", "Area 5 (x100)", "gold"),
        ("時空結晶", "Area 14 (究極)", "spacetime"),
    ]
    y = 186
    for name, val, key in ores:
        ip = ICONS_DIR / f"ore_{key}.png"
        if ip.is_file():
            ic = Image.open(ip).convert("RGBA").resize((50, 50), Image.Resampling.LANCZOS)
            img.paste(ic, (28, y), ic)
        txt(d, 90, y + 6, name, 20, WHITE_TEXT)
        txt(d, 282, y + 26, val, 16, GOLD, anchor="rm")
        y += 82

    rr(d, [316, 124, 872, 696], fill=PANEL, outline=LINE, r=12)
    txt(d, 340, 144, "ポケット鉱山 v3 — 本格放置モデル", 23, CY)
    rr(d, [340, 190, 848, 336], fill=PANEL_DARK, outline=(0, 100, 130), r=12, width=2)
    txt(d, 594, 226, "$1 → $99 E98 (グーゴル) 1000時間設計", 22, GOLD, anchor="mm")
    txt(d, 594, 266, "電力負荷(停電/過負荷)・60秒ランダム鉱脈イベント搭載", 17, WHITE_TEXT, anchor="mm")
    txt(d, 594, 302, "フレンドが工場にタッチすると 60秒間 収益2倍＋ハート!", 18, GREEN, anchor="mm")

    cards = [
        ("条件付き 納品契約 ＆ ゴールデンラッシュ", "画面上部の 契約/ラッシュ が 99% 到達で発動可能", CY),
        ("全7設備シナジー ＆ 生きた工場演出", "発電機で停電回避し、余裕電力+6で過負荷1.58倍！", OR),
        ("3段階転生: 惑星移転 → ◆シャード → ★次元超越", "転生4回＋高収入で極限★リセット＆無限成長へ", PURPLE),
    ]
    cy = 358
    for t_str, s_str, col in cards:
        rr(d, [340, cy, 848, cy + 96], fill=PANEL_DARK, outline=LINE, r=10, width=2)
        txt(d, 362, cy + 28, t_str, 20, col)
        txt(d, 362, cy + 64, s_str, 17, GRAY_TEXT)
        cy += 110

    draw_action_buttons(d, [
        ("手動採掘・売却", "生産連動加算 + 契約/ラッシュ充填", GREEN_DARK, GREEN, (220, 255, 235)),
        ("次エリアへ進出", "指数コスト解放・鉱石価値 x3.16倍", BLUE_DARK, CY, WHITE_TEXT),
        ("ゴールデンラッシュ", "99%到達で発動・30秒間 収益4倍", GOLD_DARK, GOLD, GOLD),
        ("自慢モード切替", "頭上ホログラム ON / OFF", PURPLE_DARK, PURPLE, (240, 220, 255)),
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
        ("5. 採掘ドローン", "ラッシュ充填加速・3機編隊・電力消費2", "初 $250〜", 0.42, CY),
        ("6. 倉庫サイロ", "納品契約の報酬ボーナス強化・左翼タンク増設", "初 $100〜", 0.50, GOLD),
        ("7. 研究所", "研究ツリー上限解放 (2 + 2xLv, 最大20段)・電力消費2", "初 $630〜", 0.34, PURPLE),
    ]
    y = 184
    for title, desc, cost, frac, col in equips:
        rr(d, [32, y, 854, y + 66], fill=PANEL_DARK, outline=(25, 70, 95), r=10, width=2)
        txt(d, 48, y + 18, title, 20, WHITE_TEXT)
        txt(d, 48, y + 46, desc, 15, GRAY_TEXT)
        bar(d, 560, y + 26, 170, 14, frac, col)
        txt(d, 838, y + 32, cost, 19, GOLD, anchor="rm")
        y += 72

    draw_action_buttons(d, [
        ("採掘機を強化", "主力生産アップ (Lv連動指数価格)", GREEN_DARK, GREEN, (220, 255, 235)),
        ("精錬炉を強化", "精錬ラインアップ (Lv連動指数価格)", GREEN_DARK, GREEN, (220, 255, 235)),
        ("コンベア / 発電", "契約速度 ＆ 停電回避・過負荷強化", BLUE_DARK, CY, WHITE_TEXT),
        ("ドローン・倉庫・研", "ラッシュ加速・報酬・研究上限開放", PURPLE_DARK, PURPLE, (240, 220, 255)),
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
        bar(d, 648, y + 17, 188, 14, frac, col)
        y += 54

    rr(d, [16, 418, 872, 696], fill=PANEL, outline=(160, 110, 40), r=12)
    txt(d, 36, 438, "恒久強化: 銀河シャード ◆ (4種) ＆ スターコア ★ (3種)", 22, GOLD)
    metas = [
        ("◆ シャード恒久4種", "生産(+2)・売却(+1)・共鳴(転生◆増)・効率化(転生維持)", PURPLE),
        ("★ 次元超越 (転生4回＋E18以上)", "全惑星進行を統合リセットし 究極通貨 スターコア ★ 獲得", GOLD),
        ("★ スターコア強化 (全周回で永続)", "無限生産コア・時空加速コア・虚空共鳴コアでE98グーゴルへ", CY),
    ]
    y = 480
    for title, desc, col in metas:
        rr(d, [32, y, 854, y + 60], fill=PANEL_DARK, outline=(95, 70, 35), r=8, width=2)
        txt(d, 48, y + 12, title, 18, col)
        txt(d, 48, y + 38, desc, 16, WHITE_TEXT)
        y += 68

    draw_action_buttons(d, [
        ("採掘/精錬 研究", "研究所Lvに応じた先端研究を実行", BLUE_DARK, CY, WHITE_TEXT),
        ("物流/電力 研究", "物流効率化 ＆ 送電網拡張を実行", BLUE_DARK, CY, WHITE_TEXT),
        ("◆ 銀河シャード強化", "シャード消費 (累積価格 2+3xLv)", PURPLE_DARK, PURPLE, (240, 220, 255)),
        ("★ スターコア強化", "超越コア消費・永続極限倍率強化", GOLD_DARK, GOLD, GOLD),
    ])
    img.save(MAT_DIR / "tablet_tab2_research.png")


def make_tab3_contract():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    draw_chrome(d, active_tab=3, badge_tab=-1)

    rr(d, [16, 124, 872, 412], fill=PANEL, outline=LINE, r=12)
    txt(d, 36, 144, "条件付き納品契約 / フィーバー / ランダム鉱脈イベント", 22, CY)
    rr(d, [34, 184, 852, 256], fill=PANEL_DARK, outline=GREEN, r=10, width=2)
    txt(d, 52, 198, "納品契約 (条件: 上部バー「契約」が 99% 到達で解放)", 19, GREEN)
    txt(d, 52, 228, "報酬: 現在収益の特大ボーナス＋連続4回目ごとに銀河シャード ◆ 獲得！", 16, WHITE_TEXT)

    rr(d, [34, 266, 852, 336], fill=PANEL_DARK, outline=GOLD, r=10, width=2)
    txt(d, 52, 280, "ゴールデンラッシュ (条件: 「ラッシュ」99% 到達で解放)", 19, GOLD)
    txt(d, 52, 310, "発動中は 30秒間 収益4倍＆黄金星演出！手動採掘・ドローン・友人の応援で加速", 16, WHITE_TEXT)

    rr(d, [34, 346, 852, 400], fill=PANEL_DARK, outline=OR, r=10, width=2)
    txt(d, 52, 372, "60秒イベント: 豊鉱脈(x2) / 時空亀裂(x4+充填) / 太陽嵐(過負荷シールド時x2.5！)", 17, OR, anchor="lm")

    rr(d, [16, 424, 872, 696], fill=PANEL, outline=(120, 75, 190), r=12)
    txt(d, 36, 444, "第1階層 惑星移転 ＆ 第3階層 ★次元超越リセット", 22, PURPLE)
    txt(d, 44, 492, "・ 惑星移転 (転生): 初回約 $630K から指数上昇。恒久倍率 x2.51 ＋ 銀河シャード ◆ を獲得。", 17, WHITE_TEXT)
    txt(d, 44, 530, "・ 深層エリア 6〜14: 後方の時空ポータル起動＆右側標本棚に希少鉱石コレクション展示。", 17, WHITE_TEXT)
    txt(d, 44, 568, "・ ★次元超越: 惑星移転 4回以上 ＋ 大規模資金($1 E18〜)達成でスターコア★を獲得！", 17, GOLD)
    txt(d, 44, 606, "・ フレンド協力: 他プレイヤーの工場タッチで 60秒間 収益 2 倍 + ハート応援！", 17, GREEN)
    txt(d, 44, 644, "・ メニュー内の各種メニューから全設備/研究/シャード/スターコアを個別操作可能。", 16, CY)

    draw_action_buttons(d, [
        ("納品契約を完了", "契約99%時のみ解放・資金＆◆", GREEN_DARK, GREEN, (220, 255, 235)),
        ("ゴールデンラッシュ", "ラッシュ99%で発動・30秒 収益4倍", GOLD_DARK, GOLD, GOLD),
        ("惑星移転 (転生)", "指数閾値達成で◆獲得＆次周回へ", (125, 48, 8), OR, (255, 238, 215)),
        ("★ 次元超越を実行", "転生4回以上+目標額で★コア獲得", PURPLE_DARK, PURPLE, (240, 220, 255)),
    ])
    img.save(MAT_DIR / "tablet_tab3_contract.png")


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
        ("自慢モード切替", "生涯実績ホログラム表示切替", PURPLE_DARK, PURPLE, (240, 220, 255)),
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
    make_tab0_mine()
    make_tab1_equip()
    make_tab2_research()
    make_tab3_contract()
    make_tab4_achieve()
    make_pride_banner()
    make_vfx_sprites()
    export_layout_json()
    print("Generated v3.0 transparent digits_strip (4000x64 RGBA), label_e (64x96 RGBA), 5 tabs, frameless Pride banner, and 12-slot layout JSON.")


if __name__ == "__main__":
    main()
