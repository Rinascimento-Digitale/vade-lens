"""Parametric mechanical envelopes for Vade lens (pince-nez nose-clip smart eyewear).

All dimensions in millimetres. Two variants are modelled:
- A (hud, adopted):   Monochrome micro-HUD only, zero camera, ~12.4 g, 104.0 x 38.0 x 7.4 mm.
- B (vision):         Monochrome micro-HUD + HM0360 SPI micro-camera + hardware-wired privacy LED, ~14.1 g, 104.0 x 38.0 x 7.8 mm.

Both variants omit temples/stems entirely, retaining securely even while running or moving
abruptly via a two-tier temple-less system:
1. Built-in 3-point anatomical nasal keystone + Morpheus torsion-spring pinch clip (soft upper
   nasion keystone saddle cushion carrying vertical bounce on the nasal root + twin 12-deg
   posterior-undercut lateral jaws in hydrophilic micro-cup Megol/TPE elastomer that drains sweat).
2. Flush outer-lens magnetic micro-anchors (x = +-50.8 mm) accepting the detachable armless
   Ombraz-style flat nape sport cord stowed inside Vade Hub's lid.
Both variants slide flat into the same 106.0 x 39.5 x 8.6 mm charging bay inside Vade Hub.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Envelope:
    key: str
    variant: str
    has_camera: bool
    cell_key: str
    # Overall eyewear bounding box (X width, Y height, Z thickness)
    overall_width: float
    overall_height: float
    # Lens geometry (two symmetric polycarbonate lenses with right-eye waveguide coupler)
    lens_width: float
    lens_height: float
    lens_thickness: float
    # 3-point anatomical keystone + finger-piece torsion-spring nasal clip (Morpheus lever mechanism)
    pad_gap_closed: float        # resting gap between undercut micro-cup pads when released (mm)
    pad_gap_open: float          # opened gap when outer thumb/index pinch levers are squeezed (mm)
    pivot_span: float            # center-to-center distance between left & right vertical hinge pins (mm)
    bridge_arch_t: float         # rigid central bridge bar thickness (Z)
    clamp_force_n: float         # nominal helical torsion-spring clamping force per side (N)
    pad_friction_mu: float       # hydrophilic micro-cup Megol/TPE elastomer dry skin mu
    pad_friction_mu_wet: float   # sweat-wet skin mu (micro-channels evacuate sweat film)
    undercut_wedge_factor: float # 3-point nasion saddle + 12-deg posterior nasal-crest undercut multiplier
    # Left Brow Pod (battery + nPM1304 + protector + 3 charging pads + steel keeper)
    left_pod_l: float         # along X
    left_pod_w: float         # along Y (brow bar height)
    left_pod_t: float         # along Z (front-to-back thickness)
    # Right Brow Pod (nRF5340 + antenna + ALS + JBD013 micro-HUD + optional HM0360 camera)
    right_pod_l: float
    right_pod_w: float
    right_pod_t: float
    pod_wall: float
    board_t: float
    board_gap: float

    @property
    def overall_thickness(self) -> float:
        return max(self.left_pod_t, self.right_pod_t)

    @property
    def left_cavity(self) -> tuple[float, float, float]:
        w = 2 * self.pod_wall
        return (round(self.left_pod_l - w, 2), round(self.left_pod_w - w, 2), round(self.left_pod_t - w, 2))

    @property
    def right_cavity(self) -> tuple[float, float, float]:
        w = 2 * self.pod_wall
        return (round(self.right_pod_l - w, 2), round(self.right_pod_w - w, 2), round(self.right_pod_t - w, 2))

    @property
    def left_board(self) -> tuple[float, float]:
        cl, cw, _ = self.left_cavity
        g = 2 * self.board_gap
        return (round(cl - g, 2), round(cw - g, 2))

    @property
    def right_board(self) -> tuple[float, float]:
        cl, cw, _ = self.right_cavity
        g = 2 * self.board_gap
        return (round(cl - g, 2), round(cw - g, 2))


ENVELOPES = {
    "A": Envelope(
        key="A",
        variant="hud",
        has_camera=False,
        cell_key="grp300620",
        overall_width=104.0,
        overall_height=37.5,
        lens_width=43.5,
        lens_height=33.0,
        lens_thickness=1.4,
        pad_gap_closed=7.6,
        pad_gap_open=19.0,
        pivot_span=14.8,
        bridge_arch_t=3.2,
        clamp_force_n=0.48,
        pad_friction_mu=0.88,
        pad_friction_mu_wet=0.72,
        undercut_wedge_factor=1.25,
        left_pod_l=28.0,
        left_pod_w=8.0,
        left_pod_t=7.4,
        right_pod_l=28.0,
        right_pod_w=8.0,
        right_pod_t=7.4,
        pod_wall=0.70,
        board_t=0.50,
        board_gap=0.30,
    ),
    "B": Envelope(
        key="B",
        variant="vision",
        has_camera=True,
        cell_key="grp320622",
        overall_width=104.0,
        overall_height=38.0,
        lens_width=43.5,
        lens_height=33.0,
        lens_thickness=1.4,
        pad_gap_closed=7.6,
        pad_gap_open=19.0,
        pivot_span=14.8,
        bridge_arch_t=3.2,
        clamp_force_n=0.50,
        pad_friction_mu=0.88,
        pad_friction_mu_wet=0.72,
        undercut_wedge_factor=1.25,
        left_pod_l=29.5,
        left_pod_w=8.2,
        left_pod_t=7.8,
        right_pod_l=31.5,
        right_pod_w=8.4,
        right_pod_t=7.8,
        pod_wall=0.70,
        board_t=0.50,
        board_gap=0.30,
    ),
}

ADOPTED = "A"

# Vade Hub flat charging slot inner dimensions (shared mechanical contract with vade-hub)
HUB_SLOT_MM = (106.0, 39.5, 8.6)
MAX_PINCE_NEZ_MASS_G = 16.0
