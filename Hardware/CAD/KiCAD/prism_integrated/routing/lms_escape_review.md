# Isolated LMS via-in-pad escape candidate

Files: `lms_escape_candidate.kicad_pcb`, matching project/rules, `lms_escape_manifest.json`, `lms_escape_drc.json`, and reproducible `build_lms_escape_candidate.py`. The active board was not modified; its SHA-256 is recorded and asserted by the generator.

Added **97 through vias** centered on connected inner U2 signal/supply/ground lands, excluding all no-connect nets, the center thermal pad, outer two staggered pad rows and one already-fanned-out GND land. This includes 22 GND and 75 signal/supply vias. Every new via is explicitly **filled and capped**, not tented. The exposed center thermal pad still requires a separate thermal-via/ground plan.

Dimensions: 0.35 mm copper diameter, 0.15 mm drill and 0.10 mm radial annulus. Only the candidate project's minimum via/drill dimensions were changed to accommodate this design; copper clearance, hole-to-copper and hole-to-hole rules were not relaxed. Existing 0.3556 mm IC lands remain unchanged.

Nearest staggered pad spacing is 0.470933 mm. Ideal nominal geometry therefore gives:

- Via copper to adjacent IC land: **0.118133 mm**, versus 0.10 mm required.
- Drill edge to adjacent land copper: **0.218133 mm**, versus 0.20 mm required.
- Adjacent equal drill edge spacing: **0.320933 mm**, versus the existing 0.25 mm minimum.

KiCad DRC reports **zero clearance, hole-spacing, annulus, via-size or drill-size violations**. It reports **75 dangling vias**, all the new non-GND escape stubs that still need routing on other layers. These findings are retained; no exclusions were added. The candidate is incomplete and must not be presented as DRC-clean overall.

Fresh-load connectivity improves **1,037 → 1,016 unconnected edges** by joining inner GND lands to existing reference planes. The 75 non-GND vias provide access but do not complete those nets. DRC's unconnected report remains capped at 499. Always reload the saved board before measuring uncapped connectivity: a count read immediately after zone filling produced an inconsistent result during this experiment.

The [JLCPCB published capability table](https://jlcpcb.com/capabilities/Capabilities), checked 2026-10-30, lists multilayer 0.15 mm drilling and 0.15/0.25 mm minimum via hole/diameter; it identifies 0.15 mm drilling as a cost-increasing option and 0.20 mm as preferred. Thus 0.15/0.35 mm is within the listed size capability, but this does not approve the complete fabrication package. Select the filled/capped via-in-pad process explicitly and obtain a DFM review of registration, plating/cap flatness, soldermask, assembly and actual stackup. Confirm the selected 1.6 mm board's approximately 10.7:1 drill aspect ratio with the fabricator. PCBWay needs an independent quotation/DFM review; JLCPCB's table is not evidence of PCBWay capability.

Lime's saved PCB-layout application note requires inner-pad via-in-pad escape and recommends resin filling with a metal cap. No component pads were deleted, no net was renamed and no signal net was connected to a ground plane to reduce the count.

Before merging, match the manifest source hash against the parent baseline, add only the listed via objects, preserve the parent's newly routed tracks, refill zones, reload and rerun DRC. Maintain the candidate drilling dimensions in the merged project; `pcbnew.SaveBoard` can copy source project settings to the destination and overwrite overrides written beforehand.
