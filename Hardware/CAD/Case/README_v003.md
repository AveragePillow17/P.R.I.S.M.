# PRISM portable enclosure prototype

Open `prism_v003/prism_v003.FCStd` or the assembly STEP. Six individual STL files are supplied: base, lid, battery cradle, left/right display clamps and fit coupon. The case is 214 × 138 × 49.4 mm, excluding encoder shafts and connectors. The board is 204 × 128 mm with six M3 mounting positions and 4 mm copper exclusion radii.

The parameters allocate a professionally assembled, matched and insulated four-cell 18650 1S4P pack, 86 × 74 × 23 mm, and a Waveshare 3.5inch Capacitive Touch LCD. These are provisional fit envelopes. The design does not accommodate an unverified alternative cell size by assumption.

Print the fit coupon first. PETG prototype starting settings: 0.2 mm layers, four walls, 30% infill. Base needs at least 218 × 142 mm build area with a 2 mm brim. STL parts are individually oriented on the print bed; the lid prints outer face down. Support requirements around side openings depend on slicer and printer.

Install pack insulation and straps in the removable cradle, fasten the cradle, seat the six captive M3 nuts, then install the PCB with M3 × 6 screws. Fit the SMA harnesses, insulated remote NTC, battery and display cables with strain relief. Fit a compliant display-border gasket and rear clamps before the lid. Check screw engagement physically; do not allow screw ends to enter the cell bay or load the active display glass. Display and harness assembly details require a physical sample.

CAD now uses a right-handed coordinate system aligned to KiCad STEP: plan Y is reflected about the case centerline. The display clamp has relief around two actual PCB component models. All six printable parts are valid single closed solids; 27 nominated interference tests pass against available PCB models and component envelopes.

**This is a fit prototype, not a complete fit certification.** Several component models are unavailable, including the new RF chokes. Their maximum 3.554 mm height leaves only approximately 0.246 mm below the current display rear allocation when vertically overlapping; that margin needs increased clearance or physical confirmation before a final print. Battery envelope, display depth, connector access, cables, fasteners, thermal behavior and printer tolerances are not fully validated. The electrical battery protection and reset issues in `../KiCAD/prism_integrated/revision_003.md` remain blockers to powered assembly.
