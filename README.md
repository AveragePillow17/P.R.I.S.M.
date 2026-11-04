# P.R.I.S.M.

Portable Radio Instrument for Signal Monitoring.

## Project layout

```text
Hardware/
  Datasheets/                 Component datasheets and hardware technical manuals
  CAD/
    KiCAD/
      prism_mainboard/       Mainboard schematic, PCB, and project backups
      prism_powerboard/      Power-board project and backups
      prism_integrated/      Combined engineering review project and temporary BOM
      Libraries/             Symbols, footprints, models, and vendor downloads
      Manufacturing/         Existing Gerber and drill exports
      Exports/               Netlists, schematic PDFs, and board images
    Case/                    Enclosure CAD, drawings, and fabrication exports
  BOM/                       Bills of materials
  References/                PCB and hardware design references
Software/
  Vivado/
    prism_fpga/              FPGA project and HDL source
    References/              Vivado and FPGA tool documentation
  Firmware/
    STM32/                   STM32 firmware, board support, and tests
    ESP32/                   ESP32 firmware, board support, and tests
  ARM-Linux/
    GUI/                     Device user interface
    GNU-Radio/               Flowgraphs, DSP modules, and GNU Radio references
    Network/                 Network communication applications and protocols
Docs/
  Architecture/              System-level block diagrams
  Planning/                  Project schedules
  References/                General SDR research
  Media/Videos/              Existing project recordings
```

## Open the existing projects

- [Mainboard KiCad project](Hardware/CAD/KiCAD/prism_mainboard/prism_mainboard.kicad_pro)
- [Power-board KiCad project](Hardware/CAD/KiCAD/prism_powerboard/prism_powerboard.kicad_pro)
- [Integrated KiCad review project](Hardware/CAD/KiCAD/prism_integrated/prism_integrated.kicad_pro) — schematic and unrouted PCB placement; see its [temporary BOM](Hardware/CAD/KiCAD/prism_integrated/prism_integrated_temporary_bom.md) and [engineering audit](Hardware/CAD/KiCAD/prism_integrated/prism_integrated_engineering_audit.md) before approval or fabrication.
- [Vivado FPGA project](Software/Vivado/prism_fpga/prism_fpga.xpr)

Keep the schematic sheets, PCB, project files, and project-local libraries together inside their existing project directories. KiCad backup archives remain alongside their projects. Vendor packages, import instructions, and model archives are under Libraries.

The Case, STM32, ESP32, GUI, and Network folders are reserved work areas. No implementation files for those areas were present in this backup. GNU-Radio currently contains saved reference material.

Each board has a project-local custom symbol table with descriptive symbol-library filenames. Original symbol IDs and footprint IDs are preserved. The mainboard's XC7Z010 footprint-library entry uses a project-relative path. Existing personal SamacSys 3D-model references in the source PCB remain as supplied in the backup; those models were not repackaged during this folder reorganization. Vivado's stored project location was updated, and its project-relative source paths were preserved.

Filenames, project metadata, sheet labels, and the FPGA top-module identifier are standardized. Electrical connections, component values, PCB geometry, and HDL behavior are preserved. The previously generated integrated board is not part of this recovered backup.

The new `prism_integrated` review project combines the recovered boards, corrects documented source issues, and proposes one USB-C port for UART, JTAG, and 5 V power. Its source boards are preserved. Replacement parts remain pending approval; clocks, RF interfaces, battery power decisions, exact passive selections, and routing are incomplete.

## Naming and component navigation

- [Naming convention](Docs/prism_naming_convention.md)
- [Old-to-new filename catalog](Docs/prism_file_catalog.json)
- [Datasheet index](Hardware/Datasheets/prism_datasheet_index.md)
- [Component naming index](Hardware/BOM/prism_component_index.md)
- [Excel bill of materials](Hardware/BOM/prism_bill_of_materials.xlsx)
- [Mainboard BOM](Hardware/BOM/prism_mainboard_bom.md)
- [Powerboard BOM](Hardware/BOM/prism_powerboard_bom.md)
- [Reference index](Docs/References/prism_reference_index.md)
