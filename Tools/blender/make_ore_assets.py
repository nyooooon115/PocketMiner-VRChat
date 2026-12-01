from PIL import Image, ImageDraw, ImageFont
import random, os, math
BASE = os.path.expanduser("~/workspace/PocketMiner-VRChat/Assets/PocketMiner")
ICONS = f"{BASE}/Icons"; TEXD = f"{BASE}/Materials/ores"
os.makedirs(ICONS, exist_ok=True); os.makedirs(TEXD, exist_ok=True)
# name, main color, dark, light, kind (nugget/crystal)
ORES = [
 ("coal","石炭",(52,52,58),(25,25,30),(110,110,120),"nugget"),
 ("iron","鉄鉱石",(150,105,70),(90,60,35),(200,160,115),"nugget"),
 ("copper","銅鉱石",(205,110,50),(130,60,25),(245,170,100),"nugget"),
 ("silver","銀鉱石",(200,205,215),(130,135,150),(245,248,255),"nugget"),
 ("gold","金鉱石",(245,195,40),(160,115,15),(255,235,140),"nugget"),
 ("crystal","クリスタル",(50,220,245),(15,110,160),(170,250,255),"crystal"),
 ("platinum","プラチナ鉱石",(225,230,240),(150,155,170),(255,255,255),"nugget"),
 ("mithril","ミスリル鉱石",(60,200,190),(25,110,120),(160,245,235),"crystal"),
 ("adamant","アダマン鉱石",(70,90,200),(35,45,110),(140,165,255),"crystal"),
 ("orihalcum","オリハルコン",(90,220,120),(40,120,60),(180,255,200),"crystal"),
 ("starcore","星核結晶",(170,90,230),(90,40,140),(225,180,255),"crystal"),
 ("darkmatter","ダークマター塊",(45,30,70),(15,10,30),(110,80,170),"nugget"),
 ("antimatter","反物質鉱石",(245,245,250),(170,170,190),(255,255,255),"crystal"),
 ("spacetime","時空結晶",(240,120,200),(140,50,140),(255,200,240),"crystal"),
]
def shade(c, f): return tuple(max(0,min(255,int(x*f))) for x in c)
def nugget_icon(main, dark, light):
    img = Image.new("RGBA",(256,256),(0,0,0,0)); d=ImageDraw.Draw(img)
    pts=[(40,180),(60,90),(120,45),(190,60),(220,130),(200,200),(110,220),(55,205)]
    d.polygon(pts, fill=main, outline=(20,16,12), width=6)
    d.polygon([(60,90),(120,45),(128,120),(80,140)], fill=light)
    d.polygon([(190,60),(220,130),(200,200),(150,150),(128,120)], fill=dark)
    d.polygon([(80,140),(128,120),(150,150),(110,220),(55,205),(40,180)], fill=shade(main,0.8))
    # sparkle veins
    for (x,y) in [(105,95),(160,110),(90,170)]:
        d.polygon([(x,y-11),(x+7,y),(x,y+11),(x-7,y)], fill=light)
        d.polygon([(x-3,y-3),(x+3,y-3),(x+3,y+3),(x-3,y+3)], fill=(255,255,255))
    return img
def crystal_icon(main, dark, light):
    img = Image.new("RGBA",(256,256),(0,0,0,0)); d=ImageDraw.Draw(img)
    # three shards
    shards=[((128,18),(168,150),(128,205),(88,150)),((52,90),(92,190),(58,225),(30,150)),((204,90),(226,150),(198,225),(164,190))]
    for s in shards:
        d.polygon(s, fill=main, outline=(15,20,25), width=5)
        cx=sum(p[0] for p in s)//4
        d.polygon([s[0],(cx,s[1][1]),s[2]], fill=light)
        d.polygon([s[0],s[3],s[2],(cx,s[1][1])], fill=dark)
    d.polygon([(40,225),(216,225),(190,242),(66,242)], fill=(40,34,30))  # base rock
    return img
def rock_texture(main, dark, light, seed):
    rnd=random.Random(seed)
    img=Image.new("RGB",(512,512),(38,36,34)); d=ImageDraw.Draw(img)
    for _ in range(2600):
        x,y=rnd.randint(0,511),rnd.randint(0,511); r=rnd.randint(2,9)
        c=rnd.choice([(48,45,42),(70,66,60),(40,38,36),(80,75,68)])
        d.ellipse([x-r,y-r,x+r,y+r], fill=c)
    # ore veins / clusters
    # large soft ore-color patches so the ore type reads at a glance
    for _ in range(14):
        x,y=rnd.randint(0,511),rnd.randint(0,511); r=rnd.randint(28,60)
        d.ellipse([x-r,y-r,x+r,y+r], fill=shade(main,0.55))
    for _ in range(30):
        x,y=rnd.randint(20,490),rnd.randint(20,490)
        for k in range(rnd.randint(3,7)):
            r=rnd.randint(6,18); dx,dy=rnd.randint(-16,16),rnd.randint(-16,16)
            c=rnd.choice([main,light,shade(main,0.75)])
            d.polygon([(x+dx,y+dy-r),(x+dx+r,y+dy),(x+dx,y+dy+r),(x+dx-r,y+dy)], fill=c)
    return img
for i,(key,jp,main,dark,light,kind) in enumerate(ORES):
    icon = nugget_icon(main,dark,light) if kind=="nugget" else crystal_icon(main,dark,light)
    icon.save(f"{ICONS}/ore_{key}.png")
    rock_texture(main,dark,light,seed=100+i).save(f"{TEXD}/rock_{key}.png")
# icon sheet montage
cols=5; rows=(len(ORES)+cols-1)//cols
sheet=Image.new("RGB",(cols*270, rows*300),(16,20,26)); ds=ImageDraw.Draw(sheet)
try: f=ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",26)
except: f=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",26)
for i,(key,jp,main,dark,light,kind) in enumerate(ORES):
    ic=Image.open(f"{ICONS}/ore_{key}.png")
    x=(i%cols)*270+7; y=(i//cols)*300+5
    sheet.paste(ic,(x,y),ic); ds.text((x+128,y+262),jp,font=f,fill=(230,240,245),anchor="ma")
sheet.save(f"{ICONS}/ore_icon_sheet.png")
print("icons:",len(ORES),"textures:",len(ORES),"sheet saved")
