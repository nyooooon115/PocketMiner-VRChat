"""Build lightweight single-material expedition stations (OBJ units are metres)."""
import math
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2] / "Assets/PocketMiner"
COLORS = ["#182833", "#314958", "#627e85", "#e6c16a", "#db7736", "#1fa99f", "#cfe9d7", "#6e87d0"]


class Station:
    def __init__(self, name):
        self.name = name
        self.vertices = []
        self.faces = []

    def part(self, vertices, faces, color):
        start = len(self.vertices) + 1
        self.vertices.extend(vertices)
        self.faces.extend((tuple(start + i for i in face), color + 1) for face in faces)

    def box(self, x, y, z, w, h, d, color):
        vs = [(x + sx*w/2, y + sy*h/2, z + sz*d/2)
              for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
        self.part(vs, [(0,2,3,1),(4,5,7,6),(0,4,6,2),(1,3,7,5),(2,6,7,3),(0,1,5,4)], color)

    def ring(self, x, y, z, r0, r1, height, color, segments=12):
        vs = [(x+r*math.cos(a*math.tau/segments), y+dy, z+r*math.sin(a*math.tau/segments))
              for r,dy in ((r0,0),(r1,height)) for a in range(segments)]
        faces = [(i, i+segments, (i+1)%segments+segments, (i+1)%segments) for i in range(segments)]
        faces += [tuple(range(segments)),tuple(reversed(range(segments,segments*2)))]
        self.part(vs,faces,color)

    def save(self):
        lines = ["o " + self.name] + ["v %.6f %.6f %.6f" % xyz for xyz in self.vertices]
        lines += [f"vt {(i+0.5)/len(COLORS):.6f} 0.5" for i in range(len(COLORS))]
        lines += ["s off"] + ["f " + " ".join(f"{i}/{c}" for i in face) for face,c in self.faces]
        (ROOT/"Models"/(self.name+".obj")).write_text("\n".join(lines)+"\n", "ascii")


def build():
    atlas = Image.new("RGB", (128,16))
    d=ImageDraw.Draw(atlas)
    for i,color in enumerate(COLORS):
        d.rectangle((i*16,0,i*16+15,15),fill=color)
    atlas.save(ROOT/"Materials/station_palette.png")
    for name in ["BoreTower","WashPlant","RelayArray"]:
        m=Station(name)
        m.box(0,.006,0,.18,.012,.12,0)
        m.box(0,.014,0,.17,.006,.11,2)
        for x in [-.067,.067]:
            for z in [-.04,.04]:
                m.ring(x,.017,z,.011,.009,.009,1,8)
        if name=="BoreTower":
            for x in [-.042,.042]:
                for z in [-.031,.031]:
                    m.box(x,.095,z,.009,.145,.009,4)
            for y in [.046,.088,.13,.167]:
                m.box(0,y,0,.099,.006,.078,1)
                m.box(0,y+.004,-.04,.088,.003,.004,3)
            m.ring(0,.021,0,.003,.018,.029,2)
            m.ring(0,.049,0,.011,.011,.12,2)
            m.ring(0,.17,0,.032,.025,.018,4)
            for i in range(6):
                m.box(-.052,.039+.019*i,.038,.019,.003,.004,3)
        elif name=="WashPlant":
            for x in [-.047,.041]:
                m.ring(x,.018,0,.015,.033,.043,2)
                m.ring(x,.061,0,.033,.033,.048,5)
                m.ring(x,.101,0,.035,.035,.007,6)
                m.ring(x,.109,0,.033,.016,.012,2)
                m.ring(x,.121,0,.009,.009,.01,3)
            m.box(0,.082,-.035,.11,.009,.012,1)
            for x in [-.069,.071]:
                m.box(x,.054,-.034,.007,.068,.006,4)
        else:
            m.box(0,.035,0,.085,.035,.065,1)
            m.ring(0,.05,0,.017,.011,.082,2)
            for i in range(4):
                m.ring(0,.063+.015*i,0,.014,.014,.003,7)
            m.ring(0,.13,0,.008,.062,.028,7,20)
            m.ring(0,.158,0,.062,.058,.004,6,20)
            m.ring(0,.162,0,.005,.002,.032,3,8)
            for x in [-.064,.064]:
                m.box(x,.045,0,.028,.05,.028,1)
                m.box(x,.047,-.015,.022,.022,.003,5)
        m.save()


if __name__ == "__main__":
    build()