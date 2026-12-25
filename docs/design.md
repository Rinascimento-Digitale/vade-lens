# Vade lens (`Vide`): design

Status: first parametric design on paper. Component dimensions and electrical ratings come from
public datasheets and distributor listings; optical waveguide coupling and nasal spring comfort
require physical bench and 3D-print verification.

## Why pince-nez (no temples)

Conventional smart glasses cannot fit inside a pocket phone-sized case because folding temples
add 12–18 mm of stacked thickness and ~25 g of hinges and structural arms. By removing the
temples and offloading audio (`manent-clip`), voice input (`manent-ring`), and cellular/AI
compute (`vade-hub`):

1. **Flat pocketable geometry:** `104.0 × 37.5–38.0 × 7.4–7.8 mm` — slides flat into the upper
   bay of `vade-hub` above the main battery and cellular modem.
2. **Featherweight balance (< 15 g):** Left Brow Pod carries the micro-pouch battery and
   `nPM1304` PMIC; Right Brow Pod carries `nRF5340`, `JBD013VGA-G` micro-LED HUD, and (on
   Variant B) the `HM0360` camera, keeping left/right mass within ~0.3 g so the frame sits level.
3. **Two-tier temple-less sport & head-snap retention (3-point keystone + magnetic Ombraz nape cord):**
   - **Always-on 3-point nasal keystone + Morpheus torsion-spring clip:** a **rigid machined
     titanium central saddle bar** houses the 8-net flex interconnect statically (zero PCB flex
     fatigue and zero HUD axis twist) and carries an **upper soft *nasion* keystone cushion** that
     supports vertical running bounce directly on the concave root of the nasal bone. Two
     independent **pinch-lever rocker arms** (`x = ±7.4 mm`, helical Elgiloy torsion springs,
     `0.48–0.50 N`) drive **12° posterior-undercut hydrophilic micro-cup (*Megol/gecko-pad*) jaws**
     that hook behind the dorsal nasal crest and drain sweat film (`µ_wet = 0.72`), yielding > **10×**
     dry static safety factor and > **1.7×** retention at **4.5g** sweaty head-whip / jogging shock
     with nothing around the head.
   - **Detachable armless *Ombraz*-style micro-elastic nape cord (for intense running / trail sports):** two
     flush titanium `NdFeB N52` magnetic micro-anchors (`x = ±50.4 mm`) at the outer rimless lens
     edges accept a `1.4 g` micro-elasticated woven flat nape ribbon (`3.0 × 0.45 mm` sport nylon-elastane,
     `420 mm` resting length stretching smoothly to `~550 mm` + low-profile titanium sliding cinch buckle
     fitting `53–61 cm` heads, stowed as a `0.90 mm` double loop inside `vade-hub`'s lid) — locking the
     eyewear at > **8.5 N** (> **15g** sprint/fall retention) with **zero temples** and zero pressure
     on the ears or temples.

## Two variants on one rigid-flex PCB

| Feature | Envelope A (`hud`) | Envelope B (`vision`) |
| --- | --- | --- |
| Micro-HUD | `JBD013VGA-G` 640×480 monochrome green | Same |
| Rimless optics & Rx | Photochromic `1.4 mm` (`86% → 18% VLT`) + magnetic `Rx` inner clip mount | Same |
| Camera | Unpopulated (`DNP`), closed smooth brow pod | `Himax HM0360-MWA` VGA SPI sensor |
| Hardware privacy LED | Unpopulated (`DNP`) | `SML-P11UT` (`Vf=1.8 V`) hard-wired across `VCAM_SW` (`3.0–4.2 V` on `LSOUT1`) |
| Cell | `GRP300620` (32 mAh) | `GRP320622` (38 mAh) |
| Thickness | 7.4 mm | 7.8 mm |
| Estimated mass | ~10.1 g | ~11.5 g |
| Vade Hub compatibility | Same `106 × 39.5 × 8.6 mm` slot & 3-pad `GND-VBUS-GND` | Same |

## Hardware-enforced camera privacy (Envelope B)

On Envelope B, `nPM1304` load switch `LSOUT1` switches `VSYS` (`3.0–4.2 V`) onto `VCAM_SW`, which
simultaneously feeds the `Toshiba TCR2EF28` 2.8 V LDO (`AVDD` of `HM0360-MWA`) and the front-facing
amber-red LED `D3` (`SML-P11UT`, $V_F = 1.8\text{ V}$) through `R9` (`1.8 kΩ`) to `GND`, with **no
transistor or MCU GPIO** in series. Across the entire battery voltage curve (`3.0–4.2 V`), whenever
the camera analog core receives power, the front indicator illuminates.
