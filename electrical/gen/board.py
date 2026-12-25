"""Rigid-flex PCB floorplan and collision checks for Vade lens (Left Pod <-> Nasal Flex <-> Right Pod).

Checks both Envelope A (HUD-only) and Envelope B (HUD + HM0360 camera + privacy LED).
Writes electrical/out/board.json and electrical/out/board-plan.svg.
"""
import json
from dataclasses import asdict, dataclass
from pathlib import Path

from mechanical.lens_mech.params import ENVELOPES

ROOT = Path(__file__).resolve().parents[2]

FLEX_LEN = 26.0
FLEX_W = 3.0
CLEARANCE = 0.25


@dataclass(frozen=True)
class Placed:
    ref: str
    label: str
    island: str          # "left" | "right"
    side: str            # "F" (front/top) | "B" (rear/wearer)
    x: float
    y: float
    w: float
    h: float
    kind: str


def floorplan(key: str = "B") -> dict:
    env = ENVELOPES[key]
    ll, lw = env.left_board
    rl, rw = env.right_board

    items = [
        # Left Brow Pod (Power + nPM1304 + protector + 3 rear charging pads)
        Placed("U2", "nPM1304", "left", "F", 7.0, lw / 2, 3.08, 2.38, "power"),
        Placed("L1", "2.2uH Buck", "left", "F", 12.2, lw / 2, 2.0, 1.6, "power"),
        Placed("U1", "S-82A1A", "left", "F", 16.5, lw / 2, 1.4, 1.4, "power"),
        Placed("D1", "TVS", "left", "F", 3.0, lw / 2, 1.0, 0.6, "power"),
        Placed("J1", "CHG_GND_A", "left", "B", ll / 2 - 2.6, lw / 2, 1.3, 1.3, "power"),
        Placed("J2", "CHG_VBUS", "left", "B", ll / 2, lw / 2, 1.3, 1.3, "power"),
        Placed("J3", "CHG_GND_B", "left", "B", ll / 2 + 2.6, lw / 2, 1.3, 1.3, "power"),

        # Right Brow Pod (JBD013 HUD engine near bridge side, nRF5340 center, RF + optional camera outer side)
        Placed("U4", "JBD013 HUD", "right", "F", 4.2, rw / 2, 5.5, 4.5, "optics"),
        Placed("U3", "nRF5340", "right", "F", 10.6, rw / 2, 4.4, 4.0, "ic"),
        Placed("Y1", "32 MHz", "right", "F", 14.6, 1.9, 2.0, 1.6, "rf"),
        Placed("Y2", "32.768 kHz", "right", "F", 14.6, rw - 1.7, 2.0, 1.2, "rf"),
        Placed("U5", "VEML6030", "right", "F", 17.8, 1.9, 2.0, 2.0, "optics"),
        Placed("SW1", "Button", "right", "B", 10.6, rw / 2, 2.6, 1.6, "ui"),
        Placed("KO_ANT", "RF keep-out", "right", "F", rl - 2.0, rw - 1.6, 3.2, 2.2, "keepout"),
        Placed("AE1", "2.4 GHz Ant", "right", "F", rl - 1.5, rw - 1.6, 1.6, 0.8, "rf"),
    ]

    if env.has_camera:
        # Place HM0360 camera + hardwired front privacy LED on outer right brow zone
        items.append(Placed("U6", "HM0360 Cam", "right", "F", 22.8, rw / 2, 5.2, 5.2, "optics"))
        items.append(Placed("D3", "Privacy LED", "right", "F", 18.2, rw - 1.5, 1.0, 0.6, "ui"))

    return {
        "envelope": key,
        "variant": env.variant,
        "left_mm": [ll, lw],
        "flex_mm": [FLEX_LEN, FLEX_W],
        "right_mm": [rl, rw],
        "items": [asdict(i) for i in items],
    }


def check_floorplan(fp: dict) -> list[str]:
    problems = []
    bounds = {"left": tuple(fp["left_mm"]), "right": tuple(fp["right_mm"])}
    items = fp["items"]
    for it in items:
        L, W = bounds[it["island"]]
        x0, x1 = it["x"] - it["w"] / 2, it["x"] + it["w"] / 2
        y0, y1 = it["y"] - it["h"] / 2, it["y"] + it["h"] / 2
        if x0 < 0.2 or x1 > L - 0.2 or y0 < 0.2 or y1 > W - 0.2:
            problems.append(f"{it['ref']} ({it['island']}) outside board margin: [{x0:.2f}..{x1:.2f}, {y0:.2f}..{y1:.2f}] in {L}x{W}")
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            a, b = items[i], items[j]
            if a["island"] != b["island"] or a["side"] != b["side"]:
                continue
            if {a["ref"], b["ref"]} == {"AE1", "KO_ANT"}:
                continue
            dx = abs(a["x"] - b["x"]) - (a["w"] + b["w"]) / 2
            dy = abs(a["y"] - b["y"]) - (a["h"] + b["h"]) / 2
            if dx < CLEARANCE and dy < CLEARANCE:
                problems.append(f"overlap between {a['ref']} and {b['ref']} on {a['island']}:{a['side']}")
    return problems


def render_svg(fp: dict) -> str:
    s = 9.0
    ll, lw = fp["left_mm"]
    fl, fw = fp["flex_mm"]
    rl, rw = fp["right_mm"]
    max_w = max(lw, rw)

    pad_x, pad_y = 22, 42
    lx, ly = pad_x, pad_y + (max_w - lw) / 2 * s
    fx, fy = lx + ll * s, pad_y + (max_w - fw) / 2 * s
    rx, ry = fx + fl * s, pad_y + (max_w - rw) / 2 * s

    total_w = int(rx + rl * s + pad_x)
    total_h = int(pad_y + max_w * s + 52)

    colors = {
        "ic": ("#1e3a5f", "#dbeafe"),
        "rf": ("#7c2d12", "#ffedd5"),
        "optics": ("#14532d", "#dcfce7"),
        "power": ("#713f12", "#fef9c3"),
        "ui": ("#4c1d95", "#ede9fe"),
        "keepout": ("#991b1b", "none"),
    }

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{total_w}" height="{total_h}" viewBox="0 0 {total_w} {total_h}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        f'<text x="18" y="24" font-family="sans-serif" font-size="13" font-weight="bold">'
        f'Vade lens — Unrolled rigid-flex PCB floorplan (Envelope {fp["envelope"]}: {fp["variant"].upper()})</text>',
        f'<rect x="{lx:.1f}" y="{ly:.1f}" width="{ll * s:.1f}" height="{lw * s:.1f}" rx="6" fill="#0f5132" fill-opacity="0.12" stroke="#0f5132" stroke-width="2"/>',
        f'<rect x="{fx:.1f}" y="{fy:.1f}" width="{fl * s:.1f}" height="{fw * s:.1f}" fill="#d97706" fill-opacity="0.22" stroke="#b45309" stroke-width="1.5"/>',
        f'<rect x="{rx:.1f}" y="{ry:.1f}" width="{rl * s:.1f}" height="{rw * s:.1f}" rx="6" fill="#0f5132" fill-opacity="0.12" stroke="#0f5132" stroke-width="2"/>',
    ]

    for it in fp["items"]:
        ox, oy = (lx, ly) if it["island"] == "left" else (rx, ry)
        x = ox + (it["x"] - it["w"] / 2) * s
        y = oy + (it["y"] - it["h"] / 2) * s
        w, h = it["w"] * s, it["h"] * s
        stroke, fill = colors[it["kind"]]
        dash = ' stroke-dasharray="4,3"' if it["kind"] == "keepout" or it["side"] == "B" else ""
        opacity = ' fill-opacity="0.45"' if it["side"] == "B" else ""
        out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="2" fill="{fill}"{opacity} stroke="{stroke}" stroke-width="1.3"{dash}/>')
        if it["kind"] != "keepout":
            out.append(f'<text x="{x + w / 2:.1f}" y="{y + h / 2 + 3:.1f}" text-anchor="middle" font-family="sans-serif" font-size="8" fill="#111">{it["ref"]}</text>')

    out += [
        f'<text x="{lx + ll * s / 2:.1f}" y="{pad_y + max_w * s + 18:.1f}" text-anchor="middle" font-family="sans-serif" font-size="10.5">Left Power Pod ({ll}×{lw} mm)</text>',
        f'<text x="{fx + fl * s / 2:.1f}" y="{pad_y + max_w * s + 18:.1f}" text-anchor="middle" font-family="sans-serif" font-size="10" fill="#92400e">Nasal Bridge Flex ({fl}×{fw} mm · 8 traces)</text>',
        f'<text x="{rx + rl * s / 2:.1f}" y="{pad_y + max_w * s + 18:.1f}" text-anchor="middle" font-family="sans-serif" font-size="10.5">Right Compute &amp; Optics Pod ({rl}×{rw} mm)</text>',
        '</svg>',
    ]
    return "\n".join(out)


if __name__ == "__main__":
    out = ROOT / "electrical" / "out"
    out.mkdir(parents=True, exist_ok=True)
    problems = []
    for k in ("A", "B"):
        fp = floorplan(k)
        problems += [f"[{k}] {p}" for p in check_floorplan(fp)]
        (out / f"board-{k}.json").write_text(json.dumps(fp, indent=2))
        (out / f"board-plan-{k}.svg").write_text(render_svg(fp))
    # Default preview shows full superset B
    (out / "board.json").write_text((out / "board-B.json").read_text())
    (out / "board-plan.svg").write_text((out / "board-plan-B.svg").read_text())
    if problems:
        for p in problems:
            print("FAIL:", p)
        raise SystemExit(1)
    print("board floorplan OK (Envelopes A & B) -> electrical/out/board-plan.svg")
