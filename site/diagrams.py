"""Architecture diagrams, redrawn from the "FIG. 1" block diagrams on each
project page. Nodes sit on a loose grid; edges are routed orthogonally and
carry an animated signal pulse (disabled for reduced motion in CSS)."""

from html import escape

CW, RH, W, H = 236, 86, 184, 58

# node: id -> (col, row, title, subtitle, highlight, width)
DIAGRAMS = {
    "humanoid": {
        "nodes": {
            "sbc": (0, 1, "Vicharak Axon SBC", "Python program", True),
            "usb": (1, 0, "RobStride USB-CAN", "adapter", False),
            "esp": (1, 2, "ESP32 / STM32", "+ CJMCU-2551", False),
            "rs04": (2, 0, "2× RS04", "shoulders", False),
            "rs02": (2, 2, "RS02 joints", "daisy-chained per arm", False),
            "dc": (0, 3.3, "48 → 12 V", "DC-DC converter", False),
            "rail": (1, 3.3, "12 V rail", "gripper + neck servos", False),
        },
        "edges": [("sbc", "usb", ""), ("sbc", "esp", ""), ("usb", "rs04", "CAN"),
                  ("esp", "rs02", "CAN"), ("dc", "rail", "")],
    },
    "ronan": {
        "nodes": {
            "rtl": (0, 0, "Verilog RTL", "co-designed", False),
            "quad": (1, 0, "Quad-core RV32IM", "4 cores", False),
            "pred": (2, 0, "Hybrid TAGE-perceptron", "branch predictor", True),
            "cfg": (2, 1.35, "6 configurations", "incl. DarkRISCV baseline", False),
            "py": (1, 1.35, "Python", "comparison of results", False),
        },
        "edges": [("rtl", "quad", ""), ("quad", "pred", ""), ("pred", "cfg", "simulate"),
                  ("cfg", "py", "")],
    },
    "mos6502": {
        "nodes": {
            "cli": (0, 0.5, "run6502", "command-line runner", False),
            "bench": (0, 2.5, "bench_cpu", "424.1 MHz emulated", False),
            "core": (1, 1.5, "mos6502 core", "C++, cycle-counted", True),
            "ctest": (2, 0, "ctest", "87 tests", False),
            "klaus": (2, 1, "Klaus Dormann", "functional test", False),
            "clark": (2, 2, "Bruce Clark", "decimal-mode test", False),
            "mut": (2, 3, "Mutation testing", "18 mutants", False),
        },
        "edges": [("cli", "core", ""), ("bench", "core", ""), ("core", "ctest", ""),
                  ("core", "klaus", ""), ("core", "clark", ""), ("core", "mut", "")],
    },
    "duke": {
        "nodes": {
            "ecu": (0, 0, "Bosch Motronic", "ECU", False),
            "abs": (0, 1.2, "Bosch 9MB", "ABS module", False),
            "diag": (1, 0.6, "Diagnostic connector", "4-wire", False),
            "xcvr": (2, 0.6, "CJMCU-2551", "CAN transceiver", False),
            "esp": (3, 0.6, "ESP32", "bus logger", True),
            "dash": (3, 2, "Web dashboard", "faults flagged at key-on", False),
        },
        "edges": [("ecu", "diag", "CAN"), ("abs", "diag", "CAN"), ("diag", "xcvr", ""),
                  ("xcvr", "esp", ""), ("esp", "dash", "")],
    },
    "vrmts": {
        "nodes": {
            "ros": (0, 0, "ros2_control", "", False),
            "plug": (1, 0, "vrmts_hardware", "ros2_control plugin", True),
            "cli": (1, 1.2, "VRMTS", "motor CLI · terminal menu", True),
            "sock": (1, 2.4, "SocketCAN driver", "C++", False),
            "mod": (1, 3.6, "Modbus RTU CLI", "no extra MCU", False),
            "t1": (2, 0, "RobStride RS02 / RS04", "also Feetech ST3215", False),
            "t2": (2, 1.2, "Feetech ST3215", "Waveshare adapter · ID 1", False),
            "t3": (2, 2.4, "RobStride actuators", "on CAN", False),
            "t4": (2, 3.6, "Leadshine ELD2-RS7010", "servo drive", False),
        },
        "edges": [("ros", "plug", ""), ("plug", "t1", ""), ("cli", "t2", "1 Mbaud"),
                  ("sock", "t3", "CAN"), ("mod", "t4", "RTU")],
    },
    "apb": {
        "nodes": {
            "bist": (0, 1, "BIST FSM", "top level, no soft core", True),
            "bus": (1, 1, "AMBA APB3", "PSEL·PENABLE·PREADY·PSLVERR", False, 210),
            "uart": (2.1, 0.2, "UART", "9600 baud @ 100 MHz", False),
            "i2c": (2.1, 1.8, "I2C master", "start/stop/read/write", False),
            "led": (0, 2.4, "Status LEDs", "heartbeat · IRQs · pass", False),
        },
        "edges": [("bist", "bus", ""), ("bus", "uart", ""), ("bus", "i2c", ""), ("bist", "led", "")],
    },
    "lna": {
        "nodes": {
            "in": (0, 0, "RF in", "2.4 GHz", False),
            "m1": (1, 0, "Input device", "inductive degeneration", True),
            "m2": (2, 0, "Cascode device", "", True),
            "out": (3, 0, "RF out", "15 dB gain", False),
        },
        "edges": [("in", "m1", ""), ("m1", "m2", ""), ("m2", "out", "")],
    },
    "sram": {
        "nodes": {
            "wl": (0, 0, "Word line", "WL", False),
            "acc": (1, 0, "2 access", "transistors", False),
            "inv": (2, 0, "2 cross-coupled", "inverters · storage", True),
            "bl": (1, 1.35, "BL / BLB", "bit lines", False),
        },
        "edges": [("wl", "acc", "gate"), ("acc", "inv", ""), ("acc", "bl", "")],
    },
    "reflex": {
        "nodes": {
            "ai": (0, 0, "AI controller", "proposes a command", False),
            "g": (1, 0, "QNX guardian", "hard real-time · RPi 4", True),
            "act": (2, 0, "Actuator", "ball-and-beam → glove", False),
        },
        "edges": [("ai", "g", ""), ("g", "act", "")],
    },
}


def _node(n):
    col, row, title, sub, hl = n[:5]
    w = n[5] if len(n) > 5 else W
    return col * CW + 10, row * RH + 18, w, title, sub, hl


def render(key, caption):
    d = DIAGRAMS[key]
    nodes = {k: _node(v) for k, v in d["nodes"].items()}
    maxx = max(x + w for x, y, w, *_ in nodes.values()) + 12
    maxy = max(y + H for x, y, w, *_ in nodes.values()) + 14
    out = []
    for i, (a, b, lab) in enumerate(d["edges"]):
        ax, ay, aw = nodes[a][:3]
        bx, by, bw = nodes[b][:3]
        if abs(ax - bx) < 1:  # same column: vertical
            x = ax + min(aw, bw) / 2
            p = f"M{x} {ay+H} V{by}"
            lx, ly = x + 22, (ay + H + by) / 2 + 3
        elif bx > ax:
            sx, sy, ex, ey = ax + aw, ay + H / 2, bx, by + H / 2
            mx = (sx + ex) / 2
            p = f"M{sx} {sy} H{mx} V{ey} H{ex}"
            lx, ly = mx, ey - 7
        else:
            sx, sy, ex, ey = ax, ay + H / 2, bx + bw, by + H / 2
            mx = (sx + ex) / 2
            p = f"M{sx} {sy} H{mx} V{ey} H{ex}"
            lx, ly = mx, ey - 7
        out.append(f'<path d="{p}" class="dg-wire"/>')
        out.append(f'<path d="{p}" class="dg-pulse" pathLength="100" style="--d:{i*0.45:.2f}s"/>')
        if lab:
            out.append(f'<text x="{lx}" y="{ly}" class="mono dg-lab" text-anchor="middle">{escape(lab)}</text>')
    for k, (x, y, w, title, sub, hl) in nodes.items():
        cls = "dg-node hl" if hl else "dg-node"
        out.append(f'<g class="{cls}"><rect x="{x}" y="{y}" width="{w}" height="{H}" rx="3"/>'
                   f'<rect x="{x}" y="{y}" width="3" height="{H}" class="dg-tick"/>'
                   f'<text x="{x+14}" y="{y+25}" class="dg-title">{escape(title)}</text>'
                   + (f'<text x="{x+14}" y="{y+43}" class="mono dg-sub">{escape(sub)}</text>' if sub else "")
                   + "</g>")
    svg = (f'<svg class="diagram" viewBox="0 0 {maxx:.0f} {maxy:.0f}" role="img" '
           f'aria-label="{escape(caption)}">{"".join(out)}</svg>')
    return svg
