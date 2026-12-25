# Vade lens (`Vide`): pince-nez micro-HUD eyewear

Hardware design of **Vade lens** (*Vide*): ultra-light temple-less nose-clip (*pince-nez*) smart
eyewear that docks flat and recharges inside **`vade-hub`** alongside `manent-ring` and two
`manent-clip` open-ear earbuds.

Removing the temples and adopting a **3-point anatomical keystone + Morpheus-style rimless
torsion-spring pinch clip** (rigid titanium central bar + soft upper *nasion* saddle cushion +
twin vertical-pivot pinch levers with helical Elgiloy torsion springs and 12° posterior-undercut
hydrophilic micro-cup *Megol/gecko* pads, plus **flush outer-lens magnetic micro-anchors** for a
detachable armless *Ombraz*-style flat nape sport cord stowed in `vade-hub`'s lid) turns the
eyewear into a flat `104 × 37.5–38 × 7.4–7.8 mm` slab weighing **~10.3–11.7 g** that stays locked
through **4.5g** sweaty head snaps and running impacts with zero temples.

Two variants share a single 6-layer rigid-flex PCB design and **spin-coated photochromic `1.4 mm`
rimless lenses** (`86% VLT` clear indoors → `18% VLT` dark slate outdoors, acting as sunglasses
while halving full-sun micro-LED power) plus **rear-bridge magnetic micro-sockets** for a standard
optician-cut prescription (`Rx`) inner lens clip:
- **Envelope A (`hud`, adopted base, ~10.1 g):** monochrome green `640×480` micro-LED waveguide
  HUD (`JBD013VGA-G`) + auto-brightness sensor (`VEML6030`). Zero camera.
- **Envelope B (`vision`, ~11.5 g):** adds an ultra-low-power SPI CMOS sensor (`Himax HM0360-MWA`)
  for on-demand visual queries, with a **front-facing privacy LED hard-wired directly across the
  `VCAM` power rail** (`nPM1304 LSOUT1`) so firmware cannot power the sensor silently.

Nothing here has been built or measured on a bench yet. This is a first engineering design on
paper, checked by parametric scripts.

| What | Where |
| --- | --- |
| Design document: requirements, optics, nose retention, two variants | [docs/design.md](docs/design.md) |
| Space, mass, balance & nose-slip safety factor | [docs/space-budget.md](docs/space-budget.md) |
| Power & runtime budget | [docs/power-budget.md](docs/power-budget.md) |
| Open engineering questions before prototyping | [docs/open-questions.md](docs/open-questions.md) |
| Public off-the-shelf BOM & cells | [parts/parts.yaml](parts/parts.yaml) |
| Circuit as data (both variants A & B) | [electrical/gen/design.py](electrical/gen/design.py) |
| Calibrated 3D-print & M3-nut Morpheus ergonomic prototype kit | [docs/prototype-kit.md](docs/prototype-kit.md) |
| Interactive 3D preview (switching Variant A / Variant B) | [view.html](view.html) |

## Build

```
make all        # schematic, electrical lint, floorplan, pytest, fit, drawings, STEP + STLs, view.html
make test       # pytest suite
```

## Licences

Hardware under CERN-OHL-S v2 (`LICENSE`), documents under CC BY-SA 4.0 (`LICENSE-docs`).
