"""Annotated SVG front-elevation drawings of Vade lens (Envelope A HUD & Envelope B Vision)."""
from . import stack as S
from .checks import envelope_report
from .params import ENVELOPES


def draw_front(key: str) -> str:
    env = ENVELOPES[key]
    rep = envelope_report(key)
    s = 4.6  # px per mm
    w, h = 560, 270
    cx, cy = w / 2, 145

    lens_rx = (env.lens_width / 2) * s
    lens_ry = (env.lens_height / 2) * s
    lens_dx = (env.bridge_gap_bottom / 2 + env.lens_width / 2 - 1.2) * s

    l_pod_w = env.left_pod_l * s
    l_pod_h = env.left_pod_w * s
    r_pod_w = env.right_pod_l * s
    r_pod_h = env.right_pod_w * s
    pod_y = cy - lens_ry - l_pod_h * 0.55

    cam_svg = ""
    if env.has_camera:
        cam_x = cx + lens_dx + r_pod_w * 0.34
        cam_y = pod_y + r_pod_h * 0.5
        cam_svg = (
            f'<circle cx="{cam_x:.1f}" cy="{cam_y:.1f}" r="8.5" fill="#111827" stroke="#dab87e" stroke-width="1.6"/>'
            f'<circle cx="{cam_x:.1f}" cy="{cam_y:.1f}" r="3.5" fill="#38bdf8"/>'
            f'<circle cx="{cam_x - 14:.1f}" cy="{cam_y:.1f}" r="3.0" fill="#fef08a" stroke="#ca8a04" stroke-width="1.2"/>'
            f'<text x="{cam_x - 8:.1f}" y="{pod_y - 8:.1f}" text-anchor="middle" font-family="sans-serif" font-size="9.5" fill="#92400e">'
            f'HM0360 Cam + Hardware Privacy LED</text>'
        )

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        f'<text x="18" y="24" font-family="sans-serif" font-size="13" font-weight="bold">'
        f'Vade lens — Envelope {key} ({env.variant.upper()}, {env.overall_width}×{env.overall_height}×{env.overall_thickness} mm, ~{rep["mass"]["total_g_estimate"]} g)</text>',
        # Left & right lenses (panto oval pince-nez)
        f'<ellipse cx="{cx - lens_dx:.1f}" cy="{cy:.1f}" rx="{lens_rx:.1f}" ry="{lens_ry:.1f}" fill="#e0f2fe" fill-opacity="0.45" stroke="#1e293b" stroke-width="2.2"/>',
        f'<ellipse cx="{cx + lens_dx:.1f}" cy="{cy:.1f}" rx="{lens_rx:.1f}" ry="{lens_ry:.1f}" fill="#e0f2fe" fill-opacity="0.45" stroke="#1e293b" stroke-width="2.2"/>',
        # Waveguide HUD zone in right lens (wearer's right eye = viewer's right here, rear view annotated)
        f'<rect x="{cx + lens_dx - 34:.1f}" y="{cy - 18:.1f}" width="68" height="32" rx="4" fill="#bbf7d0" fill-opacity="0.55" stroke="#16a34a" stroke-width="1.2" stroke-dasharray="4,3"/>',
        f'<text x="{cx + lens_dx:.1f}" y="{cy + 2:.1f}" text-anchor="middle" font-family="monospace" font-size="9" fill="#15803d">640×480 HUD</text>',
        # Superelastic Nitinol nasal spring arch + flex
        f'<path d="M {cx - 34:.1f} {cy - 22:.1f} Q {cx:.1f} {cy - 48:.1f} {cx + 34:.1f} {cy - 22:.1f}" fill="none" stroke="#334155" stroke-width="8" stroke-linecap="round"/>',
        f'<path d="M {cx - 34:.1f} {cy - 22:.1f} Q {cx:.1f} {cy - 48:.1f} {cx + 34:.1f} {cy - 22:.1f}" fill="none" stroke="#f59e0b" stroke-width="2" stroke-dasharray="4,3"/>',
        # Silicone nose pads
        f'<path d="M {cx - 30:.1f} {cy - 12:.1f} Q {cx - 24:.1f} {cy + 8:.1f} {cx - 34:.1f} {cy + 24:.1f}" fill="none" stroke="#64748b" stroke-width="6" stroke-linecap="round"/>',
        f'<path d="M {cx + 30:.1f} {cy - 12:.1f} Q {cx + 24:.1f} {cy + 8:.1f} {cx + 34:.1f} {cy + 24:.1f}" fill="none" stroke="#64748b" stroke-width="6" stroke-linecap="round"/>',
        # Left Brow Pod (Power + Cell + 3 charging pads)
        f'<rect x="{cx - lens_dx - l_pod_w / 2:.1f}" y="{pod_y:.1f}" width="{l_pod_w:.1f}" height="{l_pod_h:.1f}" rx="10" fill="#1e293b" stroke="#0f172a" stroke-width="1.5"/>',
        f'<text x="{cx - lens_dx:.1f}" y="{pod_y + l_pod_h / 2 + 3.5:.1f}" text-anchor="middle" font-family="sans-serif" font-size="9.5" fill="#f8fafc">Cell {rep["cell"]["capacity_mah"]}mAh + nPM1304</text>',
        # Right Brow Pod (nRF5340 + JBD013 HUD + optional Camera)
        f'<rect x="{cx + lens_dx - r_pod_w / 2:.1f}" y="{pod_y:.1f}" width="{r_pod_w:.1f}" height="{r_pod_h:.1f}" rx="10" fill="#1e293b" stroke="#0f172a" stroke-width="1.5"/>',
        f'<text x="{cx + lens_dx - (16 if env.has_camera else 0):.1f}" y="{pod_y + r_pod_h / 2 + 3.5:.1f}" text-anchor="middle" font-family="sans-serif" font-size="9.5" fill="#f8fafc">nRF5340 + JBD013</text>',
        cam_svg,
        # Footer annotations
        f'<text x="{cx:.1f}" y="{h - 28}" text-anchor="middle" font-family="sans-serif" font-size="10.5" fill="#334155">'
        f'NiTi nasal spring ({env.clamp_force_n} N clamp, slip safety {rep["mass"]["slip_safety_factor"]}×) · L/R balance: {rep["mass"]["left_half_g"]} g / {rep["mass"]["right_half_g"]} g</text>',
        f'<text x="{cx:.1f}" y="{h - 11}" text-anchor="middle" font-family="sans-serif" font-size="10" fill="#64748b">'
        f'3× GND-VBUS-GND rear pads dock flat in Vade Hub (106 × 39.5 × 8.6 mm bay)</text>',
        '</svg>',
    ]
    return "\n".join(svg)


if __name__ == "__main__":
    out = S.ROOT / "mechanical" / "out"
    out.mkdir(parents=True, exist_ok=True)
    for key in ENVELOPES:
        p = out / f"front-{key}.svg"
        p.write_text(draw_front(key))
        print(f"wrote {p.relative_to(S.ROOT)}")
