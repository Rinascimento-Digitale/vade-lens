"""Annotated SVG front-elevation drawings of Vade lens (Morpheus finger-piece torsion-spring pince-nez)."""
from . import stack as S
from .checks import envelope_report
from .params import ENVELOPES


def draw_front(key: str) -> str:
    env = ENVELOPES[key]
    rep = envelope_report(key)
    s = 4.6  # px per mm
    w, h = 560, 275
    cx, cy = w / 2, 146

    lens_rx = (env.lens_width / 2) * s
    lens_ry = (env.lens_height / 2) * s
    lens_dx = (env.overall_width / 2 - env.lens_width / 2) * s

    l_pod_w = env.left_pod_l * s
    l_pod_h = env.left_pod_w * s
    r_pod_w = env.right_pod_l * s
    r_pod_h = env.right_pod_w * s
    pod_cx_off = lens_dx - 3.2 * s
    pod_y = cy - lens_ry - l_pod_h * 0.48

    piv_dx = (env.pivot_span / 2) * s
    pad_dx = (env.pad_gap_closed / 2 + 0.85) * s

    cam_svg = ""
    if env.has_camera:
        cam_x = cx + pod_cx_off + r_pod_w * 0.32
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
        f'<text x="18" y="23" font-family="sans-serif" font-size="13" font-weight="bold">'
        f'Vade lens — Envelope {key} ({env.variant.upper()}, {env.overall_width}×{env.overall_height}×{env.overall_thickness} mm, ~{rep["mass"]["total_g_estimate"]} g)</text>',

        # 100% Rimless photochromic panto-oval lenses (86% VLT clear indoors -> 18% VLT dark slate outdoors)
        f'<defs><linearGradient id="photochromic" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="#475569" stop-opacity="0.34"/>'
        f'<stop offset="55%" stop-color="#94a3b8" stop-opacity="0.22"/>'
        f'<stop offset="100%" stop-color="#e0f2fe" stop-opacity="0.38"/></linearGradient></defs>',
        f'<ellipse cx="{cx - lens_dx:.1f}" cy="{cy:.1f}" rx="{lens_rx:.1f}" ry="{lens_ry:.1f}" fill="url(#photochromic)" stroke="#475569" stroke-width="1.3"/>',
        f'<ellipse cx="{cx + lens_dx:.1f}" cy="{cy:.1f}" rx="{lens_rx:.1f}" ry="{lens_ry:.1f}" fill="url(#photochromic)" stroke="#475569" stroke-width="1.3"/>',
        # Flush outer-edge NdFeB N52 magnetic micro-anchors for detachable Ombraz-style flat nape sport cord
        f'<rect x="{cx - lens_dx - lens_rx - 2.5:.1f}" y="{cy - 14:.1f}" width="7.5" height="14" rx="3" fill="#334155" stroke="#0f172a" stroke-width="1.2"/>',
        f'<circle cx="{cx - lens_dx - lens_rx + 1.2:.1f}" cy="{cy - 7:.1f}" r="1.9" fill="#dab87e"/>',
        f'<rect x="{cx + lens_dx + lens_rx - 5.0:.1f}" y="{cy - 14:.1f}" width="7.5" height="14" rx="3" fill="#334155" stroke="#0f172a" stroke-width="1.2"/>',
        f'<circle cx="{cx + lens_dx + lens_rx - 1.2:.1f}" cy="{cy - 7:.1f}" r="1.9" fill="#dab87e"/>',

        # Hairline inner-nasal static flex spine routing 8-net bus from bridge lugs up to brow pods
        f'<path d="M {cx - 10.2 * s:.1f} {cy - 16:.1f} Q {cx - 10.8 * s:.1f} {cy - 42:.1f} {cx - 14.5 * s:.1f} {pod_y + l_pod_h:.1f}" fill="none" stroke="#475569" stroke-width="2.4"/>',
        f'<path d="M {cx + 10.2 * s:.1f} {cy - 16:.1f} Q {cx + 10.8 * s:.1f} {cy - 42:.1f} {cx + 14.5 * s:.1f} {pod_y + r_pod_h:.1f}" fill="none" stroke="#475569" stroke-width="2.4"/>',

        # Waveguide HUD zone in right lens
        f'<rect x="{cx + lens_dx - 34:.1f}" y="{cy - 18:.1f}" width="68" height="32" rx="4" fill="#bbf7d0" fill-opacity="0.55" stroke="#16a34a" stroke-width="1.2" stroke-dasharray="4,3"/>',
        f'<text x="{cx + lens_dx:.1f}" y="{cy + 2:.1f}" text-anchor="middle" font-family="monospace" font-size="9" fill="#15803d">640×480 HUD</text>',

        # 3-Point Keystone + Morpheus Torsion-Spring Nasal Clip Assembly:
        # Point 1: Soft upper nasion keystone saddle cushion under central arch (absorbs vertical running bounce)
        f'<path d="M {cx - 15:.1f} {cy - 17:.1f} Q {cx:.1f} {cy - 24:.1f} {cx + 15:.1f} {cy - 17:.1f}" fill="none" stroke="#94a3b8" stroke-width="6.2" stroke-linecap="round"/>',
        # Points 2 & 3: 12-deg undercut hydrophilic micro-cup Megol/gecko grip pads (7.6 mm resting gap)
        f'<rect x="{cx - pad_dx - 4.2:.1f}" y="{cy - 4:.1f}" width="8.4" height="41" rx="4" fill="#cbd5e1" fill-opacity="0.82" stroke="#475569" stroke-width="1.4"/>',
        f'<rect x="{cx + pad_dx - 4.2:.1f}" y="{cy - 4:.1f}" width="8.4" height="41" rx="4" fill="#cbd5e1" fill-opacity="0.82" stroke="#475569" stroke-width="1.4"/>',
        # Inner pad carrier arms from pivot barrels to vertical pads
        f'<path d="M {cx - piv_dx:.1f} {cy - 18:.1f} Q {cx - piv_dx + 6:.1f} {cy - 4:.1f} {cx - pad_dx:.1f} {cy + 8:.1f}" fill="none" stroke="#1e293b" stroke-width="3.2" stroke-linecap="round"/>',
        f'<path d="M {cx + piv_dx:.1f} {cy - 18:.1f} Q {cx + piv_dx - 6:.1f} {cy - 4:.1f} {cx + pad_dx:.1f} {cy + 8:.1f}" fill="none" stroke="#1e293b" stroke-width="3.2" stroke-linecap="round"/>',
        # 2. Rigid central titanium saddle bridge bar + static 8-net flex trace dashed line
        f'<path d="M {cx - 10.8 * s:.1f} {cy - 16:.1f} Q {cx:.1f} {cy - 31:.1f} {cx + 10.8 * s:.1f} {cy - 16:.1f}" fill="none" stroke="#0f172a" stroke-width="7.5" stroke-linecap="round"/>',
        f'<path d="M {cx - 10.8 * s:.1f} {cy - 16:.1f} Q {cx:.1f} {cy - 31:.1f} {cx + 10.8 * s:.1f} {cy - 16:.1f}" fill="none" stroke="#f59e0b" stroke-width="1.8" stroke-dasharray="3,3"/>',
        # 3. Through-lens anchor lugs + silver screw/acorn bosses
        f'<circle cx="{cx - 11.5 * s:.1f}" cy="{cy - 13:.1f}" r="4.2" fill="#e2e8f0" stroke="#0f172a" stroke-width="1.4"/>',
        f'<circle cx="{cx + 11.5 * s:.1f}" cy="{cy - 13:.1f}" r="4.2" fill="#e2e8f0" stroke="#0f172a" stroke-width="1.4"/>',
        # 4. Vertical pivot barrels + helical torsion spring coils + angled outer thumb-pinch lever paddles!
        f'<line x1="{cx - piv_dx:.1f}" y1="{cy - 20:.1f}" x2="{cx - piv_dx - 29:.1f}" y2="{cy - 27:.1f}" stroke="#0f172a" stroke-width="5.5" stroke-linecap="round"/>',
        f'<line x1="{cx + piv_dx:.1f}" y1="{cy - 20:.1f}" x2="{cx + piv_dx + 29:.1f}" y2="{cy - 27:.1f}" stroke="#0f172a" stroke-width="5.5" stroke-linecap="round"/>',
        f'<circle cx="{cx - piv_dx:.1f}" cy="{cy - 21:.1f}" r="4.5" fill="#475569" stroke="#0f172a" stroke-width="1.4"/>',
        f'<circle cx="{cx + piv_dx:.1f}" cy="{cy - 21:.1f}" r="4.5" fill="#475569" stroke="#0f172a" stroke-width="1.4"/>',

        # Left Brow Pod (Power + Cell + 3 charging pads)
        f'<rect x="{cx - pod_cx_off - l_pod_w / 2:.1f}" y="{pod_y:.1f}" width="{l_pod_w:.1f}" height="{l_pod_h:.1f}" rx="10" fill="#1e293b" stroke="#0f172a" stroke-width="1.5"/>',
        f'<text x="{cx - pod_cx_off:.1f}" y="{pod_y + l_pod_h / 2 + 3.5:.1f}" text-anchor="middle" font-family="sans-serif" font-size="9.5" fill="#f8fafc">Cell {rep["cell"]["capacity_mah"]}mAh + nPM1304</text>',
        # Right Brow Pod (nRF5340 + JBD013 HUD + optional Camera)
        f'<rect x="{cx + pod_cx_off - r_pod_w / 2:.1f}" y="{pod_y:.1f}" width="{r_pod_w:.1f}" height="{r_pod_h:.1f}" rx="10" fill="#1e293b" stroke="#0f172a" stroke-width="1.5"/>',
        f'<text x="{cx + pod_cx_off - (16 if env.has_camera else 0):.1f}" y="{pod_y + r_pod_h / 2 + 3.5:.1f}" text-anchor="middle" font-family="sans-serif" font-size="9.5" fill="#f8fafc">nRF5340 + JBD013</text>',
        cam_svg,

        f'<text x="{cx:.1f}" y="{h - 28}" text-anchor="middle" font-family="sans-serif" font-size="10.0" fill="#334155">'
        f'3-point keystone + Morpheus torsion clip (dry {rep["mass"]["slip_safety_factor"]}×, 4.5g wet-sweat {rep["mass"]["wet_45g_shock_safety_factor"]}×) · Outer magnetic nape-cord lugs</text>',
        f'<text x="{cx:.1f}" y="{h - 11}" text-anchor="middle" font-family="sans-serif" font-size="9.8" fill="#64748b">'
        f'Photochromic rimless lenses (86→18% VLT) + magnetic Rx insert mount · 3× GND-VBUS-GND pads dock flat in Vade Hub</text>',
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
