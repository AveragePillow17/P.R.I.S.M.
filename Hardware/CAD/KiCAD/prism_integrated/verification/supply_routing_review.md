# Supply connectivity review — 2026-11-01

Scope: current connectivity milestone only. No board edits, battery redesign, or electrical release. Reviewed `prism_integrated.kicad_pcb` SHA-256 `3f6d84838bbc239fd59cc0bdf284074ce96cc16e300ee7c8787fbda4b20ea4af`, `remaining_net_islands.json`, and `tools/power_distribution_candidate.py`. KiCad reports **604 missing connections**; the pad-island report totals 578 because these metrics count different connectivity objects.

All coordinates below are absolute KiCad millimetres. Proposed corridors are topology/placement recommendations, not DRC-checked traces. Preserve both continuous ground layers.

## Immediate supply work

| Net | Missing links | Source | Recommended copper |
|---|---:|---|---|
| USB_3V3 | 24 | U202.5 at (230.137,171.050) | A bounded local distribution area in the USB section; 0.6–0.8 mm main feed and 0.3–0.4 mm branches. Neck down only at fine-pitch pads. |
| FT_1V8 | 7 | **U201.49** at (250.750,151.325) | Small local island or 0.4–0.5 mm tree joining U201.12/.37/.64 and its own capacitors. This is the FTDI internal regulator output, not the system 1.8 V rail. |
| +1V8_AON | 17 | U105.1 at (224.850,109.537) | 0.4–0.5 mm local spine around U101/U105; 0.25–0.3 mm low-current branches to pullups, service connector, and test point. |
| FT_PHY_3V3 | 3 | FB201.2 at (242.787,147.000) | Separate filtered branch to U201.4 (241.325,154.750); 0.3–0.4 mm. |
| FT_PLL_3V3 | 3 | FB202.2 at (247.787,147.000) | Separate filtered branch to U201.9 (241.325,157.250); 0.3–0.4 mm. |

These five nets account for **54 missing links**. Widths are conservative routing starting points, not a completed thermal/current qualification.

The existing F.Cu `+3V3_TARGET` pour occupies the USB/power section. A new USB_3V3 pour must have its own net and explicit higher priority, or use a bounded area on In2.Cu that displaces the existing core supply only where no core loads exist. Suggested inspection region: x224–269, y145–174. An FT_1V8 island can use a different layer around x239–255, y150–169. Do not silently overlap same-priority different-net zones. Refill and inspect necks, islands, and clearance after each change; do not replace the continuous In1/In4 ground references.

## Concrete short connections

| Connection | Pad coordinates | Straight-line distance / constraint |
|---|---|---|
| U105.1 → C302.1, +1V8_AON | (224.850,109.537) → (225.225,111.500) | 2.00 mm; output bypass should be the first local branch. Use a short 0.2 mm pad escape then widen. |
| U202.5 → C208.1, USB_3V3 | (230.137,171.050) → (226.225,169.000) | 4.42 mm; route directly and keep its GND return local. A closer output capacitor would improve this. |
| U209.8 → C207.1, USB_3V3 | (262.475,155.095) → (264.520,156.000) | 2.24 mm; suitable short local bypass branch. |
| U201.56 → C216.1, USB_3V3 | (247.250,151.325) → (247.520,149.000) | 2.34 mm; escape away from package before widening. |
| U201.50 → C217.1, USB_3V3 | (250.250,151.325) → (251.520,149.000) | 2.65 mm; internal-regulator input bypass. |
| U201.59 → C215.1, USB_3V3 | (245.750,151.325) → (243.520,149.000) | 3.22 mm; pin59 is a pullup/control supply connection, not VREGOUT. |
| U207.6 → C202.1, USB_SLEW_CT | (241.950,172.250) → (242.520,169.000) | 3.30 mm; quiet 0.2 mm trace, away from VBUS switching copper. |
| U601.3 → joined R601.2/R602.1, BB33_FB | (238.600,118.500) → (238.510,124.000)/(239.990,124.000) | Join resistor midpoint with 0.2 mm trace, then route feedback away from both switch nets. Kelvin-sense the output side of R601. |

Remaining AON endpoints are already identified by the island report. The two remote POR pullups R305/R306 are at (187.490,116.000)/(187.490,123.000); J102.1 is (235.000,140.000); TP1004.1 is (270.000,114.500); R230.1 is (253.490,138.000). These are low-current branches and do not justify expanding AON into a board-wide plane.

## Placement constraints before closing sensitive local nets

- **FT_1V8 output capacitor is too remote for a good local regulator loop:** C206.1 is (248.050,168.000), 16.89 mm from VREGOUT U201.49. Place this capacitor near pin49 before treating the rail as complete. The present 100 nF core capacitors also need pairing near pins12/37/64; an electrically connected remote plane does not replace a local bypass loop.
- **U101 local bypass is remote:** U101.4 is (216.653,103.387), while C226.1 is (214.020,112.500), 9.49 mm away. C302 correctly serves U105 but does not replace a close U101 capacitor.
- The filtered FTDI capacitors are upstream of long branches: C210.1 (240.725,144.000)/C211.1 (241.520,142.500) serve PHY pin4 at y154.750; C212.1 (246.225,144.000)/C213.1 (249.520,144.000) serve PLL pin9 at y157.250. Keep each bead upstream and move/pair its bypass capacitors on the IC side near the relevant supply pin. Never bridge either bead with USB_3V3 copper.
- **Do not route the PMIC switch nets as currently placed merely to remove airwires.** IC102 switch pads are near x228–229,y92–95, but L105–L108 input pads are at x251.605 and y107.912/100.412/77.912/85.412, approximately 23–28 mm away. Their input capacitors, inductors, output capacitors, and feedback points require a compact switching-regulator placement first.
- U601 switch pins L1 are at (241.400,120.000/120.500), L2 at (238.600,120.000/120.500), but L601 pads are (244.815,119.000)/(247.185,119.000). Reorient/reposition the inductor to shorten both paths before routing wide switch copper. A broad 9 mm switching trace is not an acceptable substitute for a compact loop.
- BQ25895 local boost/bootstrap nodes PWR_N001/PWR_N007/PWR_N009 should remain local loops. For example U102.23 (213.040,92.462) to C101.2 (211.790,87.412) is 5.20 mm. The nearby charger inductor and bypass cluster need the same placement attention; avoid turning these into planes.

## Helper limitations and validation

`power_distribution_candidate.py` starts from `routing/ground_connected.kicad_pcb`, not the current board. **Do not rerun it over the main project**: doing so would discard later work. It inserts vias at all selected top-side pads and builds large supply pours; it neither places local decoupling optimally nor verifies power impedance. Any new helper should load the current board into a distinct candidate, preserve its existing copper, and add only the named supply connections.

For each candidate: refill zones; run DRC including connectivity; confirm no new shorts/clearance errors; inspect zone necks and the short IC–capacitor–GND loops; record the source hash and actual remaining count. Keep filled/capped via-in-pad requirements explicit if used. No new manufacturing claim follows from a lower airwire count.

Source for FTDI supply roles: [FT2232H datasheet](https://ftdichip.com/wp-content/uploads/2020/07/DS_FT2232H.pdf), common-pins table and internal-regulator description; the saved manufacturer text confirms VREGOUT49 must connect externally to VCORE12/37/64 and its 3.3 µF capacitor.
