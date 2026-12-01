from PIL import Image, ImageDraw, ImageFont
import os, glob
OUT = os.path.expanduser("~/workspace/PocketMiner-VRChat/Assets/PocketMiner/Materials")
def find_font(sz):
    for pat in ["/usr/share/fonts/**/NotoSansCJK*Bold*.ttc","/usr/share/fonts/**/NotoSansJP*.otf","/usr/share/fonts/**/NotoSansCJK*.ttc"]:
        g = glob.glob(pat, recursive=True)
        if g: return ImageFont.truetype(g[0], sz)
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", sz)
W,H = 1280, 800
img = Image.new("RGB",(W,H),(8,14,18)); d = ImageDraw.Draw(img)
CY=(0,220,255); OR=(255,130,20); BG=(10,20,28); PANEL=(14,28,38); LINE=(0,120,150)
def rr(x,y,w,h,fill=None,outline=None,r=14,width=3):
    d.rounded_rectangle([x,y,x+w,y+h], radius=r, fill=fill, outline=outline, width=width)
def txt(x,y,s,sz,col=(230,245,250),anchor="la"):
    d.text((x,y),s,font=find_font(sz),fill=col,anchor=anchor)
# top status bar
rr(16,14,W-32,74,fill=PANEL,outline=LINE)
txt(36,32,"POCKET MINER",30,CY)
txt(330,30,"$ 12,483,920",34,(255,215,80))
txt(700,30,"◆ 48",30,(150,240,255))
txt(830,30,"AREA 4 / 深層 2",28)
d.polygon([(1152,28),(1132,58),(1148,58),(1140,80),(1170,46),(1154,46)], fill=OR)
txt(1180,32,"82/120",28,OR)
# left: ore inventory
rr(16,104,330,520,fill=PANEL,outline=LINE)
txt(36,120,"鉱石インベントリ",28,CY)
ores=[("石炭",842,"coal"),("鉄鉱石",517,"iron"),("銅鉱石",233,"copper"),("銀鉱石",96,"silver"),("金鉱石",41,"gold"),("クリスタル",7,"crystal")]
import os as _os
ICON_DIR=_os.path.expanduser("~/workspace/PocketMiner-VRChat/Assets/PocketMiner/Icons")
y=170
for name,n,key in ores:
    ip=f"{ICON_DIR}/ore_{key}.png"
    if _os.path.exists(ip):
        ic=Image.open(ip).resize((44,44))
        img.paste(ic,(38,y-6),ic)
    else:
        d.polygon([(56,y+16),(72,y),(88,y+16),(72,y+32)], fill=(150,150,150), outline=(230,230,230))
    txt(104,y+2,name,26); txt(320,y+2,f"{n:,}",26,(255,215,80),anchor="ra")
    y+=62
rr(36,548,290,56,fill=(120,50,0),outline=OR)
txt(181,562,"全て売却",28,(255,240,220),anchor="ma")
# center: equipment
rr(362,104,560,520,fill=PANEL,outline=LINE)
txt(382,120,"設備",28,CY)
equip=[("採掘機",18,72,"$ 48,000"),("精錬炉",15,55,"$ 96,000"),("コンベア",12,40,"$ 30,000"),("発電機",14,63,"$ 64,000"),("ドローン",6,20,"$ 250,000")]
y=168
for name,lv,pc,cost in equip:
    txt(382,y,name,26); txt(600,y,f"Lv.{lv}",26,OR)
    rr(382,y+40,330,16,fill=(30,45,55),outline=None,r=8)
    rr(382,y+40,int(330*pc/100),16,fill=CY,outline=None,r=8)
    rr(730,y+18,172,52,fill=(0,90,40),outline=(40,255,120))
    txt(816,y+30,"購入",24,(230,255,240),anchor="ma")
    txt(816,y-4,cost,20,(255,215,80),anchor="ma")
    y+=90
# right: contract + prestige
rr(938,104,326,250,fill=PANEL,outline=LINE)
txt(958,120,"納品契約",28,CY)
txt(958,166,"クリスタル × 25",26)
rr(958,214,286,20,fill=(30,45,55),outline=None,r=10)
rr(958,214,int(286*0.64),20,fill=OR,outline=None,r=10)
txt(958,248,"進捗 16 / 25",24)
txt(958,292,"報酬 $ 540,000 + ◆1",24,(255,215,80))
rr(938,370,326,254,fill=PANEL,outline=LINE)
txt(958,386,"惑星移転",28,CY)
txt(958,432,"移転回数 3",26)
txt(958,478,"ボーナス +150%",26)
rr(958,540,286,60,fill=(70,0,110),outline=(190,90,255))
txt(1101,556,"移転する",27,(245,235,255),anchor="ma")
# bottom nav
labels=["工場","設備","研究","実績","設定"]
for i,lb in enumerate(labels):
    x=16+i*250
    fill=(0,70,95) if i==0 else PANEL
    rr(x,648,234,120,fill=fill,outline=LINE)
    txt(x+117,696,lb,34,CY if i==0 else (200,220,230),anchor="ma")
img.save(f"{OUT}/tablet_ui_main.png")
print("UI saved", img.size)
