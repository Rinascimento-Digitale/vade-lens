"""Generate calibrated 3D-printable Morpheus clip-on & standalone ballast STL kit for Vade lens.

Lets you test real 2-hour nasal comfort, 4.5g jogging stability, and pocket fit for ~15 EUR before
fabricating rigid-flex PCBs, by combining an off-the-shelf rimless Morpheus pince-nez (~7.2 g, e.g.
matrix-brillen.nl) with calibrated 3D-printed PLA brow pods ballasted using standard M3 stainless
hex nuts (DIN 934, 0.38 g each) + a molded soft silicone nasion keystone cushion!

Outputs in mechanical/out/proto-kit/:
- proto-morpheus-clipon-pod-L.stl          (snaps onto left Morpheus lens top edge + M3 nut pockets)
- proto-morpheus-clipon-pod-R-hud.stl      (Variant A right pod + M3 nut pockets -> total ~10.1 g)
- proto-morpheus-clipon-pod-R-vision.stl   (Variant B right pod + camera barrel + M3 nut pockets -> ~11.5 g)
- proto-nasion-keystone-clip.stl           (soft TPU / silicone-lined upper nasion saddle clip for Morpheus bar)
- calibration-manifest.json
"""
import json
import sys
from pathlib import Path

from build123d import Box, Cylinder, Pos, Rot, export_stl, fillet

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from mechanical.lens_mech.checks import envelope_report  # noqa: E402
from mechanical.lens_mech.params import ENVELOPES  # noqa: E402

PLA_SOLID_G_CM3 = 1.15      # thin-walled small part printed at 100% perimeters
M3_NUT_G = 0.38             # standard DIN 934 M3 stainless hex nut (5.5 mm AF, ~6.35 mm across corners, 2.4 mm thick)
STOCK_MORPHEUS_G = 7.20     # typical rimless Morpheus pince-nez frame + polycarbonate lenses


def _make_clipon_pod(l: float, w: float, t: float, n_nuts: int, has_camera: bool = False):
    """Brow pod shell with bottom 1.55 mm lens-rim clamp groove and top press-fit M3 hex-nut ballast wells."""
    body = fillet(Box(l, w, t).edges(), min(w, t) * 0.36)
    if has_camera:
        body = body + Pos(l * 0.30, 0.0, t / 2 - 0.65) * Cylinder(2.3, 1.4)

    # Bottom slot (1.55 mm wide x 2.6 mm deep) slips onto the top edge of a real rimless Morpheus lens
    lens_slot = Pos(0.0, -w / 2 + 1.2, 0.0) * Box(l - 4.0, 2.6, 1.55)
    body = body - lens_slot

    # Rear press-fit cylindrical wells (Ø6.45 mm x 2.55 mm deep) accepting standard DIN 934 M3 hex nuts flush
    if n_nuts > 0:
        span = min(l - 9.0, (n_nuts - 1) * 7.0)
        for i in range(n_nuts):
            nx = -span / 2 + (i * span / max(1, n_nuts - 1)) if n_nuts > 1 else 0.0
            nut_well = Pos(nx, 0.8, -t / 2 + 1.2) * Cylinder(3.23, 2.6)
            body = body - nut_well
    return body


def _make_nasion_saddle_clip():
    """Snap-on saddle cushion carrier for the central Morpheus bridge bar (print in flexible TPU 85A/95A
    or line underside with 1.5 mm medical silicone tape to test 3-point nasion keystone running lock)."""
    pad = fillet(Box(8.4, 3.8, 4.2).edges(), 1.1)
    bar_snap = Pos(0.0, +1.0, 0.0) * Rot(0, 90, 0) * Cylinder(1.55, 9.0)
    snap_mouth = Pos(0.0, +2.0, 0.0) * Box(9.0, 1.6, 2.2)
    return pad - bar_snap - snap_mouth


def main():
    out = ROOT / "mechanical" / "out" / "proto-kit"
    out.mkdir(parents=True, exist_ok=True)

    env_a, env_b = ENVELOPES["A"], ENVELOPES["B"]
    rep_a, rep_b = envelope_report("A"), envelope_report("B")

    pod_l = _make_clipon_pod(env_a.left_pod_l, env_a.left_pod_w, env_a.left_pod_t, n_nuts=1, has_camera=False)
    pod_r_a = _make_clipon_pod(env_a.right_pod_l, env_a.right_pod_w, env_a.right_pod_t, n_nuts=1, has_camera=False)
    pod_r_b = _make_clipon_pod(env_b.right_pod_l, env_b.right_pod_w, env_b.right_pod_t, n_nuts=3, has_camera=True)
    nasion = _make_nasion_saddle_clip()

    export_stl(pod_l, str(out / "proto-morpheus-clipon-pod-L.stl"))
    export_stl(pod_r_a, str(out / "proto-morpheus-clipon-pod-R-hud.stl"))
    export_stl(pod_r_b, str(out / "proto-morpheus-clipon-pod-R-vision.stl"))
    export_stl(nasion, str(out / "proto-nasion-keystone-clip.stl"))

    g_l = round((pod_l.volume / 1000.0) * PLA_SOLID_G_CM3, 2)
    g_ra = round((pod_r_a.volume / 1000.0) * PLA_SOLID_G_CM3, 2)
    g_rb = round((pod_r_b.volume / 1000.0) * PLA_SOLID_G_CM3, 2)
    g_nas = round((nasion.volume / 1000.0) * 1.18, 2)

    tot_a = round(STOCK_MORPHEUS_G + g_l + g_ra + g_nas + 2 * M3_NUT_G, 2)
    tot_b = round(STOCK_MORPHEUS_G + g_l + g_rb + g_nas + 4 * M3_NUT_G, 2)

    manifest = {
        "base_morpheus_frame_assumed_g": STOCK_MORPHEUS_G,
        "m3_hex_nut_din934_g": M3_NUT_G,
        "nasion_keystone_clip_tpu_g": g_nas,
        "variant_A_hud": {
            "target_g": rep_a["mass"]["total_g_estimate"],
            "pod_L_pla_g": g_l,
            "pod_R_pla_g": g_ra,
            "m3_nuts_L_plus_R": [1, 1],
            "assembled_total_g": tot_a,
        },
        "variant_B_vision": {
            "target_g": rep_b["mass"]["total_g_estimate"],
            "pod_L_pla_g": g_l,
            "pod_R_pla_g": g_rb,
            "m3_nuts_L_plus_R": [1, 3],
            "assembled_total_g": tot_b,
        },
    }
    (out / "calibration-manifest.json").write_text(json.dumps(manifest, indent=2))
    print(f"proto-kit written: Variant A assembled ~{tot_a} g (target {rep_a['mass']['total_g_estimate']} g), "
          f"Variant B assembled ~{tot_b} g (target {rep_b['mass']['total_g_estimate']} g)")


if __name__ == "__main__":
    main()
