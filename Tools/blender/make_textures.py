from PIL import Image, ImageDraw, ImageFont
import random, os
OUT = os.path.expanduser("~/workspace/PocketMiner-VRChat/Assets/PocketMiner/Materials/factory")
os.makedirs(OUT, exist_ok=True)
rnd = random.Random(7)
def font(sz, bold=True):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(p, sz)
def grunge(img, n=2500, alpha=60):
    d = ImageDraw.Draw(img, "RGBA")
    for _ in range(n):
        x,y = rnd.randint(0,img.width), rnd.randint(0,img.height)
        r = rnd.randint(1,5); c = rnd.choice([(0,0,0,alpha),(255,255,255,alpha//2),(60,40,20,alpha)])
        d.ellipse([x-r,y-r,x+r,y+r], fill=c)
    return img

# Floor: dark diamond-plate-ish metal with stains and panel seams
img = Image.new("RGB",(1024,1024),(52,54,58)); d=ImageDraw.Draw(img)
for y in range(0,1024,64):
    for x in range(0,1024,64):
        for dx,dy in [(16,16),(48,48)]:
            d.line([x+dx-8,y+dy,x+dx+8,y+dy], fill=(78,80,86), width=4)
            d.line([x+dx,y+dy-8,x+dx,y+dy+8], fill=(40,42,46), width=2)
d.line([0,0,1024,0], fill=(20,20,22), width=6); d.line([0,512,1024,512], fill=(20,20,22), width=4); d.line([512,0,512,1024], fill=(20,20,22), width=4)
for cx,cy in [(0,0),(512,0),(1024,0),(0,512),(512,512),(1024,512),(0,1024),(512,1024),(1024,1024)]:
    d.ellipse([cx-10,cy-10,cx+10,cy+10], fill=(30,30,34), outline=(90,92,98), width=3)
grunge(img, 4000, 50); img.save(f"{OUT}/floor.png")

# Hazard stripes
img = Image.new("RGB",(512,128),(240,160,0)); d=ImageDraw.Draw(img)
for x in range(-128,640,128): d.polygon([(x,128),(x+64,0),(x+128,0),(x+64,128)], fill=(15,15,15))
grunge(img, 700, 70); img.save(f"{OUT}/hazard.png")

# Control panel face: gauges, buttons, labels
img = Image.new("RGB",(1024,640),(38,40,44)); d=ImageDraw.Draw(img)
d.rectangle([16,16,1008,624], outline=(110,114,120), width=4)
for i,(gx,gy) in enumerate([(180,180),(512,180),(844,180)]):
    d.ellipse([gx-110,gy-110,gx+110,gy+110], fill=(225,228,230), outline=(10,10,10), width=6)
    for a in range(0,11):
        import math; ang=math.radians(210-a*24); x1=gx+85*math.cos(ang); y1=gy+85*math.sin(ang); x2=gx+100*math.cos(ang); y2=gy+100*math.sin(ang)
        d.line([x1,y1,x2,y2], fill=(20,20,20), width=4)
    import math; ang=math.radians(210- (i*3+4)*24); d.line([gx,gy,gx+78*math.cos(ang),gy+78*math.sin(ang)], fill=(220,40,30), width=8)
    d.ellipse([gx-14,gy-14,gx+14,gy+14], fill=(30,30,30))
cols=[(220,40,30),(30,200,80),(240,180,30),(30,140,255)]
for i,c in enumerate(cols):
    x=140+i*250; y=440; d.ellipse([x-45,y-45,x+45,y+45], fill=c, outline=(12,12,12), width=5)
    d.ellipse([x-45,y-45,x+10,y-5], fill=(255,255,255))
d.rectangle([90,545,934,600], fill=(16,90,100)); d.text((110,558),"POCKET MINER  CONTROL", font=font(36), fill=(120,255,255))
grunge(img, 1200, 40); img.save(f"{OUT}/panel.png")

# Warning sign
img = Image.new("RGB",(512,384),(245,180,0)); d=ImageDraw.Draw(img)
d.rectangle([10,10,502,374], outline=(10,10,10), width=10)
d.polygon([(256,40),(90,300),(422,300)], outline=(180,20,20), width=14)
d.text((238,130),"!", font=font(150), fill=(180,20,20))
d.text((96,308),"DANGER  HOT", font=font(52), fill=(10,10,10))
img.save(f"{OUT}/sign_danger.png")

# Crate side: stenciled metal crate
img = Image.new("RGB",(512,512),(86,74,52)); d=ImageDraw.Draw(img)
d.rectangle([14,14,498,498], outline=(52,44,30), width=16)
d.line([14,14,498,498], fill=(60,50,34), width=8); d.line([498,14,14,498], fill=(60,50,34), width=8)
d.text((110,215),"ORE  07", font=font(72), fill=(30,26,18))
grunge(img, 1500, 60); img.save(f"{OUT}/crate.png")
print("textures:", sorted(os.listdir(OUT)))
