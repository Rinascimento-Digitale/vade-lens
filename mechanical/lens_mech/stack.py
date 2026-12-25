"""Stack-up, board area, nose-retention slip safety factor, and mass budgets for Vade lens."""
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[2]

CELL_PAD = 0.15
BOARD_CLEAR = 0.25
TOP_CLEAR = 0.20
PACKING = 0.65
FINE_PITCH_MARGIN = 0.35
PART_SPACING = 0.22
LEFT_SMALL_COUNT = 13
RIGHT_SMALL_COUNT_A = 14
RIGHT_SMALL_COUNT_B = 18
AVG_SMALL_AREA = 1.05


def load_parts() -> dict:
    return yaml.safe_load((ROOT / "parts" / "parts.yaml").read_text())


def left_pod_stack(env, parts: dict) -> dict:
    """Left Brow Pod holds pouch cell + power PCB (nPM1304, S-82A1A, buck inductor, keeper)."""
    cell = parts["cells"][env.cell_key]
    swell = round(cell["height"] * cell["swell"], 2)
    tallest = max(parts["parts"][k]["size"][2] for k in ("pmic", "inductor_buck", "protector", "tvs"))
    layers = {
        "rear_wall": env.pod_wall,
        "cell_pad": CELL_PAD,
        "cell_nominal": cell["height"],
        "cell_swell": swell,
        "cell_to_board": BOARD_CLEAR,
        "power_pcb": env.board_t,
        "tallest_component": tallest,
        "top_clearance": TOP_CLEAR,
        "front_wall": env.pod_wall,
    }
    used = round(sum(layers.values()), 2)
    spare = round(env.left_pod_t - used, 2)
    return {"layers": layers, "used": used, "spare": spare}


def right_pod_stack(env, parts: dict) -> dict:
    """Right Brow Pod holds compute PCB + side-by-side optical modules (JBD013 HUD + optional HM0360 camera).

    The optical modules sit in dedicated side bays next to the PCB (or recessed through the PCB cutout),
    so the Z-stack check verifies both the PCB+IC bay and the optical module Z height inside the pod cavity.
    """
    ic_tallest = max(parts["parts"][k]["size"][2] for k in ("soc", "als", "button", "xtal32m", "xtal32k", "inductor_soc", "antenna"))
    opt_keys = ("hud_panel", "camera") if env.has_camera else ("hud_panel",)
    opt_tallest = max(parts["parts"][k]["size"][2] for k in opt_keys)
    pcb_bay_used = round(2 * env.pod_wall + env.board_t + ic_tallest + 2 * TOP_CLEAR, 2)
    # Optical engine mounted directly on rigid-flex floor inside right pod cavity
    opt_bay_used = round(2 * env.pod_wall + env.board_t + opt_tallest + 2 * TOP_CLEAR, 2)
    used = max(pcb_bay_used, opt_bay_used)
    spare = round(env.right_pod_t - used, 2)
    return {
        "pcb_bay_used": pcb_bay_used,
        "optical_bay_used": opt_bay_used,
        "used": used,
        "spare": spare,
    }


def board_areas(env, parts: dict) -> dict:
    # Left power board
    ll, lw = env.left_board
    l_total = round(ll * lw, 1)
    l_large = 0.0
    for k in ("pmic", "inductor_buck", "protector", "tvs"):
        pl, pw, _ = parts["parts"][k]["size"]
        m = FINE_PITCH_MARGIN if k == "pmic" else PART_SPACING
        l_large += (pl + 2 * m) * (pw + 2 * m)
    # 3 charging contact pads + steel keeper zone (6.5 x 3.2 mm on rear face)
    l_large = round(l_large + 20.8, 1)
    l_free = round(l_total - l_large, 1)
    l_small_need = round(LEFT_SMALL_COUNT * AVG_SMALL_AREA, 1)
    l_share = round(l_small_need / l_free, 2) if l_free > 0 else 9.99

    # Right compute & optics board
    rl, rw = env.right_board
    r_total = round(rl * rw, 1)
    r_keys = ["soc", "hud_panel", "als", "button", "xtal32m", "xtal32k", "inductor_soc", "antenna"]
    if env.has_camera:
        r_keys.append("camera")
    r_large = 0.0
    for k in r_keys:
        pl, pw, _ = parts["parts"][k]["size"]
        m = FINE_PITCH_MARGIN if k == "soc" else PART_SPACING
        r_large += (pl + 2 * m) * (pw + 2 * m)
    # RF antenna keep-out margin (3.0 x 2.2 mm)
    r_large = round(r_large + 6.6, 1)
    r_free = round(r_total - r_large, 1)
    r_count = RIGHT_SMALL_COUNT_B if env.has_camera else RIGHT_SMALL_COUNT_A
    r_small_need = round(r_count * AVG_SMALL_AREA, 1)
    r_share = round(r_small_need / r_free, 2) if r_free > 0 else 9.99

    return {
        "left": {
            "board_mm2": l_total,
            "large_mm2": l_large,
            "free_mm2": l_free,
            "small_need_mm2": l_small_need,
            "share_of_free": l_share,
        },
        "right": {
            "board_mm2": r_total,
            "large_mm2": r_large,
            "free_mm2": r_free,
            "small_need_mm2": r_small_need,
            "share_of_free": r_share,
        },
    }


def mass_and_retention(env, parts: dict) -> dict:
    """Mass breakdown, static 1g slip safety factor, and dynamic 4.5g wet-sweat shock retention.

    3-point anatomical keystone retention:
    - Upper nasion saddle cushion carries downward running bounce directly on the concave nasal root.
    - Two opposite 12-deg posterior-undercut hydrophilic micro-cup (Megol/gecko-pad) jaws clamp behind
      the dorsal nasal crest with F_n = env.clamp_force_n per side, draining sweat film (mu_wet = 0.72).
    - Flush outer-edge NdFeB N52 magnetic anchors (2 x 0.11 g at x = +-50.8 mm) accept the detachable
      Ombraz-style armless flat nape cord (> 8 N breakaway retention for trail running / sprinting).
    """
    cell_g = parts["cells"][env.cell_key]["mass_g"]
    # Two thin 1.4 mm optical polycarbonate lenses (~1.20 g/cm^3) + waveguide coupler (+0.52 g)
    single_lens_cm3 = (0.80 * env.lens_width * env.lens_height * env.lens_thickness) / 1000.0
    lenses_g = round(2 * single_lens_cm3 * 1.20 + 0.52, 2)
    # Rigid Ti bridge bar + nasion saddle cushion (0.10 g) + 2 torsion-spring levers + 2 undercut gecko pads + 2 outer magnetic cord lugs (0.22 g)
    bridge_g = 1.42
    hud_g = 0.85
    cam_g = 0.95 if env.has_camera else 0.0
    pcb_g = round((env.left_board[0] * env.left_board[1] + env.right_board[0] * env.right_board[1]) * 0.0020 + 0.55, 2)
    # Rimless Morpheus lens construction: compact brow pod shells + inner nasal flex spine (zero outer lens rims!)
    l_shell_cm3 = (env.left_pod_l * env.left_pod_w * env.left_pod_t
                   - env.left_cavity[0] * env.left_cavity[1] * env.left_cavity[2]) / 1000.0
    r_shell_cm3 = (env.right_pod_l * env.right_pod_w * env.right_pod_t
                   - env.right_cavity[0] * env.right_cavity[1] * env.right_cavity[2]) / 1000.0
    shells_g = round((l_shell_cm3 + r_shell_cm3 + 0.22) * 1.02, 2)
    total_g = round(cell_g + lenses_g + bridge_g + hud_g + cam_g + pcb_g + shells_g, 2)

    # Left vs right balance (critical so pince-nez does not tilt on the nose!)
    left_side_g = round(lenses_g / 2 + bridge_g / 2 + cell_g + pcb_g * 0.44 + l_shell_cm3 * 1.02 + 0.14, 2)
    right_side_g = round(total_g - left_side_g, 2)
    imbalance_g = round(abs(left_side_g - right_side_g), 2)

    weight_n = total_g * 9.81e-3
    hold_dry_n = 2.0 * env.pad_friction_mu * env.clamp_force_n * env.undercut_wedge_factor
    hold_wet_n = 2.0 * env.pad_friction_mu_wet * env.clamp_force_n * env.undercut_wedge_factor
    slip_safety = round(hold_dry_n / weight_n, 2)
    # Dynamic 4.5g head-whip / jogging impact safety factor on sweaty skin (without nape cord attached)
    wet_45g_safety = round(hold_wet_n / (4.5 * weight_n), 2)

    return {
        "cell_g": cell_g,
        "lenses_and_waveguide_g": lenses_g,
        "bridge_and_pads_g": bridge_g,
        "hud_engine_g": hud_g,
        "camera_module_g": cam_g,
        "pcb_and_ics_g": pcb_g,
        "frame_and_pods_g": shells_g,
        "left_half_g": left_side_g,
        "right_half_g": right_side_g,
        "lr_imbalance_g": imbalance_g,
        "total_g_estimate": total_g,
        "hold_force_n": round(hold_dry_n, 3),
        "hold_force_wet_n": round(hold_wet_n, 3),
        "weight_n": round(weight_n, 3),
        "slip_safety_factor": slip_safety,
        "wet_45g_shock_safety_factor": wet_45g_safety,
        "nape_cord_retention_n": 8.5,
    }
