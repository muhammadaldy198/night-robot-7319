import os, zlib, struct, math, random

W, H, SS = 600, 800, 2
px = bytearray(W * SS * H * SS * 3)

def blend(x, y, c, a=255):
    if 0 <= x < W * SS and 0 <= y < H * SS:
        i = (y * W * SS + x) * 3
        if a >= 255:
            px[i], px[i+1], px[i+2] = c
        else:
            px[i]   += (c[0] - px[i]) * a // 255
            px[i+1] += (c[1] - px[i+1]) * a // 255
            px[i+2] += (c[2] - px[i+2]) * a // 255

def span(y, x0, x1, c, a=255):
    y = int(round(y * SS)); x0 = int(round(x0 * SS)); x1 = int(round(x1 * SS))
    if y < 0 or y >= H * SS: return
    x0 = max(0, x0); x1 = min(W * SS - 1, x1)
    if a >= 255:
        row = bytes(c) * (x1 - x0 + 1)
        i = (y * W * SS + x0) * 3
        px[i:i+len(row)] = row
    else:
        for x in range(x0, x1 + 1): blend(x, y, c, a)

def poly(pts, c, a=255):
    ys = [p[1] for p in pts]
    y = math.ceil(min(ys) * SS) / SS
    while y <= max(ys):
        xs = []
        for i in range(len(pts)):
            x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(y, xs[i], xs[i+1], c, a)
        y += 1 / SS

def ellipse(cx, cy, rx, ry, c, a=255):
    y = cy - ry
    while y <= cy + ry:
        t = (y - cy) / ry
        dx = rx * math.sqrt(max(0.0, 1 - t * t))
        span(y, cx - dx, cx + dx, c, a)
        y += 1 / SS

def rrect(x, y, w, h, r, c, a=255):
    pts = []
    for cx, cy, s in [(x+w-r, y+r, -90), (x+w-r, y+h-r, 0), (x+r, y+h-r, 90), (x+r, y+r, 180)]:
        for k in range(9):
            t = math.radians(s + k * 11.25)
            pts.append((cx + r * math.cos(t), cy + r * math.sin(t)))
    poly(pts, c, a)

def line(x1, y1, x2, y2, w, c, a=255):
    d = math.hypot(x2 - x1, y2 - y1) or 1
    nx, ny = -(y2 - y1) / d * w / 2, (x2 - x1) / d * w / 2
    poly([(x1+nx, y1+ny), (x2+nx, y2+ny), (x2-nx, y2-ny), (x1-nx, y1-ny)], c, a)
    ellipse(x1, y1, w/2, w/2, c, a); ellipse(x2, y2, w/2, w/2, c, a)

def arch(x, y, w, h, c, a=255):
    rrect(x, y + w/2, w, h - w/2, 4, c, a)
    ellipse(x + w/2, y + w/2, w/2, w/2, c, a)

FONT = {
 'A':"01110 10001 10001 11111 10001 10001 10001",'B':"11110 10001 10001 11110 10001 10001 11110",
 'C':"01110 10001 10000 10000 10000 10001 01110",'D':"11100 10010 10001 10001 10001 10010 11100",
 'E':"11111 10000 10000 11110 10000 10000 11111",'F':"11111 10000 10000 11110 10000 10000 10000",
 'G':"01110 10001 10000 10111 10001 10001 01111",'H':"10001 10001 10001 11111 10001 10001 10001",
 'I':"01110 00100 00100 00100 00100 00100 01110",'J':"00111 00010 00010 00010 00010 10010 01100",
 'K':"10001 10010 10100 11000 10100 10010 10001",'L':"10000 10000 10000 10000 10000 10000 11111",
 'M':"10001 11011 10101 10101 10001 10001 10001",'N':"10001 11001 10101 10011 10001 10001 10001",
 'O':"01110 10001 10001 10001 10001 10001 01110",'P':"11110 10001 10001 11110 10000 10000 10000",
 'Q':"01110 10001 10001 10001 10101 10010 01101",'R':"11110 10001 10001 11110 10100 10010 10001",
 'S':"01111 10000 10000 01110 00001 00001 11110",'T':"11111 00100 00100 00100 00100 00100 00100",
 'U':"10001 10001 10001 10001 10001 10001 01110",'V':"10001 10001 10001 10001 10001 01010 00100",
 'W':"10001 10001 10001 10101 10101 10101 01010",'X':"10001 01010 00100 00100 00100 01010 10001",
 'Y':"10001 01010 00100 00100 00100 00100 00100",'Z':"11111 00001 00010 00100 01000 10000 11111",
 '0':"01110 10001 10001 10001 10001 10001 01110",'1':"00100 01100 00100 00100 00100 00100 01110",
 '2':"01110 10001 00001 00110 01000 10000 11111",'3':"11111 00010 00100 00010 00001 10001 01110",
 '4':"00010 00110 01010 10010 11111 00010 00010",'5':"11111 10000 11110 00001 00001 10001 01110",
 '6':"00110 01000 10000 11110 10001 10001 01110",'7':"11111 00001 00010 00100 01000 01000 01000",
 '8':"01110 10001 10001 01110 10001 10001 01110",'9':"01110 10001 10001 01111 00001 00010 01100",
 "'":"00100 00100 01000 00000 00000 00000 00000",' ':"00000 00000 00000 00000 00000 00000 00000",
 '!':"00100 00100 00100 00100 00100 00000 00100",'.':"00000 00000 00000 00000 00000 00000 00100",
}
def text(s, cx, y, scale, c):
    w = len(s) * 6 * scale - scale
    x = cx - w / 2
    for ch in s:
        rows = FONT[ch].split()
        for r in range(7):
            for k in range(5):
                if rows[r][k] == '1':
                    rrect(x + k*scale - scale*0.08, y + r*scale - scale*0.08,
                          scale*1.16, scale*1.16, scale*0.22, c)
        x += 6 * scale
    return w

CREAM=(255,243,214); INK=(38,32,54); CORAL=(238,90,70); GOLD=(245,183,49)
AMBER=(255,205,92); WOOD=(122,72,40); WOODD=(84,46,26); PAVED=(128,108,104)

def sign(cx, y, line1, line2, w=452):
    rrect(cx-w/2+6, y+8, w, 118, 26, INK, 90)
    rrect(cx-w/2, y, w, 118, 26, CREAM)
    for k in range(13):
        ellipse(cx-w/2+24+k*(w-48)/12, y+13, 5, 5, GOLD)
        ellipse(cx-w/2+24+k*(w-48)/12, y+105, 5, 5, GOLD)
    s1 = min(8.6, (w-56) / (len(line1)*6-1))
    text(line1, cx, y+22, s1, INK)
    text(line2, cx, y+79, 4.0, CORAL)

def door(cx, top, bottom, number):
    w = 104
    arch(cx-w/2-8, top-8, w+16, bottom-top+8, GOLD)
    arch(cx-w/2, top, w, bottom-top, WOODD)
    arch(cx-w/2+10, top+10, w-20, bottom-top-20, WOOD)
    arch(cx-30, top+22, 60, 96, AMBER)
    line(cx, top+24, cx, top+116, 5, WOODD)
    line(cx-29, top+70, cx+29, top+70, 5, WOODD)
    ellipse(cx-16, top+48, 13, 20, (255,255,255), 130)
    rrect(cx-36, bottom-118, 72, 86, 8, WOODD, 120)
    ellipse(cx+34, bottom-118, 8, 8, GOLD)
    ellipse(cx, top-40, 42, 42, CORAL)
    ellipse(cx, top-40, 35, 35, (196,64,48))
    text(number, cx, top-65, 7.2, CREAM)
    poly([(cx-72,bottom),(cx+72,bottom),(cx+88,bottom+18),(cx-88,bottom+18)], PAVED)
    poly([(cx-88,bottom+18),(cx+88,bottom+18),(cx+102,bottom+34),(cx-102,bottom+34)], (100,86,92))

def window(x, y, w, h):
    arch(x-7, y-7, w+14, h+14, CREAM)
    arch(x, y, w, h, AMBER)
    arch(x+8, y+8, w-16, h-16, (255,224,140))
    line(x+w/2, y+6, x+w/2, y+h-6, 5, WOODD)
    ellipse(x+22, y+34, 10, 26, (255,255,255), 120)

def planter(cx, cy):
    poly([(cx-34,cy),(cx+34,cy),(cx+24,cy+42),(cx-24,cy+42)], CORAL)
    rrect(cx-38, cy-10, 76, 16, 6, (196,64,48))
    for dx, dy, r in [(-24,-26,18),(0,-38,22),(24,-26,18),(-10,-18,16),(12,-16,15)]:
        ellipse(cx+dx, cy+dy, r, r*0.8, (46,150,84))
    for dx, dy in [(-20,-34),(6,-48),(24,-30)]:
        ellipse(cx+dx, cy+dy, 7, 7, GOLD)

def nightrobot_scene():
    # night backdrop: stand out from a pastel daytime field
    for y in range(0, 800, 4):
        t = y / 800
        rrect(0, y, 600, 4, 0, (int(16+34*t), int(22+46*t), int(54+66*t)))
    random.seed(11)
    for _ in range(80):
        ellipse(random.uniform(10,590), random.uniform(10,400), 2.2, 2.2,
                (255,244,200), random.randint(90,220))
    ellipse(510, 84, 40, 40, (255,240,196))
    ellipse(488, 72, 34, 34, (28,38,80))
    rrect(0, 700, 600, 100, 0, (36,42,70))
    for x in range(0, 601, 75):
        line(x, 700, x-30, 800, 3, (56,64,96))
    line(0, 700, 600, 700, 4, (80,90,130))
    BRICK=(150,70,84); BRICKD=(112,50,66); MORTAR=(196,140,140)
    METAL=(96,190,205); METALD=(54,126,150); METALL=(190,235,242)
    # building first: brick storefront with cornice
    rrect(92, 330, 416, 372, 18, BRICKD)
    rrect(104, 342, 392, 348, 14, BRICK)
    for yy in range(362, 690, 30):
        line(108, yy, 492, yy, 3, MORTAR, 100)
        for xx in range(130 + ((yy//30) % 2) * 34, 492, 68):
            line(xx, yy, xx, yy+30, 3, MORTAR, 80)
    rrect(78, 314, 444, 30, 12, (255,238,205))
    rrect(78, 314, 444, 10, 5, GOLD)
    # giant robot head on the roof: what the shop sells
    line(300, 82, 300, 138, 10, INK)
    ellipse(300, 72, 24, 24, CORAL); ellipse(300, 72, 13, 13, GOLD)
    ellipse(146, 212, 30, 52, METALD); ellipse(454, 212, 30, 52, METALD)
    ellipse(146, 212, 16, 34, GOLD); ellipse(454, 212, 16, 34, GOLD)
    rrect(158, 130, 284, 168, 64, METALD)
    rrect(172, 144, 256, 140, 54, METAL)
    rrect(196, 166, 208, 96, 44, (18,32,58))
    for cx in (252, 348):
        ellipse(cx, 204, 30, 30, METALL)
        ellipse(cx, 204, 19, 19, (18,32,58))
        ellipse(cx-6, 196, 7, 7, (255,255,255))
    for k in range(5):
        rrect(262 + k*16, 238, 10, 16, 4, METALL)
    ellipse(214, 236, 15, 10, CORAL, 190)
    ellipse(386, 236, 15, 10, CORAL, 190)
    # neon glow behind the sign board
    rrect(64, 318, 472, 134, 34, GOLD, 55)
    sign(300, 326, "NOBODY'S", "ROBOT SHOP", 452)
    # striped awning over the whole storefront
    for k in range(12):
        poly([(104+k*34,452),(138+k*34,452),(146+k*34,482),(96+k*34,482)],
             CORAL if k % 2 else (255,238,205))
    line(96, 482, 504, 482, 6, INK, 160)
    # glowing windows, tiny robots for sale
    for wx in (128, 372):
        window(wx, 496, 100, 150)
        cx = wx + 50
        line(cx, 524, cx, 542, 5, INK); ellipse(cx, 518, 9, 9, CORAL)
        rrect(cx-26, 542, 52, 44, 16, METAL)
        for ex in (cx-12, cx+12):
            ellipse(ex, 562, 8, 8, (18,32,58))
            ellipse(ex-2, 559, 3, 3, (255,255,255))
        rrect(cx-30, 590, 60, 40, 12, METALD)
        ellipse(cx, 610, 11, 11, GOLD)
        line(cx-30, 598, cx-44, 622, 9, METALD)
        line(cx+30, 598, cx+44, 622, 9, METALD)
    door(300, 500, 700, "0")
    # string lights under the awning
    for k in range(11):
        x = 118 + k*37; y = 490 + 10 * math.sin(k*1.2)
        line(x, 482, x, y, 2, INK, 180)
        ellipse(x, y+6, 7, 7, GOLD); ellipse(x, y+6, 14, 14, GOLD, 60)
    # price tags under the tiny robots
    for wx in (128, 372):
        rrect(wx+28, 634, 44, 20, 6, GOLD)
        text("5", wx+50, 638, 2.2, INK)
    # gear emblems on the brick corners
    for gx, gy in [(122, 664), (478, 664)]:
        for k in range(8):
            t = k * math.pi / 4
            line(gx, gy, gx + 20*math.cos(t), gy + 20*math.sin(t), 9, GOLD)
        ellipse(gx, gy, 15, 15, GOLD); ellipse(gx, gy, 7, 7, BRICK)
    # heart-shaped steam from the roof antenna
    for hx, hy, s in [(356, 96, 1.0), (392, 66, 0.75), (420, 42, 0.55)]:
        ellipse(hx-9*s, hy, 10*s, 10*s, CORAL, 200)
        ellipse(hx+9*s, hy, 10*s, 10*s, CORAL, 200)
        poly([(hx-17*s, hy+4*s), (hx+17*s, hy+4*s), (hx, hy+26*s)], CORAL, 200)
    planter(96, 688); planter(504, 688)
    line(516, 486, 516, 516, 4, INK)
    rrect(470, 516, 92, 40, 10, GOLD); text("OPEN", 516, 526, 3.4, INK)
    # street lamp
    line(60, 486, 60, 700, 7, INK); line(60, 486, 88, 462, 7, INK)
    ellipse(94, 458, 17, 17, GOLD); ellipse(94, 458, 30, 30, GOLD, 70)
    ellipse(60, 704, 22, 8, INK)
    # footprints of the invisible owner
    for fx, fy in [(262,772),(300,756),(338,772)]:
        ellipse(fx, fy, 10, 15, (150,160,200), 150)

def save(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        for x in range(W):
            r = g = b = 0
            for dy in range(SS):
                base = ((y*SS+dy) * W * SS + x*SS) * 3
                for dx in range(SS):
                    i = base + dx*3
                    r += px[i]; g += px[i+1]; b += px[i+2]
            n = SS * SS
            raw += bytes((r//n, g//n, b//n))
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "wb") as f: f.write(png)

if __name__ == "__main__":
    nightrobot_scene()
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    save(os.path.join(out, "entry.png"))
