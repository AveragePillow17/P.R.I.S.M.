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
      Libraries/             Symbols, footprints, models, and vendor downloads
      Manufacturing/         Existing Gerber and drill exports
      Exports/               Netlists, schematic PDFs, and board images
    Case/                    Enclosure CAD, drawings, and fabrication exports
  BOM/                       Bills of materials
  References/                PCB and hardware design references
Software/
  Vivado/
    PRISM/                   FPGA project and HDL source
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
- [Power-board KiCad project](Hardware/CAD/KiCAD/prism_powerboard/PRISM_Power/PRISM_Power.kicad_pro)
- [Vivado FPGA project](Software/Vivado/PRISM/PRISM.xpr)

Keep the schematic sheets, PCB, project files, and project-local libraries together inside their existing project directories. KiCad backup archives remain alongside their projects. Vendor packages, import instructions, and model archives are under Libraries.

The Case, STM32, ESP32, GUI, and Network folders are reserved work areas. No implementation files for those areas were present in this backup. GNU-Radio currently contains saved reference material.

The mainboard's XC7Z010 footprint-library entry now uses a project-relative path. Existing personal SamacSys 3D-model references in the source PCB remain as supplied in the backup; those models were not repackaged during this folder reorganization. Vivado's stored project location was updated, and its project-relative source paths were preserved.

This reorganization changes file locations and navigation only. Schematics, PCB geometry, circuit connections, HDL, datasheets, and archived project backups were preserved. The previously generated integrated board is not part of this recovered backup.
