# Routing constraints review — 2026-10-30

Read-only review of the 420-site revision 003 board. No copper or source generator changes made.

## Actual workload

KiCad connectivity reports **1,037 unconnected edges** after `BuildConnectivity()`, `RecalculateRatsnest()` and `GetUnconnectedCount(False)`. The previous DRC JSON contains only 499 reported unconnected items; that is not the complete workload. Milestone acceptance must use the uncapped connectivity count plus DRC, not the capped report alone.

## Escape geometry

| Device | Measured geometry | Consequence at 0.10 mm clearance |
|---|---|---|
| U1 FPGA | 0.80 mm pitch, 0.4572 mm round pads | Straight gap 0.3428 mm. One 0.10 mm trace fits with 0.10 mm clearance each side; 0.20 mm default and 0.25 mm DDR widths do not. Use short, explicitly constrained escape neckdowns, then appropriate impedance widths. |
| IC1/IC2 DDR | 0.80 mm pitch, 0.41 mm pads | Straight gap 0.39 mm. One 0.10 mm trace fits; 0.20/0.25 mm do not. |
| U2 LMS7002M | Staggered 0.333 mm XY coordinate increments; nearest pad centers 0.470933 mm, pads 0.3556 mm | Nearest edge gap 0.115333 mm cannot carry a 0.10 mm trace plus two 0.10 mm clearances. Inner rows require via-in-pad escape. |

U2's current 0.45 mm minimum via gives only 0.068133 mm clearance to a neighboring 0.3556 mm pad when centered in a land. Even a 0.40 mm via gives only 0.093133 mm. These violate the current 0.10 mm requirement. A 0.35 mm land/0.15 mm drill via fits the arithmetic with 0.10 mm radial annulus, but its drilling, aspect ratio, registration and filled/capped process require fabricator approval; this is not an approved manufacturing recommendation. Do not simply allow open plated holes in solder lands or remove unused IC pads to force a route.

Manufacturer source already saved in the project: `verification/datasheet_text/lime_lms7002m_pcb_layout_recommendations.txt`, pages 1–2. Lime specifies 0.35 mm PCB pads, says inner rows require via-in-pad, and recommends resin filling and metal caps for those vias. Ordinary through vias are permitted for its central thermal pad. Its six-layer example uses L2 ground and routes inner pins on the bottom. The source's wording for via annulus must be checked against its drawing before translating to CAD dimensions.

## Autorouter exclusions and corrections

- Preserve In1.Cu and In4.Cu as continuous GND reference planes; generic routing must use F.Cu, In2.Cu, In3.Cu and B.Cu only. Preserve all existing keepouts and the original board checkpoint. Verify that DSN export represents planes, keepouts and tracks correctly.
- Do not generic-route RF port/matching/bias nets, DDR buses, USB differential pair, processor/RF clocks, LMS digital clock/data interfaces, regulator switch/feedback nets, battery paths or sensitive analog references. A local autorouter can be used for explicitly whitelisted low-speed controls first. A zero-unconnected result alone is not a high-speed routing qualification.
- DDR net-class patterns omit **DM0–DM3 and DDR_RESET_N**. Include them explicitly alongside DQL*, DQU*, DQS*, A0–A14, BA0–BA2, CAS, RAS, WE, CS, CKE, ODT, CKP and CKN. Keep DDR_VRN/VRP, ZQ and VREF connections short and quiet; do not route them as long generic control wires.
- Current effective classes measured through pcbnew are A0/DQL0_0/CKP→DDR40_PRELIM, DM0→Default, DIQ1_D0→LMS_DIGITAL, USB_DP→USB90_PRELIM and TX_LOW_P→RF50_PRELIM. The parent observed a DSN missing DDR40_PRELIM: investigate exporter grouping before routing and validate exported widths/net assignments rather than assuming the project class transferred.
- `TX_*`/`RX_*` groups contain differential device legs, single-ended 50-ohm paths and DC bias feeds. They cannot all share one meaningful 50-ohm rule. Existing `_BIAS_*` nets are a particular example.
- Clock nets PS_CLK*, RF_*CLK*, RF_TCXO_OUT and FT_XTAL_* need explicit treatment. SD_CLK* and the SD bus need timing/return-path review. LMS TXNRX1/2 and SDR source-synchronous timing must be considered alongside DIQ*, MCLK*, FCLK* and EN_IQSEL*.
- POWER patterns omit USB_VBUS_*, USB_3V3, FT_1V8, FT_PHY_3V3, FT_PLL_3V3, LMS_CORE_1V25 and LMS_INT_* supply/decoupling nets. BB33_L1/L2, PWR_SW_* and opaque PWR_N* nets must be classified by their attached pins before routing. Net naming alone is insufficient.
- CKP/CKN and DQS pairs do not use the common KiCad `_P`/`_N` suffix convention consistently. Verify explicit differential pairing in whichever routing tool is used; do not presume pair recognition. Apply DDR byte-lane skew/length and address/control topology constraints separately from general net classes.

The widths named RF50_PRELIM, DDR40_PRELIM and USB90_PRELIM remain unverified against a fabricator-approved stackup. Neckdowns, reference transitions, via stubs and return vias must be included in later SI review. Thermal-pad connectivity is also incomplete and must be treated as functional ground routing rather than cosmetic via stitching.
