# PRISM naming convention

Use lowercase snake_case for project-owned filenames. Keep the existing Hardware, Software, and Docs directory split.

## Patterns

- Project: prism_mainboard, prism_powerboard, prism_fpga.
- Schematic sheet: prism_<board>_<component_or_function>.kicad_sch.
- Datasheet/reference: <manufacturer>_<part_or_family>_<document_purpose>[_document_id][_revision].pdf.
- Snapshot: prism_<board>_<artifact>_YYYY-MM-DD.ext.
- Backup archive: prism_<board>_backup_YYYY-MM-DD_HH-MM-SS.zip.
- Work recording: prism_work_session_YYYY-MM-DD_HH-MM-SS.mkv.
- Current BOM: prism_<board>_bom.md. Superseded source records live under Hardware/BOM/Archive and include legacy in the filename.

Preserve exact manufacturer part-number spelling in schematics and BOMs. A lowercase filename token is only a search/navigation label, not a replacement part number. A family datasheet is labeled as a family document; it does not select an unconfirmed ordering suffix.

## CAD consistency

A KiCad project, root schematic, PCB, and local preferences share one basename. Sheetfile properties, displayed sheet names, PCB sheet metadata, and project instance names follow the renamed projects. Each project has a local sym-lib-table pointing to clearly named copies of its embedded custom symbol definitions. Existing symbol IDs and footprint IDs are unchanged.

The Vivado project and its .srcs, .hw, and .cache directories share prism_fpga. The top-level source and module are prism_fpga_top. Source paths and top-module settings were updated together.

## Compatibility and provenance exceptions

Keep README.md, .gitignore, fp-lib-table, sym-lib-table, fp-info-cache, project.wpc, and other application-controlled names. Keep footprint filenames that serve as registered footprint IDs, native CAD project suffixes, and Gerber layer suffixes. Preserve vendor part-number filenames, vendor import scripts, and machine-generated saved-webpage resource basenames. The containing page/resource directory identifies their purpose.

PDFs, images, spreadsheets, videos, vendor archive contents, and historical KiCad backup contents are preserved. Archived exports/logs retain their original internal names and timestamps. The filename catalog records how each original path maps to its current path. Do not rewrite archive history to make it appear freshly generated.

Source disagreements (for example, the LP87564W value versus the LP875610/P87561 imported symbol labels) are documented in the BOMs. They must be resolved as engineering decisions, not by cosmetic renaming.
