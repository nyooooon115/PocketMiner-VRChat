"""Generate v2.0 5-tab Japanese Tablet UI textures, Pride Hologram banner, and VFX sprites.

Run with:
  python -I Tools/textures/build_v2_ui_and_vfx.py
"""
import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
ASSETS_PM = REPO_ROOT / "Assets" / "PocketMiner"
MAT_DIR = ASSETS_PM / "Materials"
ICONS_DIR = ASSETS_PM / "Icons"
OUT_LAYOUT = Path(__file__).resolve().parent / "tablet_touch_layout.json"

W, H = 1280, 800

# Colors
BG = (8, 14, 20)
PANEL = (14, 28, 40)
PANEL_DARK = (9, 17, 25)
SLOT_DARK = (5, 11, 16)
CY = (0, 224, 255)
LINE = (0, 125, 160)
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
_FONT_CACHE = {}


def font(sz: int) -> ImageFont.FreeTypeFont:
    if sz not in _FONT_CACHE:
        chosen = None
        for fp in FONT_CANDIDATES:
            if Path(fp).is_file():
                chosen = fp
                break
        _FONT_CACHE[sz] = ImageFont.truetype(chosen, sz) if chosen else ImageFont.load_default()
    return _FONT_CACHE[sz]


# Shared geometry layout (pixel rectangles) for 3D quads and VRCContactReceiver alignment
TOP_SLOTS = {
    "Tab_MoneyMant": [368, 22, 436, 66],
    "Tab_MoneyE": [440, 24, 464, 64],
    "Tab_MoneyExp": [468, 22, 536, 66],
    "Tab_AreaNum": [776, 22, 844, 66],
    "Tab_ShardNum": [988, 22, 1056, 66],
}

TAB_RECTS = [
    [16 + i * 252, 716, 16 + i * 252 + 234, 786]
    for i in range(5)
]

ACT_RECTS = [
    [890, 124 + i * 136, 1244, 124 + i * 136 + 114]
    for i in range(4)
]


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
    # Top status bar
    rr(d, [16, 14, W - 16, 80], fill=PANEL, outline=LINE, r=12, width=3)
    txt(d, 34, 46, "POCKET MINER v2", 26, CY, anchor="lm")

    # Dark recessed slots where live 3D quads overlay exact synced digits
    txt(d, 352, 46, "$", 34, GOLD, anchor="rm")
    rr(d, [360, 18, 544, 70], fill=SLOT_DARK, outline=(85, 70, 25), r=8, width=2)

    txt(d, 766, 46, "AREA", 24, (165, 225, 255), anchor="rm")
    rr(d, [770, 18, 850, 70], fill=SLOT_DARK, outline=LINE, r=8, width=2)

    txt(d, 978, 46, "シャード ◆", 22, PURPLE, anchor="rm")
    rr(d, [982, 18, 1062, 70], fill=SLOT_DARK, outline=(120, 75, 190), r=8, width=2)

    txt(d, 1078, 46, "FRIEND", 17, GREEN, anchor="lm")
    txt(d, 1250, 46, "TOUCH", 17, CY, anchor="rm")

    # Sub-bar
    bar(d, 16, 90, W - 32, 8, 0.72, GOLD, bg=(34, 34, 24))

    # Bottom 5-tab bar
    labels = ["採掘", "設備", "研究", "契約", "実績"]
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
        txt(d, cx, cy, lb, 27, CY if is_act else WHITE_TEXT, anchor="mm")
        if i == badge_tab and not is_act:
            d.ellipse([rect[2] - 28, rect[1] + 10, rect[2] - 12, rect[1] + 26], fill=(255, 70, 70))


def draw_action_buttons(d: ImageDraw.ImageDraw, specs):
    """Draw 4 right-side touch action buttons matching ACT_RECTS."""
    for i, (title, sub, fill_c, out_c, title_col) in enumerate(specs):
        rect = ACT_RECTS[i]
        rr(d, rect, fill=fill_c, outline=out_c, r=14, width=3)
        cx = (rect[0] + rect[2]) // 2
        txt(d, cx, rect[1] + 38, title, 25, title_col, anchor="mm")
        txt(d, cx, rect[1] + 78, sub, 18, WHITE_TEXT, anchor="mm")


def make_tab0_mine():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    draw_chrome(d, active_tab=0)

    # Left: Active ore tier showcase
    rr(d, [16, 114, 300, 692], fill=PANEL, outline=LINE, r=12)
    txt(d, 34, 134, "採掘・鉱石一覧", 23, CY)
    ores = [
        ("石炭", "$2", "coal"),
        ("鉄鉱石", "$6", "iron"),
        ("銅鉱石", "$14", "copper"),
        ("銀鉱石", "$30", "silver"),
        ("金鉱石", "$75", "gold"),
        ("クリスタル", "$200", "crystal"),
    ]
    y = 178
    for name, val, key in ores:
        ip = ICONS_DIR / f"ore_{key}.png"
        if ip.is_file():
            ic = Image.open(ip).convert("RGBA").resize((52, 52), Image.Resampling.LANCZOS)
            img.paste(ic, (30, y), ic)
        txt(d, 94, y + 6, name, 22, WHITE_TEXT)
        txt(d, 282, y + 26, val, 21, GOLD, anchor="rm")
        y += 82

    # Center: Core factory telemetry & manual mine guide
    rr(d, [316, 114, 872, 692], fill=PANEL, outline=LINE, r=12)
    txt(d, 340, 134, "ポケット鉱山 コントロール", 24, CY)
    rr(d, [340, 184, 848, 340], fill=PANEL_DARK, outline=(0, 100, 130), r=12, width=2)
    txt(d, 594, 226, "右ボタン または 指タッチで操作", 24, GOLD, anchor="mm")
    txt(d, 594, 268, "手動採掘 / エリア解放 / フィーバー発動に対応", 18, GRAY_TEXT, anchor="mm")
    txt(d, 594, 304, "フレンドが工場に触れると 30秒 収益2倍！", 19, GREEN, anchor="mm")

    # Feature highlights cards
    cards = [
        ("全14種の鉱石＆深層ポータル", "Area 1〜14 まで採掘価値が段階アップ", CY),
        ("生きたミニチュア工場", "ドリル回転・コンベア・3機ドローンが稼働", OR),
        ("自慢ホログラム＆トロフィー", "実績と生涯獲得を空中にホロ表示", PURPLE),
    ]
    cy = 368
    for t_str, s_str, col in cards:
        rr(d, [340, cy, 848, cy + 92], fill=PANEL_DARK, outline=LINE, r=10, width=2)
        txt(d, 362, cy + 28, t_str, 22, col)
        txt(d, 362, cy + 62, s_str, 18, GRAY_TEXT)
        cy += 106

    draw_action_buttons(d, [
        ("手動採掘・売却", "即時 +$15 & フィーバー加算", GREEN_DARK, GREEN, (220, 255, 235)),
        ("次エリアへ進出", "鉱石ランクUP・標本展示追加", BLUE_DARK, CY, WHITE_TEXT),
        ("ゴールデンラッシュ", "15秒間 収益3倍＆黄金発光", GOLD_DARK, GOLD, GOLD),
        ("自慢モード切替", "頭上ホログラム ON / OFF", PURPLE_DARK, PURPLE, (240, 220, 255)),
    ])
    img.save(MAT_DIR / "tablet_tab0_mine.png")
    img.save(MAT_DIR / "tablet_ui_main.png")


def make_tab1_equip():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    draw_chrome(d, active_tab=1)

    rr(d, [16, 114, 872, 692], fill=PANEL, outline=LINE, r=12)
    txt(d, 36, 134, "工場設備ライン (全7種)", 25, CY)

    equips = [
        ("1. 採掘機", "基本生産・3段階外装進化 + ドリル高速化", "$50〜", 0.72, OR),
        ("2. 精錬炉", "精錬スピード加算・側面補助炉 & 煙突進化", "$100〜", 0.56, OR),
        ("3. ベルトコンベア", "自動売却率アップ・カバー/選別ゲート開放", "$120〜", 0.64, CY),
        ("4. 発電機", "電力供給拡大・ブラウンアウト (停電) 回避", "$150〜", 0.80, GREEN),
        ("5. 採掘ドローン", "編隊増機 (最大3機巡回) & 採掘大幅ブースト", "$400〜", 0.42, CY),
        ("6. 倉庫サイロ", "左翼タンク棟増設・鉱石備蓄効率アップ", "$200〜", 0.50, GOLD),
        ("7. 研究所", "後方レーダー棟開放・研究＆シャード補正", "$600〜", 0.34, PURPLE),
    ]
    y = 176
    for title, desc, cost, frac, col in equips:
        rr(d, [32, y, 854, y + 66], fill=PANEL_DARK, outline=(25, 70, 95), r=10, width=2)
        txt(d, 48, y + 18, title, 21, WHITE_TEXT)
        txt(d, 48, y + 46, desc, 16, GRAY_TEXT)
        bar(d, 560, y + 26, 180, 14, frac, col)
        txt(d, 836, y + 32, cost, 20, GOLD, anchor="rm")
        y += 72

    draw_action_buttons(d, [
        ("採掘機を強化", "採掘力アップ ($50)", GREEN_DARK, GREEN, (220, 255, 235)),
        ("精錬炉を強化", "精錬力アップ ($100)", GREEN_DARK, GREEN, (220, 255, 235)),
        ("コンベア / 発電", "物流・電力を交互強化", BLUE_DARK, CY, WHITE_TEXT),
        ("ドローン・倉庫・研", "新設モジュール増設・強化", PURPLE_DARK, PURPLE, (240, 220, 255)),
    ])
    img.save(MAT_DIR / "tablet_tab1_equip.png")


def make_tab2_research():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    draw_chrome(d, active_tab=2)

    rr(d, [16, 114, 872, 412], fill=PANEL, outline=LINE, r=12)
    txt(d, 36, 134, "研究ツリー (4系統 × 最大5段階)", 24, CY)
    tracks = [
        ("採掘研究ライン", "掘削効率 +15% / 段階 (最大 +75%)", CY, 0.6),
        ("精錬研究ライン", "精錬変換＆インゴット売値アップ", OR, 0.4),
        ("物流研究ライン", "コンベア速度＆倉庫容量拡大", GREEN, 0.8),
        ("電力研究ライン", "発電出力強化＆オーバーヒート抑制", GOLD, 0.5),
    ]
    y = 174
    for title, desc, col, frac in tracks:
        rr(d, [32, y, 854, y + 52], fill=PANEL_DARK, outline=(25, 70, 95), r=8, width=2)
        txt(d, 48, y + 14, title, 20, col)
        txt(d, 260, y + 26, desc, 16, GRAY_TEXT, anchor="lm")
        bar(d, 640, y + 19, 195, 14, frac, col)
        y += 58

    rr(d, [16, 428, 872, 692], fill=PANEL, outline=(120, 75, 190), r=12)
    txt(d, 36, 448, "銀河シャード 恒久強化 (転生後も維持)", 24, PURPLE)
    shards = [
        ("◆ 生産ブースト", "全自動採掘の産出倍率を恒久強化 (+25% / Lv)"),
        ("◆ 売却ブースト", "売却・納品報酬の単価を恒久強化 (+25% / Lv)"),
        ("◆ シャード共鳴", "転生時および契約達成時のシャード獲得数増加"),
    ]
    y = 492
    for title, desc in shards:
        rr(d, [32, y, 854, y + 56], fill=PANEL_DARK, outline=(95, 55, 150), r=8, width=2)
        txt(d, 48, y + 18, title, 21, PURPLE)
        txt(d, 290, y + 28, desc, 17, WHITE_TEXT, anchor="lm")
        y += 64

    draw_action_buttons(d, [
        ("採掘/精錬 研究", "研究ポイント＆資金で強化", BLUE_DARK, CY, WHITE_TEXT),
        ("物流/電力 研究", "インフラ効率を一括強化", BLUE_DARK, CY, WHITE_TEXT),
        ("◆ 生産・売却強化", "銀河シャード消費・恒久強化", PURPLE_DARK, PURPLE, (240, 220, 255)),
        ("◆ シャード共鳴UP", "転生報酬シャード増量", GOLD_DARK, GOLD, GOLD),
    ])
    img.save(MAT_DIR / "tablet_tab2_research.png")


def make_tab3_contract():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    draw_chrome(d, active_tab=3, badge_tab=-1)

    rr(d, [16, 114, 872, 396], fill=PANEL, outline=LINE, r=12)
    txt(d, 36, 134, "納品契約ミッション & フィーバー", 24, CY)
    rr(d, [34, 180, 852, 278], fill=PANEL_DARK, outline=OR, r=10, width=2)
    txt(d, 52, 206, "現在の納品契約: エリア鉱石 連続納品ミッション", 22, GOLD)
    txt(d, 52, 244, "完了報酬: 特大ボーナス資金 + 連続達成ごとに銀河シャード ◆", 18, WHITE_TEXT)

    rr(d, [34, 294, 852, 380], fill=PANEL_DARK, outline=GOLD, r=10, width=2)
    txt(d, 52, 318, "ゴールデンラッシュ (15秒フィーバー)", 22, GOLD)
    txt(d, 52, 354, "発動中は全生産 x3 倍・工場全体が黄金発光＆スター粒子演出！", 17, GRAY_TEXT)

    rr(d, [16, 412, 872, 692], fill=PANEL, outline=(120, 75, 190), r=12)
    txt(d, 36, 434, "惑星移転 (転生) ＆ フレンド協力ブースト", 24, PURPLE)
    txt(d, 44, 484, "・ 惑星移転 ($1,000〜): 設備・資金をリセットし 銀河シャード ◆ と ランク段階 を獲得！", 18, WHITE_TEXT)
    txt(d, 44, 522, "・ 深層エリア 6〜14 では後方 時空ポータル と 鉱石標本棚 が段階的に起動します。", 18, WHITE_TEXT)
    txt(d, 44, 566, "・ フレンド協力: 他プレイヤーが工場に触れると 30秒間 収益 2 倍 + ハート応援演出！", 19, GREEN)
    txt(d, 44, 610, "・ 11種の工場テーマ: 標準・5惑星・未来 + サイバー・深海・スチーム・宇宙ドック。", 18, CY)

    draw_action_buttons(d, [
        ("納品契約を完了", "資金大量＆シャード進捗獲得", GREEN_DARK, GREEN, (220, 255, 235)),
        ("ゴールデンラッシュ", "15秒 収益3倍フィーバー発動", GOLD_DARK, GOLD, GOLD),
        ("惑星移転 (転生)", "恒久シャード獲得・次周回へ", (125, 48, 8), OR, (255, 238, 215)),
        ("次テーマへ切替", "11種類の外観テーマを巡回", BLUE_DARK, CY, WHITE_TEXT),
    ])
    img.save(MAT_DIR / "tablet_tab3_contract.png")


def make_tab4_achieve():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    draw_chrome(d, active_tab=4)

    # Left-center: All 14 ore specimen grid
    rr(d, [16, 114, 872, 466], fill=PANEL, outline=LINE, r=12)
    txt(d, 36, 134, "鉱石コレクション標本 (全14種・工場右翼に展示)", 23, CY)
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
        by = 178 + row_i * 92
        rr(d, [bx, by, bx + 154, by + 82], fill=PANEL_DARK, outline=(32, 82, 108), r=8, width=2)
        ip = ICONS_DIR / f"ore_{key}.png"
        if ip.is_file():
            ic = Image.open(ip).convert("RGBA").resize((42, 42), Image.Resampling.LANCZOS)
            img.paste(ic, (bx + 8, by + 20), ic)
        txt(d, bx + 56, by + 24, f"#{idx + 1}", 14, GOLD)
        txt(d, bx + 56, by + 50, label, 13, WHITE_TEXT)

    # Bottom: 6 Trophies
    rr(d, [16, 480, 872, 692], fill=PANEL, outline=GOLD, r=12)
    txt(d, 36, 500, "実績トロフィー (全6種・右翼上段ラックへ自動設置)", 22, GOLD)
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
    w, h = 1024, 384
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Sleek translucent cyber-gold holographic card
    d.rounded_rectangle([8, 8, w - 8, h - 8], radius=28, fill=(10, 18, 28, 226), outline=(255, 198, 60, 255), width=6)
    d.rounded_rectangle([22, 22, w - 22, h - 22], radius=20, fill=None, outline=(0, 225, 255, 180), width=2)

    txt(d, w // 2, 58, "POCKET MINER — 生涯実績ホログラム", 34, GOLD, anchor="mm")
    d.line([48, 92, w - 48, 92], fill=(0, 180, 220, 200), width=3)

    # Left panel: Lifetime earnings slot (exact window aligned for V2_Pride_LifeMant/E/Exp)
    d.rounded_rectangle([48, 120, 620, 332], radius=16, fill=(16, 30, 44, 240), outline=CY, width=3)
    txt(d, 334, 152, "生涯累計獲得額", 26, (180, 235, 255), anchor="mm")
    d.rounded_rectangle([72, 184, 596, 296], radius=12, fill=(5, 10, 16, 255), outline=GOLD, width=2)
    txt(d, 96, 240, "$", 48, GOLD, anchor="lm")

    # Right panel: Area progress slot (exact window aligned for V2_Pride_AreaNum)
    d.rounded_rectangle([648, 120, 976, 332], radius=16, fill=(16, 30, 44, 240), outline=PURPLE, width=3)
    txt(d, 812, 152, "現在エリア", 26, (225, 195, 255), anchor="mm")
    d.rounded_rectangle([684, 184, 940, 296], radius=12, fill=(5, 10, 16, 255), outline=PURPLE, width=2)
    txt(d, 706, 240, "LV", 30, PURPLE, anchor="lm")

    img.save(MAT_DIR / "pride_banner.png")


def make_vfx_sprites():
    sz = 256
    c = (sz - 1) * 0.5

    # 1. Soft smoke puff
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

    # 2. Bright spark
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

    # 3. 4-point glowing star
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

    # 4. Crisp glowing heart (analytic two-circle + chevron silhouette)
    heart = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    px = heart.load()
    for y in range(sz):
        for x in range(sz):
            nx = (x - c) / (sz * 0.36)
            ny = -(y - c * 1.05) / (sz * 0.36)
            # Standard parametric/implicit crisp heart: (x^2 + y^2 - 1)^3 - x^2 * y^3 with tighter scale and upper cleft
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
        "pride_banner": {
            "size": [1024, 384],
            "slots": {
                "V2_Pride_LifeMant": {"u_min": 0.16, "u_max": 0.31, "v_min": 0.25, "v_max": 0.50},
                "V2_Pride_LifeE": {"u_min": 0.32, "u_max": 0.39, "v_min": 0.27, "v_max": 0.48},
                "V2_Pride_LifeExp": {"u_min": 0.40, "u_max": 0.55, "v_min": 0.25, "v_max": 0.50},
                "V2_Pride_AreaNum": {"u_min": 0.74, "u_max": 0.90, "v_min": 0.25, "v_max": 0.50},
            },
        },
    }
    OUT_LAYOUT.write_text(json.dumps(layout, indent=2, ensure_ascii=False), encoding="utf-8")


def main():
    MAT_DIR.mkdir(parents=True, exist_ok=True)
    make_tab0_mine()
    make_tab1_equip()
    make_tab2_research()
    make_tab3_contract()
    make_tab4_achieve()
    make_pride_banner()
    make_vfx_sprites()
    export_layout_json()
    print("Generated all v2.0 UI tabs (5), pride banner, VFX sprites (4), and tablet_touch_layout.json.")


if __name__ == "__main__":
    main()
