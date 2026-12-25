"""Solid 3D CAD model of Vade lens (Envelope A HUD & Envelope B Vision) using build123d.

Models the exact rimless Morpheus / finger-piece torsion-spring pince-nez mechanism:
- Two 100% rimless panto-oval polycarbonate lenses (right lens carries JBD013 waveguide coupler)
- Rigid central titanium saddle bridge bar + lens screw anchor lugs + inner nasal flex spine
  (static 8-net PCB interconnect experiences ZERO dynamic bending!)
- Twin vertical pivot barrels (x = +-7.4 mm) with helical Elgiloy torsion coil springs
- Twin pinch-lever rocker arms with outer thumb/index paddles extending over the upper-inner lens
  corners (pinch to open pads from 7.6 mm to 19.0 mm; release to clamp onto nasal bridge)
- Twin parallel vertical translucent Shore 30A medical-silicone nose grip pads underneath the arch
- Compact Left (battery + nPM1304) and Right (nRF5340 + JBD013 + optional HM0360 camera) brow pods.

Exports:
- lens-{A,B}.step
- print-lens-dummy-{A,B}.stl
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
    """Rimless panto-oval polycarbonate lens slab along XY plane, thickness along Z."""
    sk = Ellipse(env.lens_width / 2, env.lens_height / 2)
    return extrude(sk, amount=env.lens_thickness / 2, both=True)


def _make_pod(l: float, w: float, t: float):
    b = Box(l, w, t)
    r = min(w, t) * 0.38
    return fillet(b.edges(), r)


def _make_morpheus_spring_clip(env):
    """3-point anatomical keystone + Morpheus torsion-spring pinch clip:
    rigid Ti saddle bar + soft upper nasion keystone cushion + lens screw lugs +
    twin vertical torsion-spring pinch levers + 12-deg undercut hydrophilic micro-cup pads."""
    piv_x = env.pivot_span / 2  # 7.4 mm

    # 1. Rigid sculpted central saddle bridge bar (spans between left & right lens anchor lugs)
    arch_pts = [
        (-10.4, 2.5, 0.7),
        (-5.2, 4.1, 1.1),
        (0.0, 4.7, 1.25),
        (+5.2, 4.1, 1.1),
        (+10.4, 2.5, 0.7),
    ]
    arch_path = Spline(arch_pts)
    arch_plane = Plane(origin=arch_path @ 0, z_dir=arch_path % 0)
    saddle_bar = sweep(arch_plane * Ellipse(1.25, env.bridge_arch_t / 2), path=arch_path)

    # Point 1 of 3-point keystone: soft contoured upper nasion saddle cushion nestled under central arch
    nasion_cushion = Pos(0.0, 3.0, 0.45) * fillet(Box(6.8, 2.2, 3.0).edges(), 0.85)

    parts = [saddle_bar, nasion_cushion]
    for side in (-1, +1):
        # 2. Rimless lens U-anchor lug + through-lens screw/acorn boss at (side * 11.4, 2.2)
        lug = Pos(side * 10.6, 2.3, 0.2) * fillet(Box(4.0, 2.6, 3.0).edges(), 0.5)
        screw_boss = Pos(side * 11.5, 2.1, 0.2) * Cylinder(1.15, 3.6)
        # Hairline inner-nasal static flex spine from lug up to brow pod (zero outer rim!)
        spine_pts = [
            (side * 9.8, 3.0, 0.2),
            (side * 10.6, 8.2, 0.2),
            (side * 13.8, 13.2, 0.2),
        ]
        spine_path = Spline(spine_pts)
        spine_plane = Plane(origin=spine_path @ 0, z_dir=spine_path % 0)
        flex_spine = sweep(spine_plane * Ellipse(0.75, 0.85), path=spine_path)

        # 3. Vertical pivot barrel + helical torsion spring stack at x = side * 7.4, y = 3.1
        pivot_pin = Pos(side * piv_x, 3.1, 1.0) * Rot(90, 0, 0) * Cylinder(1.15, 3.6)
        spring_coil = Pos(side * piv_x, 4.6, 1.0) * Rot(90, 0, 0) * Cylinder(1.45, 1.3)

        # 4. Pivoting pinch-lever rocker arm:
        paddle = (
            Pos(side * (piv_x + 3.4), 4.0, 1.85)
            * Rot(0, -side * 12, side * 14)
            * fillet(Box(7.2, 2.1, 1.15).edges(), 0.4)
        )
        arm_pts = [
            (side * piv_x, 2.4, 0.8),
            (side * (piv_x - 1.6), -0.4, 0.0),
            (side * (env.pad_gap_closed / 2 + 0.9), -3.2, -0.3),
        ]
        arm_path = Spline(arm_pts)
        arm_plane = Plane(origin=arm_path @ 0, z_dir=arm_path % 0)
        pad_arm = sweep(arm_plane * Ellipse(0.65, 0.75), path=arm_path)

        # 5. Points 2 & 3 of 3-point keystone: 12-deg posterior-undercut hydrophilic micro-cup Megol/TPE jaw
        pad_x = side * (env.pad_gap_closed / 2 + 0.85)
        gecko_pad = (
            Pos(pad_x, -3.4, -0.45)
            * Rot(0, side * 12, -side * 5)
            * fillet(Box(1.8, 9.4, 4.2).edges(), 0.75)
        )

        # 6. Flush outer-lens titanium NdFeB N52 magnetic micro-anchor for Ombraz-style flat nape sport cord
        #    Positioned at x = side * 50.6 mm (strictly inside overall_width = 104.0 mm -> +-52.0 mm!)
        cord_anchor = (
            Pos(side * 50.4, 1.6, 0.0)
            * fillet(Box(2.8, 3.6, 2.4).edges(), 0.75)
        )
        rx_boss = Pos(side * 4.2, 3.9, -0.55) * Cylinder(0.95, 1.1)
        parts.extend([lug, screw_boss, flex_spine, pivot_pin, spring_coil, paddle, pad_arm, gecko_pad, cord_anchor, rx_boss])

    clip = parts[0]
    for p in parts[1:]:
        clip = clip + p
    return clip


def build_eyewear(key: str):
    """Return (full_assembly_compound, one_piece_printable_dummy)."""
    env = ENVELOPES[key]
    parts = S.load_parts()
    cell = parts["cells"][env.cell_key]

    # Center-X of left and right rimless lenses so total width == env.overall_width (104.0 mm)
    lens_cx = env.overall_width / 2 - env.lens_width / 2  # 52.0 - 21.75 = 30.25 mm

    lens_l = Pos(-lens_cx, -1.6, 0) * _make_lens(env)
    lens_l.label = "left_rimless_lens"
    lens_r = Pos(+lens_cx, -1.6, 0) * _make_lens(env)
    lens_r.label = "right_rimless_lens_waveguide"

    pod_y = env.overall_height / 2 - max(env.left_pod_w, env.right_pod_w) / 2 - 0.5
    pod_l_cx = -(lens_cx - 3.2)
    pod_r_cx = +(lens_cx - 3.2)

    pod_l = Pos(pod_l_cx, pod_y, 0) * _make_pod(env.left_pod_l, env.left_pod_w, env.left_pod_t)
    pod_l.label = "left_power_pod"

    pod_r = Pos(pod_r_cx, pod_y, 0) * _make_pod(env.right_pod_l, env.right_pod_w, env.right_pod_t)
    pod_r.label = "right_compute_pod"

    spring_clip = _make_morpheus_spring_clip(env)
    spring_clip.label = "morpheus_torsion_spring_clip"

    children = [lens_l, lens_r, pod_l, pod_r, spring_clip]

    bat = Pos(pod_l_cx, pod_y, -0.8) * Box(cell["length"], cell["width"], cell["height"])
    bat.label = f"cell_{cell['mpn']}"
    hud = Pos(pod_r_cx - 4.0, pod_y - 0.5, 0.2) * Box(5.5, 4.5, 3.2)
    hud.label = "jbd013_micro_hud"
    children.extend([bat, hud])

    dummy = lens_l + lens_r + pod_l + pod_r + spring_clip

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
