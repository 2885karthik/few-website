"""Hand-built SVG illustrations. Colours come from CSS classes so each
project's colour family (.fam-*) tints its own artwork:
  f-bg f-soft f-acc f-ink f-paper   -> fill
  s-acc s-ink s-line                -> stroke (with .nf for no fill)
Groups with class pl1/pl2/pl3 drift at different rates on pointer move,
which gives the cards their parallax depth."""

import math


def _svg(vb, body, cls="art", label=None):
    aria = f'role="img" aria-label="{label}"' if label else 'aria-hidden="true"'
    return f'<svg class="{cls}" viewBox="{vb}" {aria} focusable="false">{body}</svg>'


def _t(x, y, s, size=10, cls="f-ink", anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" font-size="{size}" class="mono {cls}" '
            f'text-anchor="{anchor}" {extra}>{s}</text>')


GRID = ('<g class="pl1 grid-dots">' +
        "".join(f'<circle cx="{x}" cy="{y}" r="0.9"/>'
                for x in range(20, 400, 20) for y in range(20, 260, 20)) + "</g>")


# ------------------------------------------------------------------ flagship

def arm():
    ang1 = -28
    sx, sy = 104, 176
    l1 = 124
    ex = sx + l1 * math.cos(math.radians(ang1))
    ey = sy + l1 * math.sin(math.radians(ang1))
    ang2 = 16
    l2 = 100
    wx = ex + l2 * math.cos(math.radians(ang2))
    wy = ey + l2 * math.sin(math.radians(ang2))
    b = GRID
    b += '<g class="pl1">'
    b += '<rect x="44" y="204" width="128" height="22" rx="2" class="f-soft s-ink" stroke-width="1.2"/>'
    b += '<line x1="30" y1="226" x2="370" y2="226" class="s-line"/>'
    b += _t(52, 219, "AXON SBC · PYTHON", 8)
    b += "</g>"
    b += '<g class="pl2">'
    b += (f'<g transform="rotate({ang1} {sx} {sy})"><rect x="{sx}" y="{sy-13}" width="{l1}" height="26" rx="3" '
          f'class="f-bg s-ink" stroke-width="1.2"/>'
          f'<line x1="{sx+30}" y1="{sy}" x2="{sx+l1-28}" y2="{sy}" class="s-acc" stroke-dasharray="3 4"/></g>')
    b += (f'<g transform="rotate({ang2} {ex:.1f} {ey:.1f})"><rect x="{ex:.1f}" y="{ey-10:.1f}" width="{l2}" height="20" rx="3" '
          f'class="f-bg s-ink" stroke-width="1.2"/></g>')
    # gripper
    b += (f'<g transform="rotate({ang2} {wx:.1f} {wy:.1f})" class="s-ink nf" stroke-width="2.2" stroke-linecap="round">'
          f'<path d="M{wx+10:.1f} {wy-6:.1f} l20 -8 l10 6"/><path d="M{wx+10:.1f} {wy+6:.1f} l20 8 l10 -6"/></g>')
    for (cx, cy, r, lab) in ((sx, sy, 30, "RS04"), (ex, ey, 22, "RS02"), (wx, wy, 13, "")):
        b += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" class="f-paper s-ink" stroke-width="1.2"/>'
        b += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r*0.42:.1f}" class="f-acc"/>'
        b += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r*0.72:.1f}" class="s-line nf" stroke-dasharray="2 3"/>'
    b += "</g>"
    # CAN daisy chain
    b += '<g class="pl3">'
    b += (f'<path class="s-acc nf sig" stroke-width="1.6" d="M150 204 C 150 190, {sx+20} {sy+24}, {sx} {sy+30} '
          f'M{sx+22} {sy-20} Q {(sx+ex)/2+10:.0f} {ey-30:.0f} {ex:.1f} {ey-22:.1f} '
          f'M{ex+18:.1f} {ey-12:.1f} Q {(ex+wx)/2:.0f} {ey-24:.0f} {wx:.1f} {wy-13:.1f}"/>')
    b += f'<line x1="{sx}" y1="{sy-30}" x2="{sx-34}" y2="{sy-70}" class="s-ink" stroke-width=".8"/>'
    b += _t(sx - 40, sy - 76, "RS04 · SHOULDER", 9, anchor="middle")
    b += f'<line x1="{ex:.1f}" y1="{ey-22:.1f}" x2="{ex:.1f}" y2="{ey-62:.1f}" class="s-ink" stroke-width=".8"/>'
    b += _t(ex, ey - 68, "RS02 · DAISY-CHAINED", 9, anchor="middle")
    b += _t(wx + 4, wy + 44, "48→12 V · GRIPPER", 9, anchor="middle")
    b += _t(206, 214, "CAN", 9, "f-acc")
    b += "</g>"
    return _svg("0 0 400 260", b)


def die():
    def iso(tx, ty, inner, cls=""):
        return f'<g class="{cls}"><g transform="matrix(.866 .5 -.866 .5 {tx} {ty})">{inner}</g></g>'
    b = ""
    b += '<ellipse cx="200" cy="214" rx="150" ry="26" class="f-soft" opacity=".55"/>'
    pins = ""
    for i in range(10):
        p = 10 + i * 15
        pins += f'<rect x="{p}" y="-9" width="6" height="9" class="f-acc"/>'
        pins += f'<rect x="-9" y="{p}" width="9" height="6" class="f-acc"/>'
        pins += f'<rect x="{p}" y="160" width="6" height="9" class="f-acc"/>'
        pins += f'<rect x="160" y="{p}" width="9" height="6" class="f-acc"/>'
    pkg = f'<rect x="0" y="0" width="160" height="160" rx="4" class="f-ink"/>{pins}'
    b += iso(200, 58, pkg, "pl1")
    die_ = ('<rect x="22" y="22" width="116" height="116" class="f-bg s-acc" stroke-width="1"/>' +
            "".join(f'<line x1="{22+k*9.6:.1f}" y1="22" x2="{22+k*9.6:.1f}" y2="138" class="s-line" stroke-width=".5"/>' for k in range(1, 12)))
    b += iso(200, 40, die_, "pl2")
    cores = ""
    for i, (x, y) in enumerate(((30, 30), (84, 30), (30, 90), (84, 90))):
        cores += f'<rect x="{x}" y="{y}" width="46" height="40" class="f-paper s-ink" stroke-width="1"/>'
        cores += f'<text x="{x+23}" y="{y+25}" font-size="11" class="mono f-ink" text-anchor="middle">C{i}</text>'
    cores += '<rect x="30" y="74" width="100" height="12" class="f-acc"/>'
    cores += '<text x="80" y="83" font-size="7" class="mono f-paper" text-anchor="middle">TAGE·PERCEPTRON</text>'
    b += iso(200, 18, cores, "pl3")
    b += '<g class="pl3">'
    b += '<line x1="268" y1="68" x2="330" y2="40" class="s-ink" stroke-width=".8"/>'
    b += _t(334, 38, "RV32IM ×4", 9)
    b += '<line x1="200" y1="105" x2="70" y2="58" class="s-ink" stroke-width=".8"/>'
    b += _t(20, 52, "HYBRID PREDICTOR", 9)
    b += _t(20, 64, "99.89%", 9, "f-acc")
    b += "</g>"
    return _svg("0 0 400 260", b)


def dip():
    b = GRID
    b += '<g class="pl1">'
    for i in range(20):
        x = 74 + i * 13.2
        b += f'<rect x="{x:.1f}" y="82" width="6" height="16" class="f-soft s-ink" stroke-width=".8"/>'
        b += f'<rect x="{x:.1f}" y="166" width="6" height="16" class="f-soft s-ink" stroke-width=".8"/>'
    b += "</g>"
    b += '<g class="pl2">'
    b += '<rect x="62" y="96" width="276" height="72" rx="4" class="f-ink"/>'
    b += '<path d="M62 120 a12 12 0 0 1 0 24" class="f-paper" opacity=".25"/>'
    b += '<circle cx="80" cy="156" r="3.5" class="f-paper" opacity=".5"/>'
    b += _t(200, 138, "6502", 22, "f-paper", "middle", 'letter-spacing="6"')
    b += _t(200, 154, "CYCLE-COUNTED · C++20", 8, "f-paper", "middle", 'opacity=".7"')
    b += "</g>"
    b += '<g class="pl3">'
    b += '<rect x="226" y="24" width="142" height="44" rx="2" class="f-paper s-ink" stroke-width=".8"/>'
    b += _t(236, 41, "ctest   87/87  ✓", 9)
    b += _t(236, 56, "mutants 18/18  ✓", 9, "f-acc")
    b += '<rect x="32" y="200" width="172" height="34" rx="2" class="f-paper s-ink" stroke-width=".8"/>'
    b += _t(42, 221, "CYC 96,241,367", 10)
    b += '<rect x="186" y="211" width="7" height="12" class="f-acc blink"/>'
    b += "</g>"
    return _svg("0 0 400 260", b)


def rtos():
    rows = [("A", [(70, 40), (190, 30), (300, 34)]),
            ("B", [(110, 44), (232, 40)]),
            ("C", [(154, 36), (272, 28)]),
            ("IDLE", [(40, 30), (334, 30)])]
    b = '<g class="pl1">'
    for x in range(40, 380, 30):
        b += f'<line x1="{x}" y1="34" x2="{x}" y2="44" class="s-ink" stroke-width=".8"/>'
    b += '<line x1="40" y1="44" x2="370" y2="44" class="s-ink" stroke-width=".8"/>'
    b += _t(40, 26, "SYSTICK", 8)
    b += _t(370, 26, "t →", 8, anchor="end")
    b += "</g><g class=\"pl2\">"
    for i, (name, bars) in enumerate(rows):
        y = 64 + i * 42
        b += _t(8, y + 17, name, 9)
        b += f'<line x1="40" y1="{y+28}" x2="370" y2="{y+28}" class="s-line"/>'
        for (x, w) in bars:
            cls = "f-acc" if name != "IDLE" else "f-soft"
            b += f'<rect x="{x}" y="{y+4}" width="{w}" height="20" rx="2" class="{cls}"/>'
    b += "</g><g class=\"pl3\">"
    for x in (110, 154, 190, 232, 272, 300, 334):
        b += f'<line x1="{x}" y1="52" x2="{x}" y2="226" class="s-ink" stroke-width=".7" stroke-dasharray="2 3"/>'
    b += '<rect x="214" y="222" width="150" height="24" rx="2" class="f-paper s-ink" stroke-width=".8"/>'
    b += _t(224, 238, "PendSV · MPU · DWT · EDF", 8)
    b += "</g>"
    return _svg("0 0 400 260", b)


def sar():
    vin = 0.62

    def y(v):
        return 214 - v * 170
    tries = [.5, .75, .625, .5625, .59375, .609375, .6171875, .62109375]
    bits = [1 if t <= vin else 0 for t in tries]
    x0, w = 52, 38
    d = f"M{x0} {y(tries[0]):.1f}"
    for i, t in enumerate(tries):
        if i:
            d += f" V{y(t):.1f}"
        d += f" H{x0 + (i + 1) * w}"
    b = GRID
    b += '<g class="pl1">'
    b += '<line x1="44" y1="30" x2="44" y2="218" class="s-ink" stroke-width=".8"/>'
    b += '<line x1="44" y1="218" x2="370" y2="218" class="s-ink" stroke-width=".8"/>'
    b += f'<line x1="44" y1="{y(vin):.1f}" x2="370" y2="{y(vin):.1f}" class="s-acc" stroke-dasharray="5 4"/>'
    b += _t(372, y(vin) - 6, "VIN", 9, "f-acc", "end")
    b += "</g><g class=\"pl2\">"
    b += f'<path d="{d}" class="s-ink nf draw" stroke-width="2"/>'
    for i, bit in enumerate(bits):
        cx = x0 + i * w + w / 2
        b += f'<rect x="{cx-11:.1f}" y="228" width="22" height="20" rx="2" class="{"f-acc" if bit else "f-paper s-line"}"/>'
        b += _t(f"{cx:.1f}", 242, bit, 10, "f-paper" if bit else "f-ink", "middle")
    b += "</g><g class=\"pl3\">"
    b += '<path d="M330 40 l34 18 l-34 18 z" class="f-paper s-ink" stroke-width="1"/>'
    b += _t(336, 54, "+", 9)
    b += _t(336, 70, "−", 9)
    b += _t(52, 24, "8-BIT SAR · SKY130", 8)
    b += "</g>"
    return _svg("0 0 400 260", b)


def term():
    lines = [("VRMTS", "f-acc", 13), ("Vector Robotics Motor Testing Suite", "f-ink", 9),
             ("", "", 0), ("▸ Test Motor", "f-ink", 10), ("  Motor ID Config", "f-ink", 10),
             ("  Info", "f-ink", 10), ("  Quit", "f-ink", 10), ("", "", 0),
             ("scan: servo @ ID 1 · 1,000,000 baud", "f-acc", 9),
             ("full circle  L 360.879°  R 360.791°", "f-ink", 9)]
    b = '<g class="pl1"><rect x="36" y="22" width="328" height="222" rx="4" class="f-ink" opacity=".08" transform="translate(8 8)"/></g>'
    b += '<g class="pl2">'
    b += '<rect x="36" y="22" width="328" height="222" rx="4" class="f-paper s-ink" stroke-width="1"/>'
    b += '<rect x="36" y="22" width="328" height="22" rx="4" class="f-soft"/>'
    for i in range(3):
        b += f'<rect x="{48+i*12}" y="30" width="7" height="7" class="f-ink" opacity=".35"/>'
    b += _t(200, 37, "vrmts — /dev/ttyUSB0", 8, anchor="middle")
    yy = 66
    for s, cls, size in lines:
        if s:
            b += _t(54, yy, s, size, cls)
        yy += 17 if size else 8
    b += f'<rect x="54" y="{yy-8}" width="7" height="12" class="f-acc blink"/>'
    b += "</g>"
    b += '<g class="pl3"><rect x="268" y="60" width="84" height="26" rx="2" class="f-acc"/>'
    b += _t(310, 77, "SocketCAN", 9, "f-paper", "middle") + "</g>"
    return _svg("0 0 400 260", b)


def can():
    def wave(base, dom):
        d, x = f"M24 {base}", 24
        for k, bit in enumerate([1, 0, 1, 1, 0, 0, 1, 0, 1, 1, 0, 1, 0]):
            yv = dom if bit == 0 else base
            d += f" V{yv} H{x+26}"
            x += 26
        return d + f" V{base} H376"
    b = GRID
    b += '<g class="pl1">'
    b += _t(24, 30, "CANH", 8, "f-acc")
    b += _t(24, 112, "CANL", 8)
    b += f'<path d="{wave(70, 46)}" class="s-acc nf" stroke-width="1.6"/>'
    b += f'<path d="{wave(84, 108)}" class="s-ink nf" stroke-width="1.6"/>'
    b += "</g><g class=\"pl2\">"
    b += '<line x1="30" y1="150" x2="370" y2="150" class="s-ink" stroke-width="2"/>'
    b += '<line x1="30" y1="160" x2="370" y2="160" class="s-acc" stroke-width="2"/>'
    b += '<path d="M30 150 v10 M370 150 v10" class="s-ink" stroke-width="2"/>'
    b += '<line x1="30" y1="155" x2="370" y2="155" class="s-acc sig" stroke-width="3"/>'
    nodes = [(48, "MOTRONIC", "ECU"), (152, "9MB", "ABS"), (256, "ESP32", "LOGGER")]
    for x, a, c in nodes:
        b += f'<line x1="{x+40}" y1="160" x2="{x+40}" y2="186" class="s-ink"/>'
        cls = "f-acc" if c == "LOGGER" else "f-paper s-ink"
        tc = "f-paper" if c == "LOGGER" else "f-ink"
        b += f'<rect x="{x}" y="186" width="80" height="46" rx="3" class="{cls}" stroke-width="1"/>'
        b += _t(x + 40, 206, a, 9, tc, "middle")
        b += _t(x + 40, 221, c, 8, tc, "middle", 'opacity=".75"')
    b += "</g><g class=\"pl3\">"
    b += '<rect x="292" y="120" width="70" height="20" rx="2" class="f-paper s-ink" stroke-width=".8"/>'
    b += _t(327, 134, "4-WIRE DIAG", 7, anchor="middle")
    b += "</g>"
    return _svg("0 0 400 260", b)


# ------------------------------------------------------------------ small glyphs (160×100)

def _small(body):
    return _svg("0 0 160 100", body, "art art-sm")


def ifm():
    b = '<g class="pl2"><rect x="22" y="14" width="116" height="70" rx="3" class="f-ink"/>'
    b += '<rect x="30" y="22" width="48" height="44" class="f-soft"/><rect x="82" y="22" width="48" height="44" class="f-soft"/>'
    b += '<path d="M48 36 l12 8 l-12 8z M100 36 l12 8 l-12 8z" class="f-acc"/>'
    b += '</g><g class="pl3">' + _t(80, 78, "RTSP ×2", 7, "f-paper", "middle") + "</g>"
    return _small(b)


def flash():
    b = '<g class="pl2"><rect x="56" y="10" width="48" height="80" class="f-paper s-ink" stroke-width="1"/>'
    b += '<rect x="56" y="70" width="48" height="20" class="f-soft"/><rect x="56" y="24" width="48" height="46" class="f-acc"/></g>'
    b += '<g class="pl3">' + _t(52, 84, "BOOT", 7, anchor="end") + _t(52, 50, "APP", 7, anchor="end")
    b += _t(108, 72, "0x08004000", 7) + "</g>"
    return _small(b)


def bus():
    b = '<g class="pl2"><line x1="14" y1="34" x2="146" y2="34" class="s-acc" stroke-width="3"/>'
    for x, l in ((20, "BIST"), (64, "UART"), (108, "I²C")):
        b += f'<line x1="{x+16}" y1="34" x2="{x+16}" y2="54" class="s-ink"/>'
        b += f'<rect x="{x}" y="54" width="32" height="24" rx="2" class="f-paper s-ink" stroke-width="1"/>'
        b += _t(x + 16, 70, l, 7, anchor="middle")
    b += "</g><g class=\"pl3\">" + _t(14, 24, "APB3", 8, "f-acc") + "</g>"
    return _small(b)


def lna():
    b = '<g class="pl2 s-ink nf" stroke-width="1.4">'
    b += '<path d="M10 64 H44"/><path d="M58 44 v40 M64 50 v28 M64 54 h18 v-26 M64 74 h18 v6"/>'
    b += '<path d="M82 28 h0 M74 28 v-12 h16 v12 M82 16 V8"/>'
    b += '<path d="M82 80 c6 2 6 6 0 8 c-6 2 -6 6 0 8"/><path d="M90 22 H150"/></g>'
    b += '<g class="pl3">' + _t(10, 56, "RF IN", 7) + _t(150, 16, "RF OUT", 7, anchor="end")
    b += '<circle cx="44" cy="64" r="3" class="f-acc"/><circle cx="150" cy="22" r="3" class="f-acc"/></g>'
    return _small(b)


def sram():
    b = '<g class="pl2 s-ink nf" stroke-width="1.3">'
    b += '<path d="M60 30 l18 10 l-18 10z M100 70 l-18 -10 l18 -10z"/>'
    b += '<path d="M78 40 H90 V60 H82 M60 40 H52 V64 H82"/></g>'
    b += '<g class="pl3"><line x1="20" y1="12" x2="20" y2="92" class="s-acc" stroke-width="2"/>'
    b += '<line x1="140" y1="12" x2="140" y2="92" class="s-acc" stroke-width="2"/>'
    b += '<line x1="10" y1="16" x2="150" y2="16" class="s-ink" stroke-dasharray="3 3"/>'
    b += _t(24, 92, "BL", 7) + _t(136, 92, "BLB", 7, anchor="end") + _t(80, 12, "WL", 7, anchor="middle") + "</g>"
    return _small(b)


def imu():
    b = '<g class="pl2 s-ink nf" stroke-width="1.6" stroke-linecap="round">'
    b += '<circle cx="80" cy="18" r="9"/><path d="M80 28 V66 M80 36 L50 58 M80 36 L110 58 M80 66 L66 94 M80 66 L94 94"/></g>'
    b += '<g class="pl3">'
    for x, y in ((80, 44), (56, 54), (104, 54)):
        b += f'<rect x="{x-5}" y="{y-5}" width="10" height="10" class="f-acc"/>'
    b += '<path d="M80 44 L56 54 M80 44 L104 54" class="s-acc" stroke-dasharray="2 2"/>'
    b += _t(118, 50, "IMU", 7) + "</g>"
    return _small(b)


def guard():
    b = '<g class="pl2">'
    b += '<rect x="8" y="34" width="38" height="30" rx="2" class="f-paper s-ink"/>' + _t(27, 53, "AI", 8, anchor="middle")
    b += '<rect x="114" y="34" width="38" height="30" rx="2" class="f-paper s-ink"/>' + _t(133, 53, "ACT", 8, anchor="middle")
    b += '<path d="M46 49 H62 M98 49 H114" class="s-ink"/></g>'
    b += '<g class="pl3"><path d="M80 22 l18 6 v18 c0 14 -10 22 -18 26 c-8 -4 -18 -12 -18 -26 v-18z" class="f-acc"/>'
    b += _t(80, 52, "QNX", 7, "f-paper", "middle") + "</g>"
    return _small(b)


def hist():
    hs = [8, 20, 46, 64, 52, 34, 20, 12, 8, 6, 4, 3]
    b = '<g class="pl2">'
    for i, h in enumerate(hs):
        b += f'<rect x="{16+i*10}" y="{86-h}" width="8" height="{h}" class="{"f-acc" if i in (3,) else "f-soft"}"/>'
    b += '<line x1="12" y1="86" x2="148" y2="86" class="s-ink"/></g>'
    b += '<g class="pl3"><line x1="128" y1="14" x2="128" y2="86" class="s-ink" stroke-dasharray="2 3"/>'
    b += _t(126, 18, "p99", 7, anchor="end") + _t(48, 14, "p50", 7, "f-acc") + "</g>"
    return _small(b)


def wire():
    b = '<g class="pl2">'
    for x, y, l in ((12, 20, "MCU"), (62, 56, "ADC"), (112, 20, "LED")):
        b += f'<rect x="{x}" y="{y}" width="36" height="22" rx="2" class="f-paper s-ink"/>' + _t(x + 18, y + 15, l, 7, anchor="middle")
    b += '</g><g class="pl3 s-acc nf" stroke-width="1.4"><path d="M48 31 C 60 31, 60 67, 62 67 M98 67 C 104 67, 104 31, 112 31"/></g>'
    b += '<g class="pl3">' + _t(80, 92, "a -> b -> c", 8, anchor="middle") + "</g>"
    return _small(b)


def window():
    b = '<g class="pl2"><rect x="14" y="12" width="132" height="78" rx="3" class="f-paper s-ink"/>'
    b += '<rect x="14" y="12" width="132" height="12" rx="3" class="f-soft"/></g>'
    b += '<g class="pl3 s-acc nf" stroke-width="1.5"><path d="M24 64 H40 V40 H62 V64 H76 V40 H96 V64 H136"/></g>'
    b += '<g class="pl3">' + _t(24, 84, "Qt · C++", 7) + "</g>"
    return _small(b)


def seg():
    segs = {"a": "M62 12 h36", "b": "M100 14 v32", "c": "M100 54 v32", "d": "M62 88 h36",
            "e": "M60 54 v32", "f": "M60 14 v32", "g": "M62 50 h36"}
    b = '<g class="pl2">'
    for k, d in segs.items():
        cls = "s-acc" if k in "abcdg" else "s-line"
        b += f'<path d="{d}" class="{cls}" stroke-width="6" stroke-linecap="round"/>'
    b += '<circle cx="114" cy="88" r="4" class="f-acc"/></g>'
    return _small(b)


def sine():
    pts = " ".join(f"{10+i*1.4:.1f},{50-32*math.sin(i/100*4*math.pi):.1f}" for i in range(101))
    b = f'<g class="pl2"><polyline points="{pts}" class="s-acc nf" stroke-width="1.6"/></g>'
    d, x = "M10 50", 10
    for k in range(16):
        h = 50 - 28 * math.sin((k + .5) / 16 * 4 * math.pi)
        d += f" V{h:.0f} H{x+8.75:.1f}"
        x += 8.75
    b += f'<g class="pl3"><path d="{d} V50" class="s-ink nf" stroke-width=".9"/></g>'
    return _small(b)


def mem():
    b = '<g class="pl2">'
    for i, (l, f) in enumerate((("FLASH", .62), ("SRAM", .38))):
        y = 22 + i * 34
        b += f'<rect x="44" y="{y}" width="100" height="16" class="f-paper s-ink" stroke-width="1"/>'
        b += f'<rect x="44" y="{y}" width="{100*f:.0f}" height="16" class="f-acc"/>'
        b += _t(38, y + 12, l, 7, anchor="end")
    b += "</g><g class=\"pl3\">" + _t(144, 90, "ELF → live", 7, anchor="end") + "</g>"
    return _small(b)


def alu():
    b = '<g class="pl2"><path d="M40 20 h30 l10 14 l10 -14 h30 l-20 60 h-40z" class="f-acc"/></g>'
    b += '<g class="pl3">' + _t(55, 16, "A", 8, anchor="middle") + _t(105, 16, "B", 8, anchor="middle")
    b += _t(80, 62, "ALU", 9, "f-paper", "middle") + '<line x1="80" y1="80" x2="80" y2="94" class="s-ink"/></g>'
    return _small(b)


ART = {"arm": arm, "die": die, "dip": dip, "rtos": rtos, "sar": sar, "term": term, "can": can,
       "ifm": ifm, "flash": flash, "bus": bus, "lna": lna, "sram": sram, "imu": imu, "guard": guard,
       "hist": hist, "wire": wire, "window": window, "seg": seg, "sine": sine, "mem": mem, "alu": alu}


def art(key):
    return ART[key]()
