# DDR routing plan — 2026-11-01

Read-only review of the current integrated PCB, promoted from the distributed-controls candidate. No PCB changes made. The parent reports 604 uncapped unconnected edges and clean geometric DRC/parity. Do not substitute the connectivity inventory's 578 pad-graph deficit for KiCad's complete connectivity count: zone-island connectivity is not fully represented by that graph.

## Placement and selected topology

Coordinates are KiCad millimetres, not enclosure coordinates.

| Part | Function | X | Y | Rotation |
|---|---|---:|---:|---:|
| U1 | XC7Z015-2CLG485I | 128.60 | 114.15 | 0° |
| IC1 | First x16 DDR3, KTDM4G3C618BGIEAT | 156.45 | 106.15 | 180° |
| IC2 | Second x16 DDR3, KTDM4G3C618BGIEAT | 156.40 | 121.50 | 180° |
| R574 | 80.6 Ω clock termination | 164.00 | 131.00 | 0° |
| R575 | DDR reset pull-down | 164.00 | 128.00 | 0° |
| U551 | VTT regulator | 174.00 | 119.00 | 0° |

Use **U1 → IC1 → IC2 → termination** for clock and, initially, shared address/command/control. This follows UG933 Table 5-12: two DDR3 devices require fly-by clock; address/command/control permit fly-by or balanced T. Fly-by avoids a separately balanced branch network here. Data/strobes/masks remain point-to-point to their owning memory device.

Clock pad coordinates: U1 CKP N19=(134.60,115.35), CKN N18=(133.80,115.35); IC1 CKP J7=(154.85,105.75), CKN K7=(154.85,104.95); IC2 CKP J7=(154.80,121.10), CKN K7=(154.80,120.30); R574 pads=(163.49,131.00)/(164.51,131.00). The direct IC1-to-IC2 spacing is 15.35 mm. UG933's inter-device TL1 range is 8.89–19.05 mm, leaving about 3.70 mm of added routing distance before its upper guideline. Do not allow an unrestricted minimum-spanning-tree router to turn the clock into a driver-centered T branch.

R550–R573 provide the 24 address/command/control VTT terminations. Their positions are spread to the right of the memories, roughly X167–174 mm and Y110–127 mm. Route each after the final receiver, with a short tail; do not connect a long separate termination spur. R550/A0's signal land is (169.99,110.00), so its present position needs particular tail-length/placement review after the bus corridor is chosen. Relocate only the necessary termination parts in an isolated candidate if a clean fly-by cannot reach them. Keep VTT distribution short/wide and avoid routing the signal bus through the regulator's noisy supply region.

## Four independent byte groups

| Group | Memory | DQ nets | Mask | Strobe pair |
|---|---|---|---|---|
| 0 | IC1 lower byte | DQL0_0 … DQL7_0 | DM0 | DQSLP_0 / DQSLN_0 |
| 1 | IC1 upper byte | DQU0_0 … DQU7_0 | DM1 | DQSUP_0 / DQSUN_0 |
| 2 | IC2 lower byte | DQL0_1 … DQL7_1 | DM2 | DQSLP_1 / DQSLN_1 |
| 3 | IC2 upper byte | DQU0_1 … DQU7_1 | DM3 | DQSUP_1 / DQSUN_1 |

Sampled CKP/CKN, CAS, DQ, DQS and all four DM nets currently have no tracks. Preserve this grouping during escape and tuning. Bit swaps, if needed, must stay within a byte and be reflected in the schematic/configuration; do not silently swap nets to ease routing.

## Constraints to apply before routing

1. Reserve four narrow byte-lane corridors between the right side of U1 and the corresponding memory pads. Route each DQS pair first, then its eight DQ signals and mask. Prefer one reference environment per byte, matched via counts and short escape neckdowns. Existing 0.8 mm BGA pitch with 0.4572 mm U1 pads permits a 0.10 mm trace between pads at 0.10 mm clearance; the nominal 0.25 mm DDR trace does not fit there. DDR pads are 0.41 mm and likewise require neckdowns for inter-pad escape.
2. Reserve In1.Cu and In4.Cu as GND planes. Use F.Cu/In2.Cu/In3.Cu/B.Cu only where the adjacent reference plane remains continuous. Resolve actual layer impedance with the fabricator before calling any width controlled impedance. Keep signal transition return vias nearby; do not cross a split/void in the reference plane.
3. Apply DDR rules explicitly to DQL*, DQU*, DQS*, DM0–DM3, A0–A14, BA0–BA2, CAS, RAS, WE, CS, CKE, ODT, CKP and CKN. DDR_RESET_N is the un-terminated pull-down reset exception. Make CKP/CKN and each DQS pair explicit in the routing tool; their names are not uniformly `_P`/`_N` suffixed.
4. Route CKP/CKN as the constrained fly-by above, preserving pair spacing and short receiver taps. Route shared address/control through receivers in the same order. Evaluate skew at each receiver, not only the final resistor. Keep the clock path equal to or longer than the DQS path for each byte, per UG933's leveling guidance.
5. Do not route DDR_VRN/VRP, DDR_ZQ_0/1 or PS_DDR_VREF0/1 as long generic controls. Keep their local calibration/reference paths quiet and away from switching nodes. Retain the existing 240 Ω ZQ resistors and verify their package/load placement independently.

## Timing and impedance acceptance

Saved primary reference: `verification/datasheet_text/amd_zynq7000_pcb_design_guide_ug933.txt`, UG933 v1.13.1, pages 64–67, Tables 5-7 through 5-12, plus Appendix A pages 75–76.

- DDR3 single-ended target: **40 Ω ±10%**; differential target: **80 Ω ±10%**.
- Until memory operating rate and speed grade are frozen, use the conservative Table 5-9 limits: **DQ/DM versus DQS ±10 ps per byte; address/control versus CK ±10 ps**. These include package delay. Do not convert them into one universal millimetre tolerance without the actual layer propagation models.
- UG933 recommends maximum data and address/control path length **8.55 in = 217.17 mm**. This is an upper limit, not a placement target.
- Fly-by guidelines: source-to-first TL0 ≤134.62 mm; inter-device TL1 8.89–19.05 mm; final-device-to-termination TL2 ≤25.40 mm; total ≤217.17 mm.
- The baseline nominal termination values 40.2 Ω to VTT and 80.6 Ω across CK are near the guide's 40 Ω/80 Ω values. Confirm them in SI simulation with the final memory model and impedance. DDR3 reset retains its 4.7 kΩ pull-down; do not apply DDR2's CKE/ODT pull-down exception to DDR3.

Appendix A allows larger skew for some combinations of rated/actual speed and faster memory. Do not use those allowances until the exact memory suffix/rating and intended DDR rate are confirmed in the firmware design. Use the conservative limits above meanwhile.

## Package-delay availability and deliverables

The saved `datasheets/amd_xc7z015_clg485_package_pinout.txt` has pin names, banks and I/O metadata, **not per-pin flight times**. No usable per-pin package-delay table was identified in the inspected saved sources. The memory datasheet contains device timing specifications; those are not interchangeable with per-pin package flight time. Obtain authoritative CLG485 delay data and the correct memory package/model before claiming timing closure.

Create a route audit with net, byte group, source/destination ball, receiver order, per-layer PCB length, vias, estimated PCB delay, applicable package delay, total path delay and skew relative to the appropriate strobe/clock. Mark missing package data as missing rather than zero. Include both memory receivers for shared clock/address nets.

First deliverable should be an isolated DDR routing candidate plus uncapped connectivity reduction and unwaived DRC results. Final DDR acceptance additionally needs the above timing audit and model-based SI review. A connectivity-only autorouter result may advance the first milestone, but cannot establish memory interface performance.
