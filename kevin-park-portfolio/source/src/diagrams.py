"""Original diagrams drawn for the site.

Colors come from CSS classes; gradients come from one shared <defs> block
(defs_svg) placed once per document so ids never collide."""

import math
from html import escape


def _f(v):
    return f"{v:.1f}"


# ---------------------------------------------------------------------------
# Converging lines: many product details gathered into one line.
# ---------------------------------------------------------------------------
def lines_svg(n=16, w=480, h=300, cx=300):
    cy = h / 2
    paths = []
    for i in range(n):
        y0 = 18 + i * ((h - 36) / (n - 1))
        paths.append(
            f'<path d="M0 {_f(y0)}C{_f(w * 0.25)} {_f(y0)} {_f(w * 0.46)} {_f(cy + (y0 - cy) * 0.16)} {cx} {_f(cy)}"/>'
        )
    return (
        f'<svg class="lines" viewBox="0 0 {w} {h}" aria-hidden="true" focusable="false">'
        f'<g class="lines__thin">{"".join(paths)}</g>'
        f'<path class="lines__main" d="M{cx} {_f(cy)}H{w}"/>'
        f'<circle class="lines__node" cx="{cx}" cy="{_f(cy)}" r="5"/>'
        "</svg>"
    )


# ---------------------------------------------------------------------------
# Money Layer: a boundary that blocks value, then a layer value can cross.
# ---------------------------------------------------------------------------
def _arrowhead(x, y, size=8):
    return f'<path class="dg-head" d="M{_f(x)} {_f(y)}l{_f(-size)} {_f(-size * 0.62)}v{_f(size * 1.24)}z"/>'


def _tokens():
    return (
        '<g class="dg-tokens">'
        '<circle cx="78" cy="118" r="11"/><circle cx="118" cy="186" r="11"/>'
        '<circle cx="70" cy="252" r="11"/>'
        '<rect x="150" y="106" width="20" height="20" rx="3" transform="rotate(45 160 116)"/>'
        '<rect x="160" y="232" width="20" height="20" rx="3" transform="rotate(45 170 242)"/>'
        "</g>"
    )


def _accounts():
    return (
        '<g class="dg-accounts">'
        '<rect x="404" y="98" width="70" height="42" rx="8"/>'
        '<rect x="404" y="166" width="70" height="42" rx="8"/>'
        '<rect x="404" y="234" width="70" height="42" rx="8"/>'
        '<path d="M404 111h70M404 179h70M404 247h70"/>'
        "</g>"
    )


def money_layer_state(state, labels):
    game, fin, zbd = (escape(labels[k]) for k in ("game", "fin", "zbd"))
    parts = [
        f'<text class="dg-label" x="30" y="44">{game}</text>',
        f'<text class="dg-label" x="530" y="44" text-anchor="end">{fin}</text>',
        _tokens(),
        _accounts(),
    ]
    ys = (118, 186, 252)
    if state == "wall":
        parts.append('<rect class="dg-wall" x="264" y="70" width="32" height="228" rx="10"/>')
        for y, sx in zip(ys, (92, 132, 84)):
            parts.append(f'<path class="dg-flow dg-flow--blocked" d="M{sx} {y}H250"/>')
            parts.append(f'<path class="dg-stop" d="M255 {y - 10}v20"/>')
    else:
        parts.append(
            '<g class="dg-layer">'
            '<rect x="264" y="70" width="32" height="30" rx="8"/>'
            '<rect x="264" y="138" width="32" height="30" rx="8"/>'
            '<rect x="264" y="206" width="32" height="30" rx="8"/>'
            '<rect x="264" y="268" width="32" height="30" rx="8"/>'
            "</g>"
        )
        parts.append(f'<text class="dg-label dg-label--layer" x="280" y="336" text-anchor="middle">{zbd}</text>')
        for y, sx in ((118, 92), (186, 132), (252, 84)):
            gy = {118: 119, 186: 187, 252: 252}[y]
            parts.append(f'<path class="dg-flow dg-flow--open" d="M{sx} {y}C200 {y} 230 {gy} 280 {gy}S360 {y} 394 {y}"/>')
            parts.append(_arrowhead(400, y))
    return "".join(parts)


def money_layer_pair(labels):
    a = money_layer_state("wall", labels)
    b = money_layer_state("layer", labels)
    return (
        f'<div class="dg-pair" role="img" aria-label="{escape(labels["pair_alt"])}">'
        f'<div class="dg-state"><svg viewBox="0 0 560 350" aria-hidden="true" focusable="false">{a}</svg>'
        f'<p class="dg-state__cap"><span class="dot dot--stop"></span>{escape(labels["state_a"])}</p></div>'
        f'<div class="dg-state"><svg viewBox="0 0 560 350" aria-hidden="true" focusable="false">{b}</svg>'
        f'<p class="dg-state__cap"><span class="dot dot--go"></span>{escape(labels["state_b"])}</p></div>'
        "</div>"
    )


# ---------------------------------------------------------------------------
# Money Lifecycle: three stages on a loop.
# ---------------------------------------------------------------------------
def lifecycle_svg(aria):
    return f'<svg class="dg-lc" viewBox="-30 0 580 360" role="img" aria-label="{escape(aria)}">' + _lifecycle_parts() + "</svg>"


def _lifecycle_parts():
    cx, cy, r = 260, 176, 118
    stages = [(-90, "Money In"), (30, "Money Through"), (150, "Money Out")]
    gap = 16
    parts = [f'<circle class="dg-ring" cx="{cx}" cy="{cy}" r="{r - 36}"/>']
    for idx, (ang, _) in enumerate(stages):
        nxt = stages[(idx + 1) % 3][0]
        if nxt <= ang:
            nxt += 360
        a0, a1 = math.radians(ang + gap), math.radians(nxt - gap)
        x0, y0 = cx + r * math.cos(a0), cy + r * math.sin(a0)
        x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
        parts.append(f'<path class="dg-arc" d="M{_f(x0)} {_f(y0)}A{r} {r} 0 0 1 {_f(x1)} {_f(y1)}"/>')
        tx, ty = -math.sin(a1), math.cos(a1)
        nx, ny = -ty, tx
        s = 10
        p1 = (x1 + tx * 2, y1 + ty * 2)
        p2 = (x1 - tx * s + nx * s * 0.6, y1 - ty * s + ny * s * 0.6)
        p3 = (x1 - tx * s - nx * s * 0.6, y1 - ty * s - ny * s * 0.6)
        parts.append(f'<path class="dg-head dg-head--arc" d="M{_f(p1[0])} {_f(p1[1])}L{_f(p2[0])} {_f(p2[1])}L{_f(p3[0])} {_f(p3[1])}z"/>')
    for ang, name in stages:
        a = math.radians(ang)
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        parts.append(f'<circle class="dg-node" cx="{_f(x)}" cy="{_f(y)}" r="8"/>')
        lx, ly = cx + (r + 26) * math.cos(a), cy + (r + 26) * math.sin(a)
        anchor = "middle"
        if ang == 30:
            anchor, lx, ly = "start", lx - 6, ly + 16
        elif ang == 150:
            anchor, lx, ly = "end", lx + 6, ly + 16
        else:
            ly -= 4
        parts.append(f'<text class="dg-label dg-label--stage" x="{_f(lx)}" y="{_f(ly)}" text-anchor="{anchor}">{name}</text>')
    return "".join(parts)


# ---------------------------------------------------------------------------
# Money Lifecycle: STEP columns crossed by one reward's path.
# ---------------------------------------------------------------------------
def step_svg(names, aria):
    parts = []
    xs = (20, 150, 280, 410)
    for x, name in zip(xs, names):
        hot = name == "Earn"
        parts.append(f'<rect class="dg-col{" dg-col--hot" if hot else ""}" x="{x}" y="40" width="120" height="270" rx="18"/>')
        parts.append(f'<text class="dg-label dg-label--col" x="{x + 60}" y="80" text-anchor="middle">{escape(name)}</text>')
    path = "M340 196C312 128 150 112 92 168S150 272 214 252S372 286 470 214"
    parts.append(f'<path class="dg-flow dg-flow--open dg-flow--path" d="{path}"/>')
    parts.append(_arrowhead_at(470, 214, -36))
    for x, y in ((92, 168), (214, 252)):
        parts.append(f'<circle class="dg-stopdot" cx="{x}" cy="{y}" r="6"/>')
    parts.append('<circle class="dg-origin" cx="340" cy="196" r="10"/>')
    return (
        f'<svg class="dg-step" viewBox="0 0 550 330" role="img" aria-label="{escape(aria)}">'
        + "".join(parts) + "</svg>"
    )


def _arrowhead_at(x, y, deg, size=11):
    a = math.radians(deg)
    tx, ty = math.cos(a), math.sin(a)
    nx, ny = -ty, tx
    p1 = (x + tx * 3, y + ty * 3)
    p2 = (x - tx * size + nx * size * 0.62, y - ty * size + ny * size * 0.62)
    p3 = (x - tx * size - nx * size * 0.62, y - ty * size - ny * size * 0.62)
    return f'<path class="dg-head" d="M{_f(p1[0])} {_f(p1[1])}L{_f(p2[0])} {_f(p2[1])}L{_f(p3[0])} {_f(p3[1])}z"/>'


# ---------------------------------------------------------------------------
# Money Lifecycle: a straight line that ends, then the loop.
# ---------------------------------------------------------------------------
def _line_parts():
    stages = ((70, "Money In"), (280, "Money Through"), (470, "Money Out"))
    parts = ['<path class="dg-arc dg-arc--line" d="M70 176H448"/>']
    for (x0, _), (x1, _) in zip(stages, stages[1:]):
        parts.append(_arrowhead_at(x1 - 16, 176, 0, 10).replace('class="dg-head"', 'class="dg-head dg-head--arc"'))
    parts.append('<path class="dg-stop" d="M520 150v52"/>')
    parts.append('<path class="dg-flow dg-flow--blocked" d="M478 176H508"/>')
    for x, name in stages:
        parts.append(f'<circle class="dg-node" cx="{x}" cy="176" r="8"/>')
        parts.append(f'<text class="dg-label dg-label--stage" x="{x}" y="226" text-anchor="middle">{name}</text>')
    return "".join(parts)


def loop_pair(labels):
    return (
        f'<div class="dg-pair" role="img" aria-label="{escape(labels["loop_alt"])}">'
        f'<div class="dg-state"><svg viewBox="-30 0 580 360" aria-hidden="true" focusable="false">{_line_parts()}</svg>'
        f'<p class="dg-state__cap"><span class="dot dot--stop"></span>{escape(labels["line_cap"])}</p></div>'
        f'<div class="dg-state"><svg viewBox="-30 0 580 360" aria-hidden="true" focusable="false">{_lifecycle_parts()}</svg>'
        f'<p class="dg-state__cap"><span class="dot dot--go"></span>{escape(labels["loop_cap"])}</p></div>'
        "</div>"
    )


# Kevin's mark, traced from his artwork into a 512 x 487 box. One path, evenodd, no background.
MARK_VIEWBOX = "0 0 512 487"
MARK = "M422.9 0.2C424.8 -0 426.7 -0.1 428.6 0C432.9 0.3 437.2 0.6 441.5 1.4C445.9 2.1 450.3 3.1 454.6 4.6C460.3 6.7 466 9.2 471.3 12.2C475.5 14.5 479.3 17.5 483 20.6C486.5 23.6 489.6 26.9 492.5 30.4C494.7 32.9 496.5 35.6 498.3 38.4C499.8 40.7 501.1 43 502.3 45.4C503.7 48 505.1 50.7 506.3 53.5C507.4 56.4 508.5 59.4 509.2 62.4C510.4 67.5 511.6 72.7 512 78C512.5 83.5 512.2 89.1 511.9 94.6C511.7 97.4 511.1 100.1 510.4 102.8C509.6 106.5 508.8 110.2 507.4 113.7C505.3 119 502.8 124.3 499.9 129.2C497.5 133.4 494.6 137.2 491.4 140.8C488 144.7 484.3 148.3 480.3 151.5C476.3 154.7 471.9 157.5 467.5 160.1C464.6 161.7 461.5 162.9 458.5 164.1C455.4 165.3 452.3 166.5 449.1 167.3C445.3 168.3 441.5 169.1 437.6 169.7C436 169.9 434.4 169.8 432.7 169.8C427.9 169.8 423 170.2 418.2 169.7C413.2 169.1 408.2 167.9 403.4 166.5C400 165.6 396.8 164.2 393.6 162.9C390.9 161.7 388.3 160.5 385.8 158.9C381.6 156.3 377.4 153.7 373.7 150.5C369.3 146.7 365.3 142.6 361.7 138.1C358.5 134.1 355.8 129.7 353.2 125.3C351.6 122.6 350.4 119.6 349.2 116.7C348.1 113.8 347 110.9 346.3 107.9C345.1 102.7 343.9 97.5 343.4 92.3C343 87.1 342.9 81.9 343.5 76.8C344.2 70.9 345.8 65.1 347.4 59.3C348.1 56.4 349.2 53.7 350.4 51C351.6 48.3 352.9 45.7 354.4 43.2C356 40.4 357.7 37.6 359.6 35C361.4 32.4 363.3 29.9 365.6 27.6C369.4 23.8 373.2 20.1 377.6 16.9C382 13.7 386.9 11.1 391.7 8.5C393.7 7.4 395.8 6.6 397.9 5.8C401.5 4.5 405 3.3 408.7 2.4C413.4 1.4 418.1 0.8 422.9 0.2ZM405.1 1.7C399 2.4 392.9 3 386.8 4C379.3 5.1 371.8 6.4 364.3 7.9C358.8 9 353.3 10.2 347.9 11.6C339.5 13.9 330.9 16.2 322.6 19C313 22.3 303.4 25.8 294.1 29.9C286 33.6 278.2 37.9 270.4 42.3C266.3 44.7 262.4 47.3 258.6 50.2C254.4 53.2 250.4 56.5 246.6 60C244.4 61.9 242.4 63.9 240.5 66.1C237.7 69.5 234.9 73.1 232.5 76.9C230.8 79.4 229.5 82.2 228.4 85C227.2 88.1 225.9 91.3 225.5 94.6C224.9 99.7 225 104.9 225.4 110C225.6 112.4 226.5 114.7 227.3 117C228 119.2 228.8 121.5 230 123.5C232.1 127.3 234.6 130.8 237.2 134.3C238.5 135.9 240 137.4 241.5 138.8C244.1 141.2 246.7 143.4 249.5 145.5C253.3 148.4 257.2 151.3 261.3 153.8C267.5 157.4 273.8 160.7 280.3 163.8C286.3 166.7 292.5 169.4 298.9 171.6C324.5 180.9 350.5 189 376.1 198.3C386.3 202.1 396.2 206.3 405.9 210.9C412.4 213.9 418.6 217.4 424.8 221C428.7 223.3 432.6 225.7 436.3 228.3C439.7 230.6 443.1 233 446.3 235.6C450 238.6 453.7 241.8 457.1 245.3C460.3 248.5 463.3 252 466 255.6C468.3 258.5 470.2 261.6 472.1 264.7C473.5 267 474.8 269.3 475.9 271.8C477.7 276 479.6 280.3 480.9 284.8C482.4 289.6 483.6 294.5 484.2 299.5C484.8 304.2 484.7 308.9 484.7 313.7C484.7 317 484.6 320.3 484.2 323.6C483.9 326.5 483.4 329.4 482.7 332.2C481.5 337 480.3 341.8 478.5 346.4C476.8 350.9 474.5 355.2 472.2 359.4C470.3 362.9 468.3 366.3 466 369.6C462.9 374 459.6 378.3 456.2 382.4C453.3 385.8 450.3 389.1 447 392.1C441.2 397.6 435.2 403 428.9 407.9C423.2 412.4 417.2 416.4 411.1 420.3C404.5 424.5 397.7 428.3 390.9 432C383.4 435.9 375.8 439.6 368.1 443.2C362.1 445.9 355.9 448.4 349.8 450.8C342.9 453.5 336.1 456.1 329.2 458.3C317.3 462.1 305.3 465.7 293.2 468.9C286.3 470.8 279.2 472.4 272.2 473.9C262.9 475.8 253.7 477.6 244.3 479.2C235.4 480.6 226.5 481.9 217.5 482.9C206.5 484.1 195.5 485 184.5 485.6C178.2 485.9 171.9 485.4 165.6 485.6C161.6 485.7 157.5 486.4 153.5 486.4C148.2 486.5 142.9 486.1 137.5 486C138.4 485.4 139.3 484.6 140.2 484.1C156.2 476.2 172.4 468.9 188.2 460.7C198.9 455.3 209.4 449.4 219.8 443.3C232.2 436 244.5 428.4 256.4 420.4C265.5 414.3 274.1 407.7 282.7 400.9C288.7 396.1 294.4 390.9 300.1 385.7C303.7 382.4 307.3 379.1 310.6 375.6C315.6 370.1 320.4 364.4 324.9 358.5C327.3 355.4 329.3 352.1 331.2 348.8C333.1 345.6 334.9 342.3 336.3 338.8C337.6 335.6 338.6 332.3 339.4 328.9C340.2 325.9 340.6 322.7 340.9 319.5C341 318.2 340.9 316.8 340.7 315.5C340.3 312.9 339.9 310.2 338.9 307.7C337.6 304.5 336 301.3 333.9 298.4C331.5 295.2 328.6 292.3 325.5 289.7C321.8 286.6 317.7 284 313.7 281.4C311.5 280 309.2 278.7 306.9 277.7C303.8 276.2 300.6 274.9 297.3 273.8C275.4 266.3 253.3 259.6 231.5 252C222.8 249 214.2 245.6 205.8 242.1C201 240.1 196.3 237.9 191.7 235.6C187.8 233.6 183.8 231.5 180.1 229.1C174.9 225.8 169.9 222.1 165 218.3C162.7 216.6 160.6 214.6 158.6 212.5C156.2 210 153.7 207.6 151.7 204.8C148.5 200.4 145.5 195.9 143.1 191.1C141.1 187.3 139.8 183.1 138.5 178.9C137.4 175.2 136.3 171.5 136 167.6C135.5 161.8 135.5 155.9 135.9 150.1C136 146.7 136.7 143.3 137.5 140C138.6 135.3 140 130.7 141.7 126.2C143.1 122.3 144.9 118.6 146.8 114.9C148.7 111.2 150.9 107.6 153.2 104.2C156 100.1 159 96.2 162.1 92.4C164.7 89.2 167.4 86.1 170.4 83.2C175.2 78.6 180.1 74.1 185.2 69.9C190 65.9 195.1 62.2 200.3 58.5C204 55.9 207.9 53.6 211.8 51.2C214.7 49.4 217.5 47.6 220.5 46.1C228.1 42.2 235.8 38.3 243.6 34.8C249.8 32 256.1 29.5 262.4 27.2C269.4 24.6 276.6 22.2 283.8 20C289.5 18.2 295.2 16.5 301 15.1C307.9 13.4 314.7 11.8 321.6 10.5C332 8.5 342.3 6.7 352.8 5.1C359.3 4.1 365.9 3.2 372.5 2.6C381.2 1.8 390 1.1 398.8 0.8C400.9 0.8 403 1.4 405.1 1.7ZM361.9 19.3C354.5 24 347.1 28.4 339.9 33.4C336.1 35.9 332.5 38.8 329 41.7C325.5 44.6 322 47.6 318.8 50.8C315.2 54.4 311.8 58.1 308.6 62C305.7 65.3 303 68.8 300.5 72.4C298.2 75.9 296 79.4 294 83.1C292.1 86.9 290.4 90.8 288.9 94.7C287.6 97.9 286.6 101.3 285.8 104.7C285.2 107.3 284.8 110 284.6 112.6C284.3 115.5 284.1 118.3 284.3 121.2C284.5 124.3 285 127.5 285.8 130.6C286.6 133.8 287.7 136.9 289.1 139.9C290.5 142.9 292.2 145.6 294.1 148.3C295.9 151 297.9 153.7 300.2 156C302.7 158.6 305.7 160.6 308.2 163.1C308.7 163.5 308.8 164.2 309 164.8C303.6 162 298 159.5 292.7 156.4C288.1 153.7 283.6 150.7 279.4 147.5C276.2 145.1 273.2 142.5 270.4 139.7C267.7 136.8 265 133.8 262.8 130.6C260.7 127.6 258.8 124.5 257.4 121.3C256 118 255 114.5 254.2 111C253.8 109.1 253.7 107.2 253.7 105.3C253.7 101.9 253.7 98.6 254.2 95.3C254.6 92.8 255.3 90.4 256.2 88.1C257.3 85.2 258.4 82.3 260 79.7C262.5 75.7 265.1 71.8 268.2 68.2C271.6 64.2 275.4 60.5 279.3 57.1C282.8 54.1 286.6 51.5 290.4 48.9C293.9 46.6 297.4 44.3 301 42.3C307.8 38.7 314.5 35.1 321.5 32.2C330.5 28.4 339.8 25.4 348.9 22.3C352.4 21.1 355.8 20 359.3 19.2C360.1 19 361 19.3 361.9 19.3ZM328.3 306.9C269.1 357 210 407.2 150.7 457.2C139.1 466.9 127.4 476.4 115.7 486L0 486C0.5 485.1 0.8 484 1.5 483.3C5.9 478.6 10.5 474.2 15.2 469.7C47.1 439.5 78.3 408.7 111.1 379.4C113.6 377.2 117.2 376.9 120.4 375.8C157.8 363.1 195.3 350.6 232.8 338C263.8 327.7 294.9 317.3 326 307.1C326.8 306.9 327.6 307 328.3 306.9Z"

FAVICON = (
    # Standalone file, so it carries its own paint: the dark-theme pearl, scaled for a 64-unit box.
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><defs>'
    '<linearGradient id="g" x1="1" y1="0" x2="0" y2="1"><stop offset=".15" stop-color="#fff"/><stop offset="1" stop-color="#D5E0FF"/></linearGradient>'
    '<filter id="n" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">'
    '<feTurbulence type="fractalNoise" baseFrequency=".04 .08" numOctaves="2" seed="11"/><feColorMatrix values=".8 0 0 0 .6 0 .8 0 0 .6 0 0 .8 0 .62 0 0 0 0 1" result="p"/><feBlend in="SourceGraphic" in2="p" mode="multiply"/><feComposite in2="SourceGraphic" operator="in" result="s"/><feTurbulence type="fractalNoise" baseFrequency=".8" numOctaves="1" seed="3"/><feColorMatrix values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 .6 0 0 0 -.26" result="g"/><feComposite in="s" in2="g" operator="out"/>'
    "</filter></defs>"
    '<rect width="64" height="64" rx="16" fill="#0B0D14"/>'
    f'<g filter="url(#n)"><path transform="translate(12 13.1) scale(.0781)" fill="url(#g)" fill-rule="evenodd" d="{MARK}"/></g>'
    "</svg>"
)
