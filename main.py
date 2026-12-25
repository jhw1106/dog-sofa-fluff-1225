import math, os, struct, zlib

W = H = 1024
buf = bytearray(W * H * 3)

def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i+3] = bytes(c)

def rect(x0, y0, x1, y1, c):
    x0, x1 = max(0, int(x0)), min(W, int(x1))
    row = bytes(c) * max(0, x1 - x0)
    for y in range(max(0, int(y0)), min(H, int(y1))):
        i = (y * W + x0) * 3
        buf[i:i+len(row)] = row

def ellipse(cx, cy, rx, ry, c):
    for y in range(int(cy-ry), int(cy+ry)+1):
        t = (y-cy)/ry
        if abs(t) > 1: continue
        dx = rx * math.sqrt(1-t*t)
        rect(cx-dx, y, cx+dx, y+1, c)

def circle(cx, cy, r, c): ellipse(cx, cy, r, r, c)

def rrect(x0, y0, x1, y1, r, c):
    rect(x0+r, y0, x1-r, y1, c); rect(x0, y0+r, x1, y1-r, c)
    for cx, cy in [(x0+r,y0+r),(x1-r,y0+r),(x0+r,y1-r),(x1-r,y1-r)]:
        circle(cx, cy, r, c)

def poly(pts, c):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys))+1):
        xs = []
        for (x1,y1),(x2,y2) in zip(pts, pts[1:]+pts[:1]):
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y-y1)*(x2-x1)/(y2-y1))
        xs.sort()
        for i in range(0, len(xs)-1, 2):
            rect(xs[i], y, xs[i+1], y+1, c)

def line(x1, y1, x2, y2, w, c):
    n = max(2, int(math.hypot(x2-x1, y2-y1)))
    for i in range(n+1):
        circle(x1+(x2-x1)*i/n, y1+(y2-y1)*i/n, w/2, c)

def curve(pts, w, c):
    for a, b in zip(pts, pts[1:]): line(a[0],a[1],b[0],b[1],w,c)

def fluff(cx, cy, s):
    for dx, dy, r in [(-38,8,34),(0,-14,44),(40,6,36),(8,18,40),(-14,20,30)]:
        circle(cx+dx*s, cy+dy*s, r*s, (205,218,228))
    for dx, dy, r in [(-38,4,32),(0,-18,42),(40,2,34),(8,14,38),(-14,16,28)]:
        circle(cx+dx*s, cy+dy*s, r*s, (252,252,248))

def save(path):
    raw = b"".join(b"\x00" + bytes(buf[y*W*3:(y+1)*W*3]) for y in range(H))
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t+d) & 0xffffffff)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f: f.write(png)
    print(path, len(png), "bytes", W, "x", H)

# --- scene: golden retriever, proudly innocent amid exploded cushion ---
rect(0, 0, W, 700, (250, 231, 199))          # warm wall
rect(0, 700, W, H, (176, 124, 84))           # floor
for x in range(0, W, 128): line(x, 700, x-60, H, 4, (150, 102, 66))
rrect(70, 90, 330, 330, 18, (255, 248, 232)) # picture frame
rrect(95, 115, 305, 305, 10, (168, 205, 220))
circle(250, 170, 34, (255, 205, 84))
poly([(95,305),(190,205),(275,305)], (110, 160, 120))
# sofa
rrect(95, 430, 929, 760, 70, (38, 128, 134))
rrect(95, 430, 929, 560, 70, (48, 148, 154))
rrect(60, 540, 230, 800, 60, (32, 112, 120))
rrect(794, 540, 964, 800, 60, (32, 112, 120))
rrect(215, 640, 512, 780, 36, (58, 162, 168))
rrect(512, 640, 809, 780, 36, (52, 152, 160))
# torn cushion halves flanking the dog, stuffing bursting out
poly([(215,640),(430,600),(470,720),(250,775)], (232, 122, 92))
poly([(809,640),(600,600),(565,720),(780,775)], (232, 122, 92))
poly([(250,665),(420,630),(440,700),(280,740)], (198, 88, 66))
poly([(775,665),(610,630),(590,700),(745,740)], (198, 88, 66))
for cx, cy, s in [(330,620,1.0),(700,620,1.0),(180,760,0.9),(850,760,0.9),
                  (300,860,1.1),(720,870,1.1),(512,920,1.2),(120,900,0.8),
                  (905,905,0.8),(430,790,0.7),(600,790,0.7)]:
    fluff(cx, cy, s)
# tail wagging innocently
curve([(640,800),(740,790),(800,720)], 52, (214, 154, 72))
curve([(640,800),(740,790),(800,720)], 34, (232, 176, 92))
# dog body sitting tall and proud
ellipse(512, 720, 165, 185, (226, 166, 82))
ellipse(512, 760, 112, 140, (244, 200, 128))
ellipse(395, 875, 78, 42, (226, 166, 82))    # haunches
ellipse(629, 875, 78, 42, (226, 166, 82))
rect(448, 760, 492, 905, (232, 176, 92))     # front legs
rect(532, 760, 576, 905, (232, 176, 92))
ellipse(470, 912, 46, 24, (244, 200, 128))   # paws
ellipse(554, 912, 46, 24, (244, 200, 128))
for x in (452, 470, 488, 536, 554, 572):
    line(x, 898, x, 922, 5, (180, 120, 58))
# ears, then head
ellipse(378, 470, 62, 128, (196, 128, 58))
ellipse(646, 470, 62, 128, (196, 128, 58))
ellipse(512, 450, 158, 148, (238, 186, 102))
ellipse(512, 382, 120, 66, (244, 200, 128))
# snout, nose, tiny innocent mouth
ellipse(512, 535, 92, 66, (250, 222, 168))
ellipse(512, 505, 40, 28, (58, 42, 40))
circle(498, 496, 10, (120, 100, 96))
curve([(512,532),(512,552),(488,566)], 7, (120, 76, 44))
curve([(512,552),(536,566)], 7, (120, 76, 44))
# eyes glancing sideways, brows raised: "who, me?"
for cx in (448, 576):
    ellipse(cx, 438, 34, 40, (255, 255, 255))
    circle(cx+15, 432, 17, (52, 36, 28))
    circle(cx+20, 425, 6, (255, 255, 255))
curve([(408,382),(448,362),(488,380)], 11, (176, 112, 50))
curve([(536,380),(576,362),(616,382)], 11, (176, 112, 50))
ellipse(408, 512, 34, 20, (246, 168, 140))   # blush
ellipse(616, 512, 34, 20, (246, 168, 140))
# fluff stuck on head and ear: the evidence
fluff(512, 300, 0.75)
fluff(380, 560, 0.55)
fluff(648, 545, 0.5)
# collar + tag
curve([(420,592),(512,628),(604,592)], 26, (206, 64, 64))
circle(512, 632, 20, (250, 200, 70))
circle(512, 632, 9, (222, 164, 40))
# floating fluff in the air
for cx, cy, s in [(150,430,0.55),(880,400,0.6),(760,250,0.5),(250,470,0.45),(640,170,0.45)]:
    fluff(cx, cy, s)

# one last piece of fluff drifting down in front of his nose
fluff(512, 150, 0.4)
os.makedirs("/output", exist_ok=True)
save("/output/entry.png")
