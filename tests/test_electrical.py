from gen import checks
from gen.board import check_floorplan, floorplan
from gen.design import NASAL_BRIDGE_NETS, build, netlist


def test_circuit_rules_hold_for_both_variants():
    assert checks.lint() == []


def test_variant_a_omits_camera_and_variant_b_populates_it():
    comps_a = build(variant="A")
    comps_b = build(variant="B")
    cam_a = next(c for c in comps_a if c.value == "HM0360-MWA")
    cam_b = next(c for c in comps_b if c.value == "HM0360-MWA")
    assert cam_a.dnp is True
    assert cam_b.dnp is False


def test_camera_privacy_led_is_hardwired_to_vcam_without_gpio():
    comps = build(variant="B")
    pmic = next(c for c in comps if c.value == "nPM1304")
    ldo = next(c for c in comps if c.value == "TCR2EF28")
    cam = next(c for c in comps if c.value == "HM0360-MWA")
    r_priv = next(c for c in comps if c.ref == "R9")
    d_priv = next(c for c in comps if c.ref == "D3")
    assert pmic.nets["21"] == "VSYS" and pmic.nets["22"] == "VCAM_SW"
    assert ldo.nets["1"] == "VCAM_SW" and ldo.nets["4"] == "VCAM_2V8"
    assert cam.nets["1"] == "VCAM_2V8" and cam.nets["3"] == "V1V8"
    assert set(r_priv.nets.values()) == {"VCAM_SW", "PRIV_LED_A"}
    assert d_priv.nets == {"1": "GND", "2": "PRIV_LED_A"}


def test_symmetric_three_pad_charging_matches_vade_and_manent():
    comps = build(variant="A")
    pads = [c for c in comps if c.sym.name == "CONTACT"]
    assert [c.nets["1"] for c in pads] == ["GND", "VBUS", "GND"]


def test_nasal_bridge_flex_stays_within_eight_traces():
    assert len(NASAL_BRIDGE_NETS) <= 8
    nets = netlist()
    for n in NASAL_BRIDGE_NETS:
        assert n in nets


def test_rigid_flex_floorplan_has_no_collisions_on_either_variant():
    for k in ("A", "B"):
        assert check_floorplan(floorplan(k)) == []
