from PIL import Image, ImageDraw, ImageFont
import os, glob
BASE = os.path.expanduser("~/workspace/PocketMiner-VRChat/Assets/PocketMiner")
OUT = f"{BASE}/Materials/tablet_ui_main.png"
def find_font(sz):
    for pat in ["/usr/share/fonts/**/NotoSansCJK*Bold*.ttc","/usr/share/fonts/**/NotoSansJP*.otf","/usr/share/fonts/**/NotoSansCJK*.ttc"]:
        g = glob.glob(pat, recursive=True)
        if g: return ImageFont.truetype(g[0], sz)
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", sz)
W,H=1280,800
img=Image.new("RGB",(W,H),(8,14,18)); d=ImageDraw.Draw(img)
CY=(0,220,255); OR=(255,130,20); PANEL=(14,28,38); LINE=(0,120,150); GOLD=(255,200,60); GREEN=(40,220,110); GRAY=(90,100,110)
def rr(x,y,w,h,fill=None,outline=None,r=12,width=3):
    d.rounded_rectangle([x,y,x+w,y+h],radius=r,fill=fill,outline=outline,width=width)
def txt(x,y,s,sz,col=(230,245,250),anchor="la"):
    d.text((x,y),s,font=find_font(sz),fill=col,anchor=anchor)
def bar(x,y,w,h,frac,col,bg=(30,45,55)):
    rr(x,y,w,h,fill=bg,outline=None,r=h//2); 
    if frac>0: rr(x,y,int(w*frac),h,fill=col,outline=None,r=h//2)
# top status bar
rr(16,14,W-32,64,fill=PANEL,outline=LINE)
txt(34,30,"POCKET MINER",28,CY)
txt(560,24,"$ 12.48M",40,GOLD,anchor="ma")
txt(700,32,"◆ 48",26,(150,240,255))
txt(810,32,"AREA 4 / 深層 2",24)
bar(1000,34,150,16,0.68,GREEN); txt(1162,30,"102/150",22,OR)
# next-area progress
bar(16,88,W-32,8,0.62,GOLD,bg=(40,36,20))
txt(1196,98,"次のエリアまで 62%",17,(200,190,150),anchor="ra")
# left: ores
rr(16,110,284,590,fill=PANEL,outline=LINE)
txt(32,122,"鉱石インベントリ",24,CY)
ores=[("石炭",842,2,"coal",False),("鉄鉱石",517,6,"iron",False),("銅鉱石",233,14,"copper",False),("銀鉱石",96,30,"silver",False),("金鉱石",41,75,"gold",False),("クリスタル",0,200,"crystal",True)]
y=162
for name,n,sell,key,locked in ores:
    ip=f"{BASE}/Icons/ore_{key}.png"
    if os.path.exists(ip):
        ic=Image.open(ip).resize((54,54))
        if locked: ic=ic.convert("L").convert("RGBA")
        img.paste(ic,(30,y),ic)
    txt(94,y+2,name,24,(120,125,130) if locked else (230,245,250))
    if locked: txt(94,y+34,"エリア5で解放",18,GRAY)
    else:
        txt(288,y+2,f"{n:,}",24,GOLD,anchor="ra"); txt(288,y+34,f"売値 ${sell}",18,(170,190,200),anchor="ra")
    y+=90
# center: equipment
rr(316,110,584,590,fill=PANEL,outline=LINE)
txt(332,122,"設備",24,CY)
equip=[("採掘機",18,"採掘 +36/秒 → +38/秒","$ 48,000",True),("精錬炉",15,"精錬 15/秒 → 16/秒","$ 96,000",True),("コンベア",12,"自動売却 22% → 24%","$ 30,000",True),("発電機",14,"電力 +140 → +150","$ 64,000",True),("ドローン",6,"採掘 +72/秒 → +84/秒","$ 250,000",False)]
y=160
for name,lv,eff,cost,afford in equip:
    txt(332,y,name,26); txt(470,y,f"Lv.{lv}",24,OR)
    bar(332,y+38,300,12,lv/30,CY)
    for k in range(1,3): d.line([332+100*k,y+36,332+100*k,y+52],fill=(10,20,28),width=2)
    txt(332,y+58,eff,19,(170,200,210))
    if afford: rr(716,y+8,168,64,fill=(0,80,38),outline=GREEN,width=4)
    else: rr(716,y+8,168,64,fill=(40,45,50),outline=GRAY,width=3)
    txt(800,y+16,"購入",23,(230,255,240) if afford else (150,155,160),anchor="ma")
    txt(800,y-16,cost,19,GOLD if afford else GRAY,anchor="ma")
    y+=110
# right: contracts (3 slots) + prestige
rr(916,110,348,300,fill=PANEL,outline=LINE)
txt(932,122,"納品契約",24,CY)
txt(932,158,"クリスタル × 25",23); bar(932,192,316,14,0.64,OR)
txt(932,214,"報酬 $ 540,000 + ◆2",20,GOLD); bar(932,244,316,8,0.45,(255,90,90),bg=(50,30,30)); txt(1248,254,"残り 3:24",17,(255,150,150),anchor="ra")
d.line([932,282,1248,282],fill=LINE,width=2)
txt(932,294,"金鉱石 × 40",23,(170,200,210)); txt(932,330,"報酬 $ 450,000 + ◆1",20,(170,180,190))
d.line([932,366,1248,366],fill=LINE,width=2)
txt(932,376,"次の契約まで 7:12",20,GRAY)
rr(916,426,348,274,fill=PANEL,outline=LINE)
txt(932,438,"惑星移転",24,CY)
txt(932,482,"倍率 ×3.0 → ×4.5",27,(220,190,255))
txt(932,528,"移転回数 3",22)
bar(932,566,316,14,0.81,(190,90,255))
txt(932,590,"条件まで 81%",19,(200,190,220))
rr(932,622,316,58,fill=(150,70,0),outline=OR,width=3)
txt(1090,638,"移転する",25,(255,240,220),anchor="ma")
# bottom nav
labels=["採掘","設備","研究","契約","実績"]
for i,lb in enumerate(labels):
    x=16+i*250
    rr(x,716,234,70,fill=(0,70,95) if i==1 else PANEL,outline=LINE)
    txt(x+117,738,lb,27,CY if i==1 else (200,220,230),anchor="ma")
    if lb=="契約": d.ellipse([x+196,724,x+216,744],fill=(255,50,50))
img.save(OUT); img.save(f"{BASE}/Materials/tablet_ui_v2.png")
print("UI v2 saved")
