"""Generate view.html: interactive 3D STL preview (switching between Variant A HUD and Variant B Vision),
SVG front drawings, unrolled rigid-flex PCB floorplan, and BOM."""
import csv
import json
import math
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from mechanical.lens_mech.checks import full_report  # noqa: E402


def load_stl_triangles(path: Path, cell_mm: float = 1.2) -> list[list[float]]:
    data = path.read_bytes()
    n = struct.unpack_from("<I", data, 80)[0]
    clusters: dict[tuple[int, int, int], list[float]] = {}
    raw_tris = []
    inv = 1.0 / cell_mm
    for i in range(n):
        vals = struct.unpack_from("<12f", data, 84 + i * 50)
        pts = [(vals[3], vals[4], vals[5]), (vals[6], vals[7], vals[8]), (vals[9], vals[10], vals[11])]
        keys = []
        for x, y, z in pts:
            k = (int(round(x * inv)), int(round(y * inv)), int(round(z * inv)))
            acc = clusters.get(k)
            if acc is None:
                clusters[k] = [x, y, z, 1.0]
            else:
                acc[0] += x; acc[1] += y; acc[2] += z; acc[3] += 1.0
            keys.append(k)
        if keys[0] != keys[1] and keys[1] != keys[2] and keys[0] != keys[2]:
            raw_tris.append((keys[0], keys[1], keys[2]))
    means = {k: (v[0] / v[3], v[1] / v[3], v[2] / v[3]) for k, v in clusters.items()}
    seen, tris = set(), []
    for k1, k2, k3 in raw_tris:
        sig = tuple(sorted((k1, k2, k3)))
        if sig in seen:
            continue
        seen.add(sig)
        p1, p2, p3 = means[k1], means[k2], means[k3]
        ux, uy, uz = p2[0] - p1[0], p2[1] - p1[1], p2[2] - p1[2]
        vx, vy, vz = p3[0] - p1[0], p3[1] - p1[1], p3[2] - p1[2]
        nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
        ln = math.hypot(nx, ny, nz)
        if ln > 1e-6:
            tris.append([round(nx / ln, 2), round(ny / ln, 2), round(nz / ln, 2),
                         round(p1[0], 2), round(p1[1], 2), round(p1[2], 2),
                         round(p2[0], 2), round(p2[1], 2), round(p2[2], 2),
                         round(p3[0], 2), round(p3[1], 2), round(p3[2], 2)])
    return tris


def main():
    rep = full_report()
    tris_a = load_stl_triangles(ROOT / "mechanical" / "out" / "print-lens-dummy-A.stl")
    tris_b = load_stl_triangles(ROOT / "mechanical" / "out" / "print-lens-dummy-B.stl")
    svg_a = (ROOT / "mechanical" / "out" / "front-A.svg").read_text()
    svg_b = (ROOT / "mechanical" / "out" / "front-B.svg").read_text()
    board_svg = (ROOT / "electrical" / "out" / "board-plan.svg").read_text()

    with (ROOT / "electrical" / "out" / "bom.csv").open() as f:
        bom_rows = list(csv.DictReader(f))
    bom_html = "".join(
        f"<tr><td><code>{r['References']}</code></td><td>{r['Quantity']}</td>"
        f"<td><strong>{r['Value']}</strong></td><td>{r['Manufacturer']} {r['Part number']}</td>"
        f"<td>{r['Package']}</td><td>{r['Notes']}</td></tr>"
        for r in bom_rows
    )
    ea, eb = rep["envelopes"]["A"], rep["envelopes"]["B"]

    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Vade lens (Vide) — Hardware preview</title>
<style>
:root {{ --bg:#0c2437; --ink:#e8eef3; --muted:#9eb4c6; --line:rgba(218,184,126,0.24); --gold:#dab87e; --cyan:#6cc7e8; --card:#112e45; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; background:var(--bg); color:var(--ink); font:15px/1.55 system-ui,sans-serif; }}
main {{ max-width:1120px; margin:0 auto; padding:28px 18px 60px; }}
h1 {{ font-size:26px; margin:0 0 6px; color:var(--gold); }}
.sub {{ color:var(--muted); margin:0 0 24px; }}
h2 {{ font-size:13px; text-transform:uppercase; letter-spacing:0.08em; color:var(--cyan); margin:34px 0 12px; border-top:1px solid var(--line); padding-top:14px; }}
.cards {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:12px; margin-bottom:20px; }}
.card {{ background:var(--card); border:1px solid var(--line); border-radius:10px; padding:14px 16px; }}
.card .k {{ font-size:12px; text-transform:uppercase; color:var(--muted); }}
.card .v {{ font-size:22px; font-weight:650; margin-top:2px; color:var(--gold); }}
.card .d {{ font-size:13px; color:var(--muted); margin-top:4px; }}
.viewer-wrap {{ background:var(--card); border:1px solid var(--line); border-radius:12px; padding:14px; }}
canvas {{ width:100%; height:400px; display:block; border-radius:8px; cursor:grab; background:radial-gradient(circle at 50% 40%, #163954, #081a28); }}
.controls {{ display:flex; flex-wrap:wrap; gap:10px; align-items:center; margin-top:10px; font-size:13px; color:var(--muted); }}
button {{ background:#081a28; color:var(--ink); border:1px solid var(--line); border-radius:6px; padding:5px 10px; cursor:pointer; font:inherit; }}
button.active, button:hover {{ border-color:var(--gold); color:var(--gold); }}
.grid2 {{ display:grid; grid-template-columns:1fr 1fr; gap:14px; }}
@media (max-width:780px) {{ .grid2 {{ grid-template-columns:1fr; }} }}
figure {{ margin:0; background:var(--card); border:1px solid var(--line); border-radius:10px; padding:12px; }}
figure svg {{ width:100%; height:auto; display:block; border-radius:6px; }}
figcaption {{ font-size:13px; color:var(--muted); margin-top:8px; text-align:center; }}
table {{ width:100%; border-collapse:collapse; font-size:13px; background:var(--card); border:1px solid var(--line); }}
th, td {{ text-align:left; padding:7px 10px; border-bottom:1px solid var(--line); vertical-align:top; }}
th {{ font-size:11px; text-transform:uppercase; color:var(--cyan); }}
</style>
</head>
<body>
<main>
  <h1>Vade lens (Vide) — Pince-nez micro-HUD eyewear</h1>
  <p class="sub">Temple-less Morpheus-style rimless finger-piece torsion-spring pinch clip · Two variants on one 6-layer rigid-flex PCB: <strong>A (HUD-only, ~{ea['mass']['total_g_estimate']} g)</strong> and <strong>B (HUD + HM0360 SPI camera + hardware-wired privacy LED, ~{eb['mass']['total_g_estimate']} g)</strong>.</p>
  <div class="cards">
    <div class="card"><div class="k">Flat envelope</div><div class="v">104 × 38 × 7.4–7.8 mm</div><div class="d">Docks flat in Vade Hub upper bay</div></div>
    <div class="card"><div class="k">Mass on nose</div><div class="v">{ea['mass']['total_g_estimate']} g (A) · {eb['mass']['total_g_estimate']} g (B)</div><div class="d">Static slip safety {ea['mass']['slip_safety_factor']}× weight</div></div>
    <div class="card"><div class="k">Optics &amp; Privacy</div><div class="v">JBD013 640×480</div><div class="d">Variant B: front LED hard-wired on VCAM_SW</div></div>
    <div class="card"><div class="k">Unified charging</div><div class="v">GND-VBUS-GND</div><div class="d">Same 3× 5 V pads as Manent Ring &amp; Clip</div></div>
  </div>

  <h2>Interactive 3D model (CAD mesh from build123d)</h2>
  <div class="viewer-wrap">
    <canvas id="c"></canvas>
    <div class="controls">
      <button id="btnA" class="active" onclick="setModel('A')">Variant A · HUD-only ({ea['mass']['total_g_estimate']} g)</button>
      <button id="btnB" onclick="setModel('B')">Variant B · HUD + Camera ({eb['mass']['total_g_estimate']} g)</button>
      <button onclick="setView(0.25, -0.45)">3/4 view</button>
      <button onclick="setView(0, 0)">Front</button>
      <button onclick="setView(Math.PI/2, 0)">Top (7.4 mm thin)</button>
      <label><input type="checkbox" id="spin" checked> Auto-rotate</label>
    </div>
  </div>

  <h2>Variants: Envelope A (HUD) vs Envelope B (HUD + Camera)</h2>
  <div class="grid2">
    <figure>{svg_a}<figcaption>Envelope A: monochrome micro-HUD only, zero camera</figcaption></figure>
    <figure>{svg_b}<figcaption>Envelope B: micro-HUD + HM0360 SPI sensor + VCAM_SW hardware privacy LED</figcaption></figure>
  </div>

  <h2>Unrolled 6-layer rigid-flex PCB floorplan</h2>
  <figure>{board_svg}<figcaption>Left Power Pod (cell + nPM1304) ↔ Nasal Bridge Flex (8 traces) ↔ Right Compute &amp; Optics Pod</figcaption></figure>

  <h2>Bill of materials (BOM · {len(bom_rows)} lines)</h2>
  <div style="overflow-x:auto">
  <table>
    <thead><tr><th>Ref</th><th>Qty</th><th>Value</th><th>Part</th><th>Package</th><th>Notes</th></tr></thead>
    <tbody>{bom_html}</tbody>
  </table>
  </div>
</main>
<script>
const MODELS = {{ A: {json.dumps(tris_a)}, B: {json.dumps(tris_b)} }};
let cur = 'A', rx = 0.25, ry = -0.45, zoom = 5.4, drag = false, lx = 0, ly = 0;
const canvas = document.getElementById('c'), ctx = canvas.getContext('2d');
function setModel(m) {{
  cur = m;
  document.getElementById('btnA').classList.toggle('active', m === 'A');
  document.getElementById('btnB').classList.toggle('active', m === 'B');
}}
function setView(a, b) {{ document.getElementById('spin').checked = false; rx = a; ry = b; }}
canvas.addEventListener('pointerdown', e => {{ drag = true; lx = e.clientX; ly = e.clientY; document.getElementById('spin').checked = false; }});
window.addEventListener('pointerup', () => drag = false);
window.addEventListener('pointermove', e => {{ if (!drag) return; ry += (e.clientX - lx) * 0.01; rx += (e.clientY - ly) * 0.01; lx = e.clientX; ly = e.clientY; }});
canvas.addEventListener('wheel', e => {{ e.preventDefault(); zoom = Math.max(2.5, Math.min(16, zoom * (e.deltaY > 0 ? 0.92 : 1.08))); }}, {{ passive: false }});
function rot(x, y, z, cx, sx, cy, sy) {{
  const x1 = x * cy + z * sy, z1 = -x * sy + z * cy;
  return [x1, y * cx - z1 * sx, y * sx + z1 * cx];
}}
function draw() {{
  const dpr = window.devicePixelRatio || 1, w = canvas.clientWidth, h = canvas.clientHeight;
  if (canvas.width !== w * dpr || canvas.height !== h * dpr) {{ canvas.width = w * dpr; canvas.height = h * dpr; }}
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, w, h);
  if (document.getElementById('spin').checked) ry += 0.007;
  const cx = Math.cos(rx), sx = Math.sin(rx), cy = Math.cos(ry), sy = Math.sin(ry);
  const tris = MODELS[cur], proj = [];
  for (let i = 0; i < tris.length; i++) {{
    const t = tris[i], [nx, ny, nz] = rot(t[0], t[1], t[2], cx, sx, cy, sy);
    if (nz < -0.15) continue;
    const p1 = rot(t[3], t[4], t[5], cx, sx, cy, sy), p2 = rot(t[6], t[7], t[8], cx, sx, cy, sy), p3 = rot(t[9], t[10], t[11], cx, sx, cy, sy);
    const l = Math.max(0.2, Math.min(1, 0.3 + 0.65 * Math.max(0, nx * 0.35 - ny * 0.4 + nz * 0.85)));
    proj.push([(p1[2]+p2[2]+p3[2])/3, l, p1, p2, p3]);
  }}
  proj.sort((a, b) => a[0] - b[0]);
  const ox = w / 2, oy = h / 2;
  for (let i = 0; i < proj.length; i++) {{
    const [, l, p1, p2, p3] = proj[i];
    ctx.beginPath();
    ctx.moveTo(ox + p1[0]*zoom, oy - p1[1]*zoom);
    ctx.lineTo(ox + p2[0]*zoom, oy - p2[1]*zoom);
    ctx.lineTo(ox + p3[0]*zoom, oy - p3[1]*zoom);
    ctx.closePath();
    ctx.fillStyle = `rgb(${{Math.round(218*l)}},${{Math.round(184*l)}},${{Math.round(126*l)}})`;
    ctx.fill();
  }}
  requestAnimationFrame(draw);
}}
requestAnimationFrame(draw);
</script>
</body>
</html>"""
    (ROOT / "view.html").write_text(html)
    print(f"wrote view.html (A={len(tris_a)} tris, B={len(tris_b)} tris)")


if __name__ == "__main__":
    main()
