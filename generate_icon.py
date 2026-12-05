#!/usr/bin/env python3
"""Generate XP Crush's mod menu icon: an anvil that has just come down on a
diamond sword lying on a grass block, the sword's hilt and tip sticking out
from under it, and experience orbs spilling out round the anvil's foot: an
item crushed and paid back as experience.

The anvil is built from the vanilla anvil model's four boxes and drawn in the
isometric view of a Minecraft inventory block with a depth buffer, every face
a vanilla texture at three screen pixels to a texture pixel, sheared to the
view and never smoothed. The sword lies on the block top at that same scale.
The orbs are cut from the game's experience orb sheet and tinted the way the
game tints them, green to yellow, drawn smaller, as particles are. A dark rim
keeps the silhouette against the sky at 32px.

Pure stdlib PNG reader and writer (zlib + struct) so it runs without Pillow,
the same script generated art approach as the rest of the suite.
Deterministic: re-running produces identical bytes. Source pixels are read
straight out of the vanilla Minecraft jar.

Usage: python3 generate_icon.py [path/to/minecraft.jar]
"""

import glob
import math
import os
import struct
import sys
import zipfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "src/main/resources/assets/xp-crush/icon.png")

_JAR = None
def minecraft_version():
    """The version this mod targets, so the icon is cut from the same jar the
    mod is built against rather than whatever happens to be cached."""
    path = os.path.join(HERE, "gradle.properties")
    if not os.path.exists(path):
        return None
    for line in open(path):
        key, sep, value = line.partition("=")
        if sep and key.strip() == "minecraft_version":
            return value.strip()
    return None


def find_jar():
    """Loom caches the remapped Minecraft jars after a build; that is where the
    vanilla art comes from. Override with an argument or $MINECRAFT_JAR."""
    global _JAR
    if _JAR:
        return _JAR
    if len(sys.argv) > 1:
        _JAR = sys.argv[1]
        return _JAR
    if os.environ.get("MINECRAFT_JAR"):
        _JAR = os.environ["MINECRAFT_JAR"]
        return _JAR
    cache = os.path.expanduser("~/.gradle/caches/fabric-loom")
    names = ("minecraft-merged.jar", "minecraft-client.jar")
    found = []
    version = minecraft_version()
    if version:
        for name in names:
            found += glob.glob(os.path.join(cache, version, name))
    if not found:
        for name in names:
            found += glob.glob(os.path.join(cache, "*", name))
    if not found:
        sys.exit("no cached Minecraft jar found: build the mod once, "
                 "or pass a jar path as the first argument")
    _JAR = max(found, key=os.path.getmtime)
    return _JAR


def vanilla(name):
    """Read assets/minecraft/textures/<name> out of the vanilla jar."""
    with zipfile.ZipFile(find_jar()) as jar:
        return decode_png(jar.read("assets/minecraft/textures/" + name))


def decode_png(data):
    """Minimal PNG reader: no interlacing, every colour type and bit depth
    vanilla actually ships. Returns rows of RGBA tuples."""
    pos = 8
    idat = b""
    width = height = depth = ctype = None
    palette = trns = None
    while pos < len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        tag = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + length]
        pos += 12 + length
        if tag == b"IHDR":
            width, height, depth, ctype, _, _, interlace = struct.unpack(">IIBBBBB", body)
            assert interlace == 0, "interlaced PNG not supported"
        elif tag == b"PLTE":
            palette = body
        elif tag == b"tRNS":
            trns = body
        elif tag == b"IDAT":
            idat += body
        elif tag == b"IEND":
            break

    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ctype]
    stride = (width * channels * depth + 7) // 8
    step = max(1, (channels * depth) // 8)
    raw = zlib.decompress(idat)
    out = bytearray(stride * height)
    prev = bytearray(stride)
    p = 0
    for y in range(height):
        filt = raw[p]
        p += 1
        line = bytearray(raw[p:p + stride])
        p += stride
        if filt == 1:
            for i in range(step, stride):
                line[i] = (line[i] + line[i - step]) & 0xFF
        elif filt == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif filt == 3:
            for i in range(stride):
                a = line[i - step] if i >= step else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 0xFF
        elif filt == 4:
            for i in range(stride):
                a = line[i - step] if i >= step else 0
                b = prev[i]
                c = prev[i - step] if i >= step else 0
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 0xFF
        out[y * stride:(y + 1) * stride] = line
        prev = line

    pixels = []
    if depth < 8:
        per = 8 // depth
        mask = (1 << depth) - 1
        for y in range(height):
            base = y * stride
            row = []
            for x in range(width):
                i = x * channels
                value = (out[base + i // per] >> (8 - depth * (i % per + 1))) & mask
                if ctype == 3:
                    r, g, b = palette[value * 3:value * 3 + 3]
                    a = trns[value] if trns and value < len(trns) else 255
                    row.append((r, g, b, a))
                else:
                    v = value * 255 // mask
                    row.append((v, v, v, 255))
            pixels.append(row)
        return pixels

    for y in range(height):
        base = y * stride
        row = []
        for x in range(width):
            i = base + x * channels
            if ctype == 6:
                row.append(tuple(out[i:i + 4]))
            elif ctype == 2:
                row.append((out[i], out[i + 1], out[i + 2], 255))
            elif ctype == 4:
                row.append((out[i], out[i], out[i], out[i + 1]))
            elif ctype == 0:
                row.append((out[i], out[i], out[i], 255))
            else:
                r, g, b = palette[out[i] * 3:out[i] * 3 + 3]
                a = trns[out[i]] if trns and out[i] < len(trns) else 255
                row.append((r, g, b, a))
        pixels.append(row)
    return pixels


def write_png(path, pixels):
    """pixels: rows of RGBA tuples."""
    height = len(pixels)
    width = len(pixels[0])
    raw = b"".join(b"\x00" + b"".join(bytes(px) for px in row) for row in pixels)

    def chunk(tag, body):
        c = tag + body
        return struct.pack(">I", len(body)) + c + struct.pack(">I", zlib.crc32(c))

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    print("wrote %s (%dx%d)" % (path, width, height))


def shade(px, f):
    return (min(255, int(px[0] * f)), min(255, int(px[1] * f)),
            min(255, int(px[2] * f)), px[3])


def tint(px, c):
    return (px[0] * c[0] // 255, px[1] * c[1] // 255, px[2] * c[2] // 255, px[3])


SIZE = 128
TOP, LEFT, RIGHT = 1.0, 0.8, 0.6


class Iso:
    """The isometric view of a Minecraft inventory block: x runs down to the
    right, z down to the left, y up. One world unit is one texture pixel and
    is drawn `s` screen pixels wide, so every texture lands at a whole-number
    scale, sheared to the view and never resampled. A depth buffer sorts
    what hides what (bigger x + y + z is nearer)."""

    def __init__(self, s, ox, oy, ground):
        self.s, self.ox, self.oy = s, ox, oy
        self.px = [[ground] * SIZE for _ in range(SIZE)]
        self.depth = [[None] * SIZE for _ in range(SIZE)]

    def put(self, sx, sy, d, c):
        if 0 <= sx < SIZE and 0 <= sy < SIZE and c[3] > 0:
            if self.depth[sy][sx] is None or d >= self.depth[sy][sx]:
                self.depth[sy][sx] = d
                self.px[sy][sx] = c

    def project(self, x, y, z):
        return ((x - z) * self.s + self.ox, ((x + z) / 2 - y) * self.s + self.oy)

    def span(self, pts):
        xs, ys = zip(*(self.project(*p) for p in pts))
        return (range(int(min(ys)) - 1, int(max(ys)) + 2),
                range(int(min(xs)) - 1, int(max(xs)) + 2))

    def box(self, x0, y0, z0, w, h, d, left, right=None, top=None, light=None):
        """A solid box w along x, h up, d along z. Textures are laid by world
        position, the way the game lines a block's faces up with the grid.
        left faces +z, right faces +x."""
        right = right or left
        top = top or left
        lt, ll, lr = light or (TOP, LEFT, RIGHT)
        x1, y1, z1 = x0 + w, y0 + h, z0 + d
        rows, cols = self.span([(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)])
        for sy in rows:
            for sx in cols:
                X = (sx + 0.5 - self.ox) / self.s
                Y = (sy + 0.5 - self.oy) / self.s
                s2 = 2 * (Y + y1)
                x, z = (s2 + X) / 2, (s2 - X) / 2
                if x0 <= x < x1 and z0 <= z < z1:
                    self.put(sx, sy, x + y1 + z, shade(top(x, z, "top"), lt))
                    continue
                z = x1 - X
                y = (x1 + z) / 2 - Y
                if z0 <= z < z1 and y0 <= y < y1:
                    self.put(sx, sy, x1 + y + z, shade(right(-z, -y, "right"), lr))
                    continue
                x = X + z1
                y = (x + z1) / 2 - Y
                if x0 <= x < x1 and y0 <= y < y1:
                    self.put(sx, sy, x + y + z1, shade(left(x, -y, "left"), ll))

    def flat(self, sprite, x0, y, z0, k=1.0, turn=0, thick=1, light=TOP):
        """An item lying face up on the plane at height y, its pixels k world
        units square, extruded `thick` units like a held item: the lower
        layers darker, so it has an edge."""
        n = len(sprite)
        size = n * k
        for layer in range(thick, -1, -1):
            yy = y + layer * k * 0.5 if thick else y
            f = light if layer == thick else light * 0.7
            rows, cols = self.span([(x0, yy, z0), (x0 + size, yy, z0), (x0, yy, z0 + size), (x0 + size, yy, z0 + size)])
            for sy in rows:
                for sx in cols:
                    X = (sx + 0.5 - self.ox) / self.s
                    Y = (sy + 0.5 - self.oy) / self.s
                    s2 = 2 * (Y + yy)
                    x, z = (s2 + X) / 2, (s2 - X) / 2
                    if not (x0 <= x < x0 + size and z0 <= z < z0 + size):
                        continue
                    u, v = int((x - x0) / k), int((z - z0) / k)
                    for _ in range(turn):
                        u, v = n - 1 - v, u
                    c = sprite[v][u]
                    if c[3] > 128:
                        self.put(sx, sy, x + yy + z + 0.01 * layer, shade(c, f))

    def stand(self, sprite, x, y, z, k=1.0, depth_bias=0.0):
        """An item standing upright on the point (x, y, z), facing the viewer,
        its pixels k world units tall: drawn in screen space."""
        n = len(sprite)
        px = self.s * k
        bx, by = self.project(x, y, z)
        d = x + y + z + depth_bias
        w = n * px
        for v in range(n):
            for u in range(n):
                c = sprite[v][u]
                if c[3] <= 128:
                    continue
                for yy in range(int(by - (n - v) * px), int(by - (n - v - 1) * px)):
                    for xx in range(int(bx - w / 2 + u * px), int(bx - w / 2 + (u + 1) * px)):
                        self.put(xx, yy, d, c)

    def rimmed(self, rim):
        out = [row[:] for row in self.px]
        for y in range(SIZE):
            for x in range(SIZE):
                if self.depth[y][x] is not None:
                    continue
                if any(0 <= y + dy < SIZE and 0 <= x + dx < SIZE
                       and self.depth[y + dy][x + dx] is not None
                       for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                    out[y][x] = rim
        return out


def tex(t):
    """A sampler that tiles a 16px texture by world position."""
    n = len(t)
    return lambda a, b, face: t[math.floor(b) % n][math.floor(a) % n]


def sprite_at(c, sprite, cx, cy, px, d=1e9):
    """A sprite centred on screen point (cx, cy), px screen pixels to its
    pixel, over everything (particles in the air)."""
    n = len(sprite)
    x0, y0 = cx - n * px // 2, cy - n * px // 2
    for v in range(n):
        for u in range(n):
            col = sprite[v][u]
            if col[3] > 128:
                for yy in range(y0 + v * px, y0 + (v + 1) * px):
                    for xx in range(x0 + u * px, x0 + (u + 1) * px):
                        c.put(xx, yy, d, col)


SKY = (0x8E, 0xB4, 0xEC, 0xFF)
RIM = (0x14, 0x14, 0x18, 0xFF)
GRASS = (0x91, 0xBD, 0x59)
LIME = (0xA0, 0xFF, 0x20)
GOLD = (0xE8, 0xFF, 0x20)

# Orbs spilling out round the anvil's foot: screen x, y, which orb on the
# sheet (0 smallest), tint.
ORBS = [(20, 106, 7, GOLD), (108, 104, 6, LIME), (12, 78, 3, LIME),
        (118, 80, 2, GOLD), (18, 54, 0, GOLD)]


def orb(sheet, i, colour):
    """One frame of the 4x4 experience orb sheet, tinted."""
    cx, cy = (i % 4) * 16, (i // 4) * 16
    return [[tint(sheet[cy + y][cx + x], colour) for x in range(16)] for y in range(16)]


def anvil(c, side, top):
    """The anvil model's boxes: foot, step, waist and face."""
    c.box(2, 0, 2, 12, 4, 12, side)
    c.box(4, 4, 3, 8, 1, 10, side)
    c.box(6, 5, 4, 4, 5, 8, side)
    c.box(3, 10, 0, 10, 6, 16, side, side, top)


def build_icon():
    c = Iso(3, 64, 62, SKY)
    grass_top = [[tint(p, GRASS) for p in row] for row in vanilla("block/grass_block_top.png")]
    grass_side = tex(vanilla("block/grass_block_side.png"))
    c.box(0, -16, 0, 16, 16, 16, grass_side, grass_side, tex(grass_top))
    c.flat(vanilla("item/diamond_sword.png"), 3, 0, 3)
    anvil(c, tex(vanilla("block/anvil.png")), tex(vanilla("block/anvil_top.png")))
    sheet = vanilla("entity/experience/experience_orb.png")
    for x, y, i, colour in ORBS:
        sprite_at(c, orb(sheet, i, colour), x, y, 2)
    return c.rimmed(RIM)


if __name__ == "__main__":
    write_png(OUT, build_icon())
