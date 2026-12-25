"""Fit, mass, balance, nose-retention, and Vade Hub slot checks for Vade lens."""
import json

from . import stack as S
from .params import ADOPTED, ENVELOPES, HUB_SLOT_MM, MAX_PINCE_NEZ_MASS_G


def envelope_report(key: str) -> dict:
    env = ENVELOPES[key]
    parts = S.load_parts()
    cell = parts["cells"][env.cell_key]
    lstack = S.left_pod_stack(env, parts)
    rstack = S.right_pod_stack(env, parts)
    areas = S.board_areas(env, parts)
    mass = S.mass_and_retention(env, parts)

    cav_l, cav_w, _ = env.left_cavity
    cell_len_spare = round(cav_l - cell["length"], 2)
    cell_wid_spare = round(cav_w - cell["width"], 2)

    slot_margins = [
        round(HUB_SLOT_MM[0] - env.overall_width, 2),
        round(HUB_SLOT_MM[1] - env.overall_height, 2),
        round(HUB_SLOT_MM[2] - env.overall_thickness, 2),
    ]

    problems = []
    if lstack["spare"] < 0:
        problems.append(f"left pod Z stack overflows by {-lstack['spare']:.2f} mm")
    if rstack["spare"] < 0:
        problems.append(f"right pod Z stack overflows by {-rstack['spare']:.2f} mm")
    if cell_len_spare < 1.0 or cell_wid_spare < 0.4:
        problems.append(f"cell XY clearance too tight ({cell_len_spare:.2f}, {cell_wid_spare:.2f} mm)")
    for side in ("left", "right"):
        if areas[side]["free_mm2"] <= 0 or areas[side]["share_of_free"] > S.PACKING:
            problems.append(f"{side} pod board overpacked ({areas[side]['share_of_free']:.0%} > {S.PACKING:.0%})")
    if mass["total_g_estimate"] > MAX_PINCE_NEZ_MASS_G:
        problems.append(f"mass {mass['total_g_estimate']} g exceeds {MAX_PINCE_NEZ_MASS_G} g pince-nez comfort ceiling")
    if mass["lr_imbalance_g"] > 1.8:
        problems.append(f"left/right mass imbalance {mass['lr_imbalance_g']} g > 1.8 g (risk of nose tilt)")
    if mass["slip_safety_factor"] < 3.0:
        problems.append(f"nasal slip safety factor {mass['slip_safety_factor']}x < 3.0x minimum")
    if any(m < 0.5 for m in slot_margins):
        problems.append(f"does not clear Vade Hub slot with >= 0.5 mm margin: {slot_margins}")

    return {
        "envelope": key,
        "variant": env.variant,
        "has_camera": env.has_camera,
        "ok": not problems,
        "problems": problems,
        "overall_mm": [env.overall_width, env.overall_height, env.overall_thickness],
        "hub_slot_margins_mm": slot_margins,
        "cell": {
            "mpn": cell["mpn"],
            "size": cell["size"],
            "capacity_mah": cell["capacity_mah"],
            "xy_spare": [cell_len_spare, cell_wid_spare],
        },
        "left_pod_stack": lstack,
        "right_pod_stack": rstack,
        "areas": areas,
        "mass": mass,
    }


def full_report() -> dict:
    return {
        "adopted": ADOPTED,
        "envelopes": {k: envelope_report(k) for k in ENVELOPES},
    }


if __name__ == "__main__":
    rep = full_report()
    out = S.ROOT / "mechanical" / "out" / "fit-report.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rep, indent=2))
    for k, e in rep["envelopes"].items():
        tag = f" ({e['variant']}, adopted)" if k == rep["adopted"] else f" ({e['variant']})"
        status = "OK" if e["ok"] else "FAIL: " + "; ".join(e["problems"])
        print(f"Envelope {k}{tag}: {status} | {e['overall_mm'][0]}x{e['overall_mm'][1]}x{e['overall_mm'][2]} mm | "
              f"mass ~{e['mass']['total_g_estimate']} g | slip SF {e['mass']['slip_safety_factor']}x")
    if not all(e["ok"] for e in rep["envelopes"].values()):
        raise SystemExit(1)
