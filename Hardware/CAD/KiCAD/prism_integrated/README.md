# PRISM integrated KiCad engineering prototype

**Current: revision 003, 2026-10-30 — NOT FOR FABRICATION.** Open `prism_integrated.kicad_pro`. Read [current engineering status and release blockers](revision_003.md) first. There are 420 PCB sites and 34 schematic pages. Latest checks show zero ERC findings, zero geometric DRC findings, zero parity mismatches, and **499 reported unconnected items**. Signal and power routing remain incomplete.

Use [current BOM](prism_integrated_bom_v003.csv), [grouped purchasing BOM](prism_integrated_purchase_bom_v003.csv), and [enclosure instructions](../../Case/README_v003.md). The portable assembly workbook is in the project `outputs/01a188ec-d6f1-7ba3-af05-7313175acf44` folder. Source libraries are project-local. Battery current protection, hardware fault reset, RF matching, routing, thermal and physical fit qualification remain open. No fabrication release is supplied.

## Historical v002 notes — superseded by revision_003.md

**Engineering review v0.02 — incomplete; not for fabrication.** Combines the recovered mainboard and powerboard and proposes one USB-C port for JTAG, UART and 5 V power. The original projects are preserved.

Open [prism_integrated.kicad_pro](prism_integrated.kicad_pro) in KiCad 10. The [root schematic](prism_integrated.kicad_sch) and [PCB placement](prism_integrated.kicad_pcb) share the project basename. Project-local symbol/footprint tables are included. New components have an Approval field; their values are proposals.

Read [engineering audit](prism_integrated_engineering_audit.md) before editing or approving. Review [temporary BOM](prism_integrated_temporary_bom.md) / [CSV](prism_integrated_temporary_bom.csv); the [full BOM](prism_integrated_bom.md) / [CSV](prism_integrated_bom.csv) includes every placed component. [Component audit](verification/prism_integrated_component_audit.csv) records datasheet evidence and unresolved qualifications individually.

The PCB is an unrouted placement on a provisional 204 x 128 mm six-layer outline. ERC/DRC failures are retained in verification, with zero schematic/PCB parity mismatches in the latest run. No Gerbers or fabrication release are supplied. Remaining decisions include battery-compatible 3.3 V conversion, RF/processor clock plans, RF interfaces, battery/charge specification, passive MPNs, enclosure and stackup/routing.

The shared connector supports an FT2232H MPSSE JTAG channel and a Zynq UART channel. USB charging requires a Type-C source advertising 1.5 A or 3 A; a default-current host powers the bridge while the radio uses its battery. USB PD is not implemented. Host cable recognition and enumeration/suspend behavior require configuration and hardware validation.

`tools/` contains reproducible source extraction, design construction and verification utilities. Construction scripts rebuild the draft and will overwrite manual candidate edits; use them only deliberately. After schematic edits, export a fresh KiCad XML netlist before running layout synchronization. The final source files and the exported verification reports are the deliverables.
