"""Solid 3D CAD model of Vade lens (both Envelope A HUD and Envelope B Vision) using build123d.

Exports:
- lens-{A,B}.step:              full assembly with lenses, Nitinol bridge, nose pads, brow pods, cell, and optics
- print-lens-dummy-{A,B}.stl:   one-piece ergonomic pince-nez dummy to test nasal comfort & retention
"""
from build123d import (
    Axis,
    Box,
    Compound,
    Cylinder,
    Ellipse,
    Plane,
    Pos,
    Rot,
    Spline,
    export_step,
    export_stl,
    extrude,
    fillet,
    sweep,
)

from . import stack as S
from .params import ENVELOPES


def _make_lens(env):
    """Panto-oval polycarbonate lens slab along XY plane, thickness along Z."""
    sk = Ellipse(env.lens_width / 2, env.lens_height / 2)
    slab = extrude(sk, amount=env.lens_thickness, both=True)
    slab = Pos(0, 0, 0) * slab
    return slab


def _make_pod(l: float, w: float, t: float):
    b = Box(l, w, t)
    r = min(w, t) * 0.38
    return fillet(b.edges(), r)


def _make_bridge_arch(env):
    """Swept Nitinol + silicone nasal spring arch joining left and right rims."""
    span_x = env.bridge_gap_top / 2 + 3.5
    pts = [
        (-span_x, 5.5, 0.0),
        (-span_x * 0.55, 9.2, 0.4),
        (0.0, 10.6, 0.6),
        (+span_x * 0.55, 9.2, 0.4),
        (+span_x, 5.5, 0.0),
    ]
    path = Spline(pts)
    plane = Plane(origin=path @ 0, z_dir=path % 0)
    prof = plane * Ellipse(1.9, env.bridge_arch_t / 2)
    return sweep(prof, path=path)


def _make_nose_pad(side: int, env):
    """Contoured medical-silicone gripping pad on inner nasal rim (side = -1 or +1)."""
    x0 = side * (env.bridge_gap_top / 2 + 0.9)
    x1 = side * (env.bridge_gap_bottom / 2 - 0.6)
    pts = [
        (x0, 4.0, -0.4),
        (side * (abs(x0) - 0.7), -1.0, -0.8),
        (x1, -7.0, -0.5),
    ]
    path = Spline(pts)
    plane = Plane(origin=path @ 0, z_dir=path % 0)
    prof = plane * Ellipse(1.3, 2.2)
    return sweep(prof, path=path)


def build_eyewear(key: str):
    """Return (full_assembly_compound, one_piece_printable_dummy)."""
    env = ENVELOPES[key]
    parts = S.load_parts()
    cell = parts["cells"][env.cell_key]

    # Center-X of left and right lenses so total width == env.overall_width (104.0 mm)
    rim_margin = 1.2
    lens_cx = env.overall_width / 2 - rim_margin - env.lens_width / 2

    # Thin upper & inner TR90 frame rims holding the lenses
    rim_l_outer = Pos(-lens_cx, -1.2, 0) * extrude(
        Ellipse(env.lens_width / 2 + rim_margin, env.lens_height / 2 + rim_margin),
        amount=1.3,
        both=True,
    )
    rim_l_cut = Pos(-lens_cx, -1.2, 0) * extrude(
        Ellipse(env.lens_width / 2 - 0.6, env.lens_height / 2 - 0.6),
        amount=2.5,
        both=True,
    )
    rim_l = rim_l_outer - rim_l_cut
    rim_l.label = "left_rim"

    rim_r_outer = Pos(+lens_cx, -1.2, 0) * extrude(
        Ellipse(env.lens_width / 2 + rim_margin, env.lens_height / 2 + rim_margin),
        amount=1.3,
        both=True,
    )
    rim_r_cut = Pos(+lens_cx, -1.2, 0) * extrude(
        Ellipse(env.lens_width / 2 - 0.6, env.lens_height / 2 - 0.6),
        amount=2.5,
        both=True,
    )
    rim_r = rim_r_outer - rim_r_cut
    rim_r.label = "right_rim"

    lens_l = Pos(-lens_cx, -1.2, 0) * _make_lens(env)
    lens_l.label = "left_lens"
    lens_r = Pos(+lens_cx, -1.2, 0) * _make_lens(env)
    lens_r.label = "right_lens_waveguide"

    # Left & Right Brow Pods positioned at top of lenses so overall Y height ~= env.overall_height
    pod_y = env.overall_height / 2 - max(env.left_pod_w, env.right_pod_w) / 2 - 0.6
    # Shift pods slightly toward bridge so they stay cleanly inside overall X envelope
    pod_l_cx = -(lens_cx - 2.0)
    pod_r_cx = +(lens_cx - 2.0)

    pod_l = Pos(pod_l_cx, pod_y, 0) * _make_pod(env.left_pod_l, env.left_pod_w, env.left_pod_t)
    pod_l.label = "left_power_pod"

    pod_r = Pos(pod_r_cx, pod_y, 0) * _make_pod(env.right_pod_l, env.right_pod_w, env.right_pod_t)
    pod_r.label = "right_compute_pod"

    bridge = _make_bridge_arch(env)
    bridge.label = "nitinol_bridge"
    pad_l = _make_nose_pad(-1, env)
    pad_l.label = "left_nose_pad"
    pad_r = _make_nose_pad(+1, env)
    pad_r.label = "right_nose_pad"

    children = [rim_l, rim_r, lens_l, lens_r, pod_l, pod_r, bridge, pad_l, pad_r]

    # Internal battery in Left Brow Pod + HUD engine in Right Brow Pod
    bat = Pos(pod_l_cx, pod_y, -0.8) * Box(cell["length"], cell["width"], cell["height"])
    bat.label = f"cell_{cell['mpn']}"
    hud = Pos(pod_r_cx - 4.0, pod_y - 0.5, 0.2) * Box(5.5, 4.5, 3.2)
    hud.label = "jbd013_micro_hud"
    children.extend([bat, hud])

    dummy = rim_l + rim_r + lens_l + lens_r + pod_l + pod_r + bridge + pad_l + pad_r

    if env.has_camera:
        cam_barrel = Pos(pod_r_cx + env.right_pod_l * 0.30, pod_y, env.right_pod_t / 2 - 0.75) * Cylinder(2.3, 1.4)
        cam_barrel.label = "hm0360_camera_lens"
        children.append(cam_barrel)
        dummy = dummy + cam_barrel

    dummy.label = f"vade-lens-dummy-{key}"
    asm = Compound(label=f"vade-lens-{key}", children=children)
    return asm, dummy


if __name__ == "__main__":
    out = S.ROOT / "mechanical" / "out"
    out.mkdir(parents=True, exist_ok=True)
    for key in ENVELOPES:
        asm, dummy = build_eyewear(key)
        export_step(asm, str(out / f"lens-{key}.step"))
        export_stl(dummy, str(out / f"print-lens-dummy-{key}.stl"))
        bb = dummy.bounding_box().size
        print(f"lens-{key}.step + print-lens-dummy-{key}.stl: "
              f"envelope {bb.X:.1f} x {bb.Y:.1f} x {bb.Z:.1f} mm")
