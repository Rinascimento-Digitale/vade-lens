# Physical Morpheus clip-on prototype kit (`proto-kit`)

Before spinning rigid-flex PCBs or custom waveguides, test **2-hour nasal comfort, L/R balance, 4.5g jogging stability, and Vade Hub slot fit** on a real face for ~15 € using an off-the-shelf rimless Morpheus pince-nez (e.g. `matrix-brillen.nl`) and the calibrated STL parts in `mechanical/out/proto-kit/` (`make proto`).

## Files generated (`mechanical/out/proto-kit/`)

- `proto-morpheus-clipon-pod-L.stl` — Left power pod with `1.55 mm` bottom lens-edge slot + rear press-fit `M3` hex-nut ballast well.
- `proto-morpheus-clipon-pod-R-hud.stl` — Variant A (`hud`) right brow pod (`+ 1× M3` nut → **~10.1–10.5 g** total on Morpheus frame).
- `proto-morpheus-clipon-pod-R-vision.stl` — Variant B (`vision`) right brow pod with `HM0360` camera barrel (`+ 3× M3` nuts → **~11.5–11.8 g** total).
- `proto-nasion-keystone-clip.stl` — Snap-on upper *nasion* keystone saddle cushion carrier for the central Morpheus bridge bar (print in flexible TPU 85A/95A, or line the underside with `1.5 mm` soft hydrophilic silicone grip tape).
- `calibration-manifest.json` — Exact mass breakdown and `DIN 934 M3` stainless nut count.

## Assembly & weekend wear test

1. **Print:** pods in matte PLA/PETG (`0.16 mm` layers, 100% walls), `nasion` clip in soft TPU (or PLA lined with medical silicone pad).
2. **Ballast:** press standard **M3 stainless hex nuts** (`0.38 g` each, `DIN 934`) into the rear Ø6.45 mm pockets (`1 Left + 1 Right` for Variant A; `1 Left + 3 Right` for Variant B) and check total mass on a `0.1 g` scale against `10.1 g` / `11.5 g`.
3. **Mount on Morpheus pince-nez:** slip the bottom `1.55 mm` grooves onto the upper edges of the rimless Morpheus lenses (secure with a tiny dot of removable double-sided optical tape), snap `proto-nasion-keystone-clip` onto the central bridge arch, and apply textured hydrophilic nose-pad grip tape (`Megol / gecko` sports pad) over the two vertical pads.
4. **Verify:** wear for 2 hours indoors/outdoors, test sharp head turns and a 15-minute run (with and without a flat nape ribbon), and verify flat docking inside `vade-hub`'s `proto-kit` shell.
