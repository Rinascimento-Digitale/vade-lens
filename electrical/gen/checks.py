"""Electrical rule checks, KiCad ERC pin-type matrix check, privacy-LED hardware enforcement check, and BOM writer."""
import csv
import xml.etree.ElementTree as ET
from pathlib import Path

from .design import NASAL_BRIDGE_NETS, build, netlist

ROOT = Path(__file__).resolve().parents[2]


def kicad_netlist(path: Path) -> dict[str, set[tuple[str, str]]]:
    nets = {}
    for net in ET.parse(path).getroot().iter("net"):
        name = net.get("name").lstrip("/")
        if not name.startswith("unconnected-"):
            nets[name] = {(n.get("ref"), n.get("pin")) for n in net.iter("node")}
    return nets


def compare(path: Path) -> list[str]:
    ours, theirs = netlist(), kicad_netlist(path)
    ours = {k: {(r, p) for r, p in v if not r.startswith("#")} for k, v in ours.items()}
    theirs = {k: {(r, p) for r, p in v if not r.startswith("#")} for k, v in theirs.items()}
    out = [f"net {n} missing in KiCad" for n in ours.keys() - theirs.keys()]
    out += [f"net {n} only in KiCad" for n in theirs.keys() - ours.keys()]
    out += [f"net {n} differs: {sorted(ours[n] ^ theirs[n])}" for n in ours.keys() & theirs.keys() if ours[n] != theirs[n]]
    return out


def check_erc_pin_matrix(comps, tag: str) -> list[str]:
    """Static KiCad ERC check: every power_in net must have exactly one power_out driver,
    and no net may short two power_out or two push-pull output pins together."""
    by_ref = {c.ref: c for c in comps}
    pin_types: dict[str, list[tuple[str, str, str]]] = {}
    for c in comps:
        if c.dnp:
            continue
        pmap = {p.number: p for p in c.sym.pins}
        for pnum, net in c.nets.items():
            if net is not None:
                p = pmap[pnum]
                pin_types.setdefault(net, []).append((c.ref, p.name, p.etype))
    errs = []
    for net, plist in pin_types.items():
        etypes = [e for _, _, e in plist]
        po = [r for r, _, e in plist if e == "power_out"]
        out_pp = [r for r, _, e in plist if e == "output"]
        if len(po) > 1:
            errs.append(f"[{tag}] net {net} shorts multiple power_out drivers: {po}")
        if "power_in" in etypes and len(po) == 0:
            errs.append(f"[{tag}] power_in net {net} has no power_out or PWR_FLAG driver")
        if len(out_pp) > 1:
            errs.append(f"[{tag}] net {net} shorts multiple push-pull outputs: {out_pp}")
        if len(out_pp) >= 1 and len(po) >= 1:
            errs.append(f"[{tag}] net {net} shorts push-pull output {out_pp} to power_out {po}")
    return errs


def lint() -> list[str]:
    out = []
    for variant in ("A", "B"):
        comps = build(variant=variant)
        nets = netlist(comps)
        out += [f"[{variant}] net {n} has a single pin" for n, pins in nets.items() if len(pins) < 2]
        refs = [c.ref for c in comps]
        out += [f"[{variant}] duplicate reference {r}" for r in set(refs) if refs.count(r) > 1]
        out += check_erc_pin_matrix(comps, variant)

        with_cap = {c.nets["1"] for c in comps if c.sym.name == "C" and c.nets["2"] in ("GND", "CELL_N") and not c.dnp}
        for c in comps:
            if c.dnp:
                continue
            if c.sym.prefix in ("U",):
                for p in c.sym.pins:
                    net = c.nets.get(p.number)
                    if p.etype == "power_in" and net not in ("GND", "CELL_N", None) and net not in with_cap:
                        out.append(f"[{variant}] {c.ref} pin {p.name} ({net}) has no decoupling capacitor")

        if len(NASAL_BRIDGE_NETS) > 8:
            out.append(f"[{variant}] nasal bridge flex has {len(NASAL_BRIDGE_NETS)} nets; budget is <= 8")
        for n in NASAL_BRIDGE_NETS:
            if n not in nets:
                out.append(f"[{variant}] nasal bridge net {n} missing from netlist")

        pads = [c for c in comps if c.sym.name == "CONTACT"]
        if [c.nets["1"] for c in pads] != ["GND", "VBUS", "GND"]:
            out.append(f"[{variant}] charging contacts must be symmetric GND-VBUS-GND")

        # Verify nPM1304 VSET1=47k for 1.8V BUCK1 startup
        r_vset = next(c for c in comps if c.ref == "R3")
        if r_vset.value != "47k":
            out.append(f"[{variant}] nPM1304 VSET1 resistor R3 must be 47k for 1.8 V BUCK1")

        # Hardware privacy guarantee on Variant B:
        # nPM1304 LS1 switches VSYS -> VCAM_SW (3.0-4.2 V); D3 (Vf=1.8 V) sits directly across VCAM_SW,
        # and U7 (2.8 V LDO feeding HM0360 AVDD) derives its sole input/enable from VCAM_SW.
        pmic = next(c for c in comps if c.value == "nPM1304")
        ldo = next(c for c in comps if c.value == "TCR2EF28")
        cam = next(c for c in comps if c.value == "HM0360-MWA")
        d_priv = next(c for c in comps if c.ref == "D3")
        r_priv = next(c for c in comps if c.ref == "R9")
        if pmic.nets["21"] != "VSYS" or pmic.nets["22"] != "VCAM_SW":
            out.append(f"[{variant}] nPM1304 LS1 must switch VSYS -> VCAM_SW so privacy LED has > 3.0 V headroom")
        if ldo.nets["1"] != "VCAM_SW" or ldo.nets["4"] != "VCAM_2V8" or cam.nets["1"] != "VCAM_2V8":
            out.append(f"[{variant}] HM0360 AVDD must be fed from VCAM_SW via 2.8 V LDO U7")
        if set(r_priv.nets.values()) != {"VCAM_SW", "PRIV_LED_A"} or d_priv.nets != {"1": "GND", "2": "PRIV_LED_A"}:
            out.append(f"[{variant}] Privacy LED D3 must be hard-wired across VCAM_SW -> R9 -> D3 -> GND")
        if (variant == "A") != (cam.dnp and ldo.dnp and d_priv.dnp and r_priv.dnp):
            out.append(f"[{variant}] Camera + LDO + privacy LED DNP mismatch for variant {variant}")

        out += [f"[{variant}] {c.ref} has no package" for c in comps if not c.sym.virtual and c.sym.name != "PAD"
                and not c.fields.get("Package") and not c.fields.get("MPN")]
    return out


def write_bom(path: Path, variant: str = "B"):
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = {}
    for c in build(variant=variant):
        if c.sym.virtual or c.sym.name == "PAD":
            continue
        key = (c.sym.name, c.value, c.fields.get("MPN", ""), c.fields.get("Package", ""), c.dnp)
        row = rows.setdefault(key, {"refs": [], "notes": []})
        row["refs"].append(c.ref)
        if c.fields.get("Note") and c.fields["Note"] not in row["notes"]:
            row["notes"].append(c.fields["Note"])
        row["mfr"] = c.fields.get("Manufacturer", "")
    with path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["References", "Quantity", "Value", "Manufacturer", "Part number", "Package", "Fitted", "Notes"])
        for (sym, value, mpn, pkg, dnp), row in rows.items():
            w.writerow([" ".join(row["refs"]), len(row["refs"]), value, row["mfr"], mpn, pkg,
                        "no" if dnp else "yes", " | ".join(row["notes"])])
    return sum(len(r["refs"]) for r in rows.values()), len(rows)


if __name__ == "__main__":
    problems = lint()
    xml = ROOT / "electrical" / "out" / "netlist.xml"
    if xml.exists():
        problems += compare(xml)
    n, lines = write_bom(ROOT / "electrical" / "out" / "bom.csv", variant="B")
    write_bom(ROOT / "electrical" / "out" / "bom-hud-only.csv", variant="A")
    print(f"BOM (Vision B): {n} parts on {lines} lines -> electrical/out/bom.csv (+ bom-hud-only.csv)")
    if problems:
        for p in problems:
            print("FAIL:", p)
        raise SystemExit(1)
    print("electrical lint OK (both Variant A HUD-only and Variant B HUD+Camera)")
