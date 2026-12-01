"""Trace a flat two-tone PNG into one SVG path for src/logos.py (standard library only).

    python3 tools/trace_logo.py logo.png dark    # the dark pixels are the mark
    python3 tools/trace_logo.py logo.png light   # the light pixels are the mark

Small or soft-edged files trace better enlarged first: sips -s format png -Z 2000 in.webp --out big.png
Prints the path; the size and bounding box (for the viewBox) go to stderr."""
import struct, sys, zlib


def read_png(path):
    d = open(path, "rb").read()
    assert d[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    i, idat, pal = 8, b"", None
    while i < len(d):
        n, typ = struct.unpack(">I4s", d[i:i + 8]); body = d[i + 8:i + 8 + n]; i += 12 + n
        if typ == b"IHDR": w, h, depth, ct, _, _, inter = struct.unpack(">IIBBBBB", body)
        elif typ == b"PLTE": pal = body
        elif typ == b"IDAT": idat += body
    assert depth == 8 and inter == 0, f"only 8-bit non-interlaced PNGs (got depth {depth}, interlace {inter})"
    ch = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ct]
    raw, stride, rows, prev = zlib.decompress(idat), w * ch, [], bytearray(w * ch)
    for y in range(h):
        f = raw[y * (stride + 1)]; line = bytearray(raw[y * (stride + 1) + 1:(y + 1) * (stride + 1)])
        for x in range(stride):
            a = line[x - ch] if x >= ch else 0; b = prev[x]; c = prev[x - ch] if x >= ch else 0
            if f == 1: line[x] = (line[x] + a) & 255
            elif f == 2: line[x] = (line[x] + b) & 255
            elif f == 3: line[x] = (line[x] + (a + b) // 2) & 255
            elif f == 4:
                p = a + b - c; pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[x] = (line[x] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        rows.append(line); prev = line

    def darkest(y, x):  # the lowest channel, so a saturated color counts as dark; transparent counts as white
        px = rows[y][x * ch:(x + 1) * ch]
        if ct == 3: px = pal[px[0] * 3:px[0] * 3 + 3]
        if ct in (4, 6) and px[-1] < 128: return 255
        return min(px[:3]) if ct in (2, 3, 6) else px[0]
    return w, h, [[darkest(y, x) for x in range(w)] for y in range(h)]


def simplify(pts, eps):  # Douglas-Peucker, iterative
    keep, stack = {0, len(pts) - 1}, [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop()
        (x1, y1), (x2, y2) = pts[a], pts[b]; L = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** .5 or 1
        k, best = 0, 0
        for i in range(a + 1, b):
            dist = abs((x2 - x1) * (y1 - pts[i][1]) - (x1 - pts[i][0]) * (y2 - y1)) / L
            if dist > best: k, best = i, dist
        if best > eps: keep.add(k); stack += [(a, k), (k, b)]
    return [pts[i] for i in sorted(keep)]


def trace(path, mode, eps):
    w, h, g = read_png(path)
    on = lambda y, x: 0 <= y < h and 0 <= x < w and ((g[y][x] > 160) if mode == "light" else (g[y][x] < 128))
    nxt = {}  # pixel-edge segments around the mark, mark on the right
    for y in range(h):
        for x in range(w):
            if not on(y, x): continue
            if not on(y - 1, x): nxt.setdefault((x, y), []).append((x + 1, y))
            if not on(y, x + 1): nxt.setdefault((x + 1, y), []).append((x + 1, y + 1))
            if not on(y + 1, x): nxt.setdefault((x + 1, y + 1), []).append((x, y + 1))
            if not on(y, x - 1): nxt.setdefault((x, y + 1), []).append((x, y))
    out, xs, ys = [], [], []
    while nxt:
        start = next(iter(nxt)); loop = [start]; p = start
        while True:
            q = nxt[p].pop()
            if not nxt[p]: del nxt[p]
            if q == start: break
            loop.append(q); p = q
        if len(loop) < 12: continue  # specks
        half = len(loop) // 2
        pts = simplify(loop[:half + 1], eps)[:-1] + simplify(loop[half:] + [loop[0]], eps)[:-1]
        xs += [p[0] for p in pts]; ys += [p[1] for p in pts]
        out.append("M" + "L".join(f"{x} {y}" for x, y in pts) + "Z")
    print(f"{w}x{h} bbox {min(xs)} {min(ys)} {max(xs)} {max(ys)} loops {len(out)}", file=sys.stderr)
    return "".join(out)


if __name__ == "__main__":
    print(trace(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else .8))
