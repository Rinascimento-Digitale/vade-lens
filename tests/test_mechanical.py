from lens_mech.checks import envelope_report, full_report
from lens_mech.params import HUB_SLOT_MM, MAX_PINCE_NEZ_MASS_G


def test_both_envelopes_fit():
    rep = full_report()
    for key, env in rep["envelopes"].items():
        assert env["ok"], f"Envelope {key} failed: {env['problems']}"


def test_pince_nez_mass_and_balance_stay_comfortable_on_nose():
    for key in ("A", "B"):
        e = envelope_report(key)
        assert e["mass"]["total_g_estimate"] <= MAX_PINCE_NEZ_MASS_G
        assert e["mass"]["lr_imbalance_g"] <= 1.8
        assert e["mass"]["slip_safety_factor"] >= 5.0
        # Must hold through 4.5g head-whip / jogging bounce on sweaty skin even without nape cord
        assert e["mass"]["wet_45g_shock_safety_factor"] >= 1.5


def test_both_variants_fit_inside_vade_hub_charging_slot():
    from lens_mech.cad import build_eyewear
    for key in ("A", "B"):
        e = envelope_report(key)
        for dim, lim in zip(e["overall_mm"], HUB_SLOT_MM):
            assert lim - dim >= 0.5
        _, dummy = build_eyewear(key)
        bb = dummy.bounding_box().size
        assert bb.X <= HUB_SLOT_MM[0] - 0.5
        assert bb.Y <= HUB_SLOT_MM[1] - 0.5
        assert bb.Z <= HUB_SLOT_MM[2] - 0.5


def test_calibrated_morpheus_prototype_kit_matches_target_masses():
    import json
    from pathlib import Path
    import subprocess
    import sys

    root = Path(__file__).resolve().parents[1]
    subprocess.run([sys.executable, str(root / "tools" / "prototype_kit.py")], check=True)
    kit = root / "mechanical" / "out" / "proto-kit"
    for fn in (
        "proto-morpheus-clipon-pod-L.stl",
        "proto-morpheus-clipon-pod-R-hud.stl",
        "proto-morpheus-clipon-pod-R-vision.stl",
        "proto-nasion-keystone-clip.stl",
    ):
        assert (kit / fn).stat().st_size > 1000
    man = json.loads((kit / "calibration-manifest.json").read_text())
    assert abs(man["variant_A_hud"]["assembled_total_g"] - man["variant_A_hud"]["target_g"]) <= 1.0
    assert abs(man["variant_B_vision"]["assembled_total_g"] - man["variant_B_vision"]["target_g"]) <= 1.0

