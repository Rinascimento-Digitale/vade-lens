"""The Vade lens (Vide) circuit as data: parts, values and nets.

One unified 6-layer rigid-flex design supports BOTH variants requested:
- Variant A (HUD only):    JBD013VGA monochrome green micro-LED HUD + VEML6030 ALS; camera sheet DNP.
- Variant B (HUD+Camera):  Populates Himax HM0360-MWA ultra-low-power SPI camera + Toshiba TCR2EF28 2.8 V
                           camera LDO + front privacy LED (Rohm SML-P11UT, Vf=1.8 V) hard-wired directly
                           across VCAM_SW (3.0-4.2 V switched from VSYS by nPM1304 LSOUT1). Neither AVDD
                           nor internal DVDD can receive power without illuminating D3 across the entire
                           battery voltage curve.
"""
from collections import defaultdict

from .emit import Component, Pin, SymDef, two_pin

SHEETS = [
    ("power", "Left pod: battery, nPM1304 and 3-pad charging"),
    ("mcu_rf", "Right pod: nRF5340 BLE SoC and RF"),
    ("hud_als", "Right pod: JBD013 micro-LED HUD and ambient light sensor"),
    ("vision_cam", "Right pod (Variant B): HM0360 SPI camera, 2.8V LDO and hardware privacy LED"),
    ("ui", "Button, wearer status LED and SWD test pads"),
]

TYPES = {"pi": "power_in", "po": "power_out", "p": "passive", "i": "input", "o": "output",
         "b": "bidirectional", "t": "tri_state", "oc": "open_collector", "nc": "no_connect"}


def ic(name, prefix, spec, width=30.48):
    pins = tuple(Pin(n, nm, TYPES[t], s) for n, nm, t, s in (line.split() for line in spec.strip().splitlines()))
    return SymDef(name, prefix, pins, width)


R, C, L = (two_pin(n, p) for n, p in (("R", "R"), ("C", "C"), ("L", "L")))
LED = two_pin("LED", "D")
XTAL = two_pin("XTAL", "Y")
XTAL4 = ic("XTAL4", "Y", "1 X1 p L\n3 X2 p R\n2 CASE p L\n4 CASE p R", width=10.16)
SW = two_pin("SW", "SW")
CELL = two_pin("CELL", "BT")
TVS = two_pin("TVS", "D")
PAD = SymDef("PAD", "TP", (Pin("1", "~", "passive", "L"),), width=5.08)
CONTACT = SymDef("CONTACT", "J", (Pin("1", "~", "passive", "L"),), width=5.08)
ANT = SymDef("ANTENNA", "AE", (Pin("1", "FEED", "passive", "L"),), width=10.16)
FLAG = SymDef("PWR_FLAG", "#FLG", (Pin("1", "pwr", "power_out", "L"),), width=5.08, virtual=True)
NFET = ic("NMOS", "Q", "1 G i L\n2 S p R\n3 D p R", width=10.16)

SOC = ic("nRF5340-CLAA", "U", """
1 VDD pi L
2 VDDH pi L
3 VBUS pi L
4 VSS pi L
5 VSS_PA pi L
6 ANT p L
7 XC1 p L
8 XC2 p L
9 XL1 p L
10 XL2 p L
11 DCC p L
12 DECD p L
13 DECRF p L
14 SWDIO b L
15 SWDCLK i L
16 nRESET i L
17 P0.02/I2C_SDA b R
18 P0.03/I2C_SCL b R
19 P0.04/PMIC_INT b R
20 P0.05/ALS_INT b R
21 P0.08/QSPI_SCK b R
22 P0.09/QSPI_CSN b R
23 P0.10/QSPI_IO0 b R
24 P0.11/QSPI_IO1 b R
25 P0.12/QSPI_IO2 b R
26 P0.13/QSPI_IO3 b R
27 P0.14/HUD_RST b R
28 P1.00/CAM_MCLK b R
29 P1.01/CAM_PCLK b R
30 P1.02/CAM_SCK b R
31 P1.03/CAM_D0 b R
32 P1.04/CAM_D1 b R
33 P1.05/CAM_TRIG b R
34 P1.06/UART_TX b R
35 P1.07/UART_RX b R
""")

PMIC = ic("nPM1304-CAAA", "U", """
1 VOUT1 po R
2 PVSS1 pi L
3 SW1 p R
4 PVDD pi L
5 SW2 p R
6 PVSS2 pi L
7 GPIO0 b R
8 GPIO1 b R
9 GPIO2 b R
10 VDDIO pi L
11 SDA b R
12 SCL i R
13 SHPHLD i L
14 VSET1 p L
15 NTC i L
16 VBAT p L
17 VSYS po L
18 VBUS pi L
19 VBUSOUT p L
20 LED0 p R
21 LSIN1 pi R
22 LSOUT1 po R
23 LSIN2 pi R
24 LSOUT2 po R
25 VOUT2 p R
26 AVSS pi L
""")

LDO28 = ic("TCR2EF28", "U", """
1 VIN pi L
2 GND pi L
3 CONTROL i L
4 VOUT po R
""", width=17.78)

HUD = ic("JBD013VGA-G", "U", """
1 VDD1V8 pi L
2 VLED3V3 pi L
3 GND pi L
4 QSPI_SCK i L
5 QSPI_CSN i L
6 QSPI_IO0 b R
7 QSPI_IO1 b R
8 QSPI_IO2 b R
9 QSPI_IO3 b R
10 RESET_N i L
""", width=25.4)

ALS = ic("VEML6030X01", "U", """
1 GND pi L
2 VDD pi L
3 SDA b R
4 SCL i R
5 INT oc R
6 ADDR i L
""", width=17.78)

CAM = ic("HM0360-MWA", "U", """
1 AVDD pi L
2 DVDD p L
3 IOVDD pi L
4 GND pi L
5 SDA b L
6 SCL i L
7 MCLK i R
8 PCLK o R
9 SCLK o R
10 SDATA0 o R
11 SDATA1 o R
12 TRIG i R
""", width=25.4)

PROT = ic("S-82A1A", "U", "1 VSS pi L\n2 VDD pi L\n3 VINI i L\n4 VM i R\n5 CO o R\n6 DO o R", width=20.32)

NASAL_BRIDGE_NETS = ("GND", "V1V8", "VHUD", "VCAM_SW", "I2C_SDA", "I2C_SCL", "PMIC_INT", "SHPHLD")


def build(variant: str = "B") -> list[Component]:
    cam_dnp = (variant == "A")
    comps: list[Component] = []

    def add(ref, sym, val, sheet, nets, mpn="", mfr="", pkg="", note="", dnp=False):
        fields = {}
        if mfr:
            fields["Manufacturer"] = mfr
        if mpn:
            fields["MPN"] = mpn
        if pkg:
            fields["Package"] = pkg
        if note:
            fields["Note"] = note
        comps.append(Component(ref, sym, val, sheet, nets, fields, dnp))

    # --- Sheet 1: Left Brow Pod — battery, nPM1304, 3-pad charging ---
    for idx, rail in enumerate(("GND", "VBUS", "CELL_P", "CELL_N", "PROT_VDD"), start=1):
        add(f"#FLG{idx}", FLAG, "PWR_FLAG", "power", {"1": rail})

    cell_mpn = "GRP320622" if variant == "B" else "GRP300620"
    add("BT1", CELL, f"{cell_mpn} LiPo", "power", {"1": "CELL_P", "2": "CELL_N"},
        mpn=cell_mpn, mfr="Grepow", pkg="Micro-pouch 20x5.8x2.9",
        note="32 mAh (Env A) or 38 mAh (Env B) 3.7 V pouch cell in Left Brow Pod")
    add("U1", PROT, "S-82A1A", "power",
        {"1": "CELL_N", "2": "PROT_VDD", "3": "PROT_VINI", "4": "GND", "5": "PROT_CO", "6": "PROT_DO"},
        mpn="S-82A1A", mfr="ABLIC", pkg="DFN-6 1.4x1.4", note="Cell protection IC")
    add("R1", R, "1k", "power", {"1": "CELL_P", "2": "PROT_VDD"}, pkg="0201", note="Protector VDD filter")
    add("C1", C, "100nF", "power", {"1": "PROT_VDD", "2": "CELL_N"}, pkg="0201", note="Protector decoupling")
    add("R2", R, "2k", "power", {"1": "GND", "2": "PROT_VINI"}, pkg="0201", note="Overcurrent sense")
    add("Q1", NFET, "PMZB290UNE2", "power", {"1": "PROT_DO", "2": "CELL_N", "3": "PROT_MID"},
        mpn="PMZB290UNE2", mfr="Nexperia", pkg="DFN1006B-3", note="Discharge FET")
    add("Q2", NFET, "PMZB290UNE2", "power", {"1": "PROT_CO", "2": "GND", "3": "PROT_MID"},
        mpn="PMZB290UNE2", mfr="Nexperia", pkg="DFN1006B-3", note="Charge FET")

    add("J1", CONTACT, "CHG_GND_A", "power", {"1": "GND"}, pkg="Pad 1.2 mm", note="Outer charging contact")
    add("J2", CONTACT, "CHG_VBUS", "power", {"1": "VBUS"}, pkg="Pad 1.2 mm", note="Center charging contact")
    add("J3", CONTACT, "CHG_GND_B", "power", {"1": "GND"}, pkg="Pad 1.2 mm", note="Outer charging contact")
    add("D1", TVS, "PESD5V0S1UL", "power", {"1": "VBUS", "2": "GND"},
        mpn="PESD5V0S1UL", mfr="Nexperia", pkg="SOD882", note="5.5 V ESD/reverse clamp")

    # nPM1304: Buck1=1.8V (RSET1=47k), LS1 switches VSYS -> VCAM_SW (3.0-4.2V for privacy LED + 2.8V camera LDO), LS2 switches VSYS -> VHUD
    add("U2", PMIC, "nPM1304", "power", {
        "1": "V1V8", "2": "GND", "3": "BUCK1_SW", "4": "VSYS", "5": None, "6": "GND",
        "7": "PMIC_INT", "8": None, "9": None, "10": "V1V8",
        "11": "I2C_SDA", "12": "I2C_SCL", "13": "SHPHLD", "14": "VSET1",
        "15": "NTC", "16": "CELL_P", "17": "VSYS", "18": "VBUS", "19": "VBUSOUT",
        "20": "LED_K", "21": "VSYS", "22": "VCAM_SW", "23": "VSYS", "24": "VHUD",
        "25": "VSYS", "26": "GND",
    }, mpn="nPM1304-CAAA", mfr="Nordic Semiconductor", pkg="WLCSP-35",
        note="Buck1=1.8 V (VSET1=47k); LS1 switches VSYS->VCAM_SW; LS2 switches VSYS->VHUD")

    add("L1", L, "2.2uH", "power", {"1": "BUCK1_SW", "2": "V1V8"},
        mpn="VLS201610HBX-2R2M-1", mfr="TDK", pkg="0806", note="Buck 1 inductor")
    add("C2", C, "10uF", "power", {"1": "V1V8", "2": "GND"}, pkg="0402", note="Buck 1 output cap")
    add("C3", C, "10uF", "power", {"1": "VSYS", "2": "GND"}, pkg="0402", note="VSYS bulk cap")
    add("C4", C, "2.2uF", "power", {"1": "CELL_P", "2": "GND"}, pkg="0402", note="VBAT cap")
    add("C5", C, "1uF", "power", {"1": "VBUS", "2": "GND"}, pkg="0201", note="VBUS cap")
    add("C6", C, "1uF", "power", {"1": "VBUSOUT", "2": "GND"}, pkg="0201", note="VBUSOUT cap")
    add("R3", R, "47k", "power", {"1": "VSET1", "2": "GND"}, pkg="0201", note="Sets nPM1304 BUCK1 startup to 1.8 V")
    add("R4", R, "10k NTC", "power", {"1": "NTC", "2": "GND"},
        mpn="NCP03XH103F05RL", mfr="Murata", pkg="0201", note="Cell NTC")
    add("R5", R, "470k", "power", {"1": "VCAM_SW", "2": "GND"}, pkg="0201", note="Discharges VCAM_SW when LS1 off")
    add("R6", R, "470k", "power", {"1": "VHUD", "2": "GND"}, pkg="0201", note="Discharges VHUD when LS2 off")
    add("R7", R, "4.7k", "power", {"1": "I2C_SDA", "2": "V1V8"}, pkg="0201", note="I2C pull-up")
    add("R8", R, "4.7k", "power", {"1": "I2C_SCL", "2": "V1V8"}, pkg="0201", note="I2C pull-up")

    # --- Sheet 2: Right Brow Pod — nRF5340 BLE SoC & RF ---
    add("U3", SOC, "nRF5340", "mcu_rf", {
        "1": "V1V8", "2": "V1V8", "3": None, "4": "GND", "5": "GND",
        "6": "RF_ANT", "7": "XC1", "8": "XC2", "9": "XL1", "10": "XL2",
        "11": "SOC_DCC", "12": "SOC_DECD", "13": "SOC_DECRF",
        "14": "SWDIO_INT", "15": "SWDCLK_INT", "16": "nRESET",
        "17": "I2C_SDA", "18": "I2C_SCL", "19": "PMIC_INT", "20": "ALS_INT",
        "21": "QSPI_SCK", "22": "QSPI_CSN", "23": "QSPI_IO0", "24": "QSPI_IO1",
        "25": "QSPI_IO2", "26": "QSPI_IO3", "27": "HUD_RST",
        "28": "CAM_MCLK", "29": "CAM_PCLK", "30": "CAM_SCK",
        "31": "CAM_D0", "32": "CAM_D1", "33": "CAM_TRIG",
        "34": "UART_TX", "35": "UART_RX",
    }, mpn="nRF5340-CLAA", mfr="Nordic Semiconductor", pkg="WLCSP-95",
        note="Normal Voltage 1.8V mode (VDD=VDDH=1.8V)")

    add("C7", C, "4.7uF", "mcu_rf", {"1": "V1V8", "2": "GND"}, pkg="0402", note="SoC bulk cap")
    add("C8", C, "100nF", "mcu_rf", {"1": "V1V8", "2": "GND"}, pkg="0201", note="SoC VDD decoupling")
    add("C9", C, "100nF", "mcu_rf", {"1": "SOC_DECD", "2": "GND"}, pkg="0201", note="DECD cap")
    add("C10", C, "100pF", "mcu_rf", {"1": "SOC_DECRF", "2": "GND"}, pkg="0201", note="DECRF cap")
    add("L2", L, "10uH", "mcu_rf", {"1": "SOC_DCC", "2": "SOC_DECD"},
        mpn="LQM18PN100MFR", mfr="Murata", pkg="0603", note="SoC internal DC/DC inductor")
    add("Y1", XTAL4, "32 MHz", "mcu_rf", {"1": "XC1", "3": "XC2", "2": "GND", "4": "GND"},
        mpn="CX2016DB32000D0FLJCC", mfr="Kyocera", pkg="2016", note="HFCLK crystal")
    add("C11", C, "12pF", "mcu_rf", {"1": "XC1", "2": "GND"}, pkg="0201", note="32 MHz load cap")
    add("C12", C, "12pF", "mcu_rf", {"1": "XC2", "2": "GND"}, pkg="0201", note="32 MHz load cap")
    add("Y2", XTAL, "32.768 kHz", "mcu_rf", {"1": "XL1", "2": "XL2"},
        mpn="9HT11-32.768KDZC-T", mfr="TXC", pkg="2012", note="LFCLK crystal")
    add("C13", C, "12pF", "mcu_rf", {"1": "XL1", "2": "GND"}, pkg="0201", note="32.768 kHz load cap")
    add("C14", C, "12pF", "mcu_rf", {"1": "XL2", "2": "GND"}, pkg="0201", note="32.768 kHz load cap")
    add("L3", L, "3.3nH", "mcu_rf", {"1": "RF_ANT", "2": "ANT_MATCH"}, pkg="0201", note="RF series match")
    add("C15", C, "1.0pF", "mcu_rf", {"1": "RF_ANT", "2": "GND"}, pkg="0201", note="RF shunt match")
    add("AE1", ANT, "2.4 GHz", "mcu_rf", {"1": "ANT_MATCH"},
        mpn="ANT1608LL14R2400A", mfr="Yageo", pkg="1608", note="2.4 GHz chip antenna")

    # --- Sheet 3: JBD013VGA-G micro-LED HUD + VEML6030 ambient light sensor ---
    add("U4", HUD, "JBD013VGA-G", "hud_als", {
        "1": "V1V8", "2": "VHUD", "3": "GND",
        "4": "QSPI_SCK", "5": "QSPI_CSN",
        "6": "QSPI_IO0", "7": "QSPI_IO1", "8": "QSPI_IO2", "9": "QSPI_IO3",
        "10": "HUD_RST",
    }, mpn="JBD013VGA-G", mfr="Jade Bird Display", pkg="0.13-in micro-LED + collimator",
        note="640x480 monochrome green micro-LED engine coupled into right lens waveguide; gated via VHUD")
    add("C16", C, "1uF", "hud_als", {"1": "VHUD", "2": "GND"}, pkg="0402", note="HUD LED rail decoupling")
    add("C17", C, "100nF", "hud_als", {"1": "V1V8", "2": "GND"}, pkg="0201", note="HUD logic decoupling")

    add("U5", ALS, "VEML6030X01", "hud_als", {
        "1": "GND", "2": "V1V8", "3": "I2C_SDA", "4": "I2C_SCL", "5": "ALS_INT", "6": "GND",
    }, mpn="VEML6030X01", mfr="Vishay", pkg="OPLGA-6 2x2", note="Auto-brightness sensor for HUD")
    add("C18", C, "100nF", "hud_als", {"1": "V1V8", "2": "GND"}, pkg="0201", note="ALS decoupling")
    add("R13", R, "10k", "hud_als", {"1": "ALS_INT", "2": "V1V8"}, pkg="0201", note="ALS open-drain interrupt pull-up")

    # --- Sheet 4: Variant B only — HM0360 SPI camera + 2.8V LDO + hardware-enforced privacy LED ---
    add("C19", C, "1uF", "vision_cam", {"1": "VCAM_SW", "2": "GND"}, pkg="0201",
        note="VCAM_SW decoupling (0 uA when nPM1304 LS1 is off)")
    add("U7", LDO28, "TCR2EF28", "vision_cam", {
        "1": "VCAM_SW", "2": "GND", "3": "VCAM_SW", "4": "VCAM_2V8",
    }, mpn="TCR2EF28,LM(CT", mfr="Toshiba", pkg="SDFN4 0.8x0.8", dnp=cam_dnp,
        note="2.8 V LDO feeding HM0360 AVDD solely when VCAM_SW is enabled")
    add("C20", C, "1uF", "vision_cam", {"1": "VCAM_2V8", "2": "GND"}, pkg="0201", dnp=cam_dnp,
        note="2.8 V camera AVDD decoupling")
    add("U6", CAM, "HM0360-MWA", "vision_cam", {
        "1": "VCAM_2V8", "2": "VCAM_1V2", "3": "V1V8", "4": "GND",
        "5": "I2C_SDA", "6": "I2C_SCL",
        "7": "CAM_MCLK", "8": "CAM_PCLK", "9": "CAM_SCK",
        "10": "CAM_D0", "11": "CAM_D1", "12": "CAM_TRIG",
    }, mpn="HM0360-MWA", mfr="Himax Imaging", pkg="CSP-30 + micro-lens", dnp=cam_dnp,
        note="AVDD=2.8V (from VCAM_SW->U7), internal DVDD=1.2V decoupled at C21, IOVDD=1.8V matching nRF5340")
    add("C21", C, "1uF", "vision_cam", {"1": "VCAM_1V2", "2": "GND"}, pkg="0201", dnp=cam_dnp,
        note="HM0360 internal 1.2 V core LDO decoupling")

    # Hardware-enforced privacy LED wired straight from VCAM_SW (3.0-4.2 V) to GND via R9 (1.8 kOhm):
    # Rohm SML-P11UT (Vf=1.8 V @ 1 mA) lights reliably across the entire 3.0 V..4.2 V LiPo curve!
    add("R9", R, "1.8k", "vision_cam", {"1": "VCAM_SW", "2": "PRIV_LED_A"}, pkg="0201", dnp=cam_dnp,
        note="Hard-wires front privacy LED directly to VCAM_SW (0.7-1.3 mA over 3.0-4.2 V cell range)")
    add("D3", LED, "SML-P11UT", "vision_cam", {"1": "GND", "2": "PRIV_LED_A"},
        mpn="SML-P11UT", mfr="Rohm", pkg="0402", dnp=cam_dnp,
        note="Front-facing amber-red privacy LED (Vf=1.8 V): impossible to power U7/U6 without lighting D3")

    # --- Sheet 5: Tactile button, wearer status LED, SWD pads ---
    add("SW1", SW, "EVP-BB", "ui", {"1": "SHPHLD", "2": "GND"},
        mpn="EVPBB2A9B000", mfr="Panasonic", pkg="SMD 2.6x1.6", note="Dismiss HUD / trigger snapshot / wake")
    add("C22", C, "100nF", "ui", {"1": "SHPHLD", "2": "GND"}, pkg="0201", note="Button ESD/debounce")
    add("D2", LED, "SML-P11VT", "ui", {"1": "LED_K", "2": "LED_A"},
        mpn="SML-P11VT", mfr="Rohm", pkg="0402", note="Wearer-only status/charging LED")
    add("R10", R, "2.2k", "ui", {"1": "VSYS", "2": "LED_A"}, pkg="0201", note="Status LED current limit")

    add("R11", R, "100R", "ui", {"1": "SWDIO_INT", "2": "SWDIO"}, pkg="0201", note="SWDIO protection")
    add("R12", R, "100R", "ui", {"1": "SWDCLK_INT", "2": "SWDCLK"}, pkg="0201", note="SWDCLK protection")
    for idx, net in enumerate(("SWDIO", "SWDCLK", "nRESET", "UART_TX", "UART_RX", "V1V8", "GND"), start=1):
        add(f"TP{idx}", PAD, net, "ui", {"1": net}, pkg="Pad 0.8 mm", note="Factory test / SWD pad")

    return comps


def netlist(comps: list[Component] | None = None) -> dict[str, set[tuple[str, str]]]:
    nets: dict[str, set[tuple[str, str]]] = defaultdict(set)
    for c in build(variant="B") if comps is None else comps:
        for pnum, net in c.nets.items():
            if net is not None:
                nets[net].add((c.ref, pnum))
    return dict(nets)
