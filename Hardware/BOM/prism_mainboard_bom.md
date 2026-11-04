# PRISM mainboard BOM

Source: active [KiCad schematic](<../CAD/KiCAD/prism_mainboard/prism_mainboard.kicad_sch>). Naming snapshot: 2026-10-01.

85 unique schematic components. Quantities count references; multi-unit symbols are counted once. Values and footprint identifiers are copied exactly from the source. This is a design BOM, not a released purchasing list.

| References | Quantity | Value / part number | Footprint | Local datasheet / reference |
|---|---:|---|---|---|
| C1 | 1 | T494D337K010AT | T494D | [kemet_t494_tantalum_capacitor_datasheet_t2008.pdf](<../Datasheets/Mainboard/kemet_t494_tantalum_capacitor_datasheet_t2008.pdf>) |
| C2, C3, C9, C16, C20, C25, C31, C34, C38, C40, C44, C45 | 12 | 4.7uF | Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder | Not available locally |
| C4, C5, C6, C7, C12, C13, C14, C17, C18, C21, C22, C23, C26, C27, C28, C29, C32, C35, C39, C41, C42, C43, C46, C47, C48, C49 | 26 | 470nF | Capacitor_SMD:C_0402_1005Metric_Pad0.74x0.62mm_HandSolder | Not available locally |
| C8, C24, C30, C33 | 4 | 100uF | Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder | Not available locally |
| C10 | 1 | GRM188R60G106ME47D | CAPC1608X90N | Not available locally |
| C11 | 1 | GRM155R60J474KE19D | CAPC1005X70N | Not available locally |
| C15, C19, C36, C37, C62, C63 | 6 | 47uF | Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder | Not available locally |
| C50, C51, C52, C53 | 4 | 1uF | Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder | Not available locally |
| C54, C55, C58, C59, C60 | 5 | 0.1uF | Capacitor_SMD:C_0402_1005Metric | Not available locally |
| C56 | 1 | 10nF | Capacitor_SMD:C_0402_1005Metric | Not available locally |
| C57 | 1 | 10nF | Capacitor_SMD:C_0402_1005Metric_Pad0.74x0.62mm_HandSolder | Not available locally |
| C61 | 1 | 4.7uF | Capacitor_SMD:C_0402_1005Metric_Pad0.74x0.62mm_HandSolder | Not available locally |
| FB1 | 1 | BLM18SG121TN1D | BLM18EG101TH1D | Not available locally |
| IC1, IC2 | 2 | KTDM4G3C618BGIEAT | BGA96C80P9X16_750X1300X100 | [smartsemi_ktdm4g3c618bgxeat_ddr3_memory_datasheet_rev1_0.pdf](<../Datasheets/Mainboard/smartsemi_ktdm4g3c618bgxeat_ddr3_memory_datasheet_rev1_0.pdf>) |
| IC3 | 1 | USB3320C-EZK | QFN50P500X500X100-33N-D | [microchip_usb3320_usb_ulpi_transceiver_datasheet_ds00001792f.pdf](<../Datasheets/Mainboard/microchip_usb3320_usb_ulpi_transceiver_datasheet_ds00001792f.pdf>) |
| J1 | 1 | 503398-1892 | 5033981892 | [molex_5033981892_microsd_connector_mechanical_drawing.pdf](<../Datasheets/Mainboard/molex_5033981892_microsd_connector_mechanical_drawing.pdf>) |
| J2 | 1 | UJ32-21-C-H-G-HMT-LT-P24-TR | UJ3221CHGHMTLTP24TR | Not available locally |
| R1, R2, R3, R4 | 4 | R | Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder | Not available locally |
| R5, R6 | 2 | 20k | Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder | Not available locally |
| R7, R8 | 2 | 5.1k | Not assigned in source | Not available locally |
| U1 | 1 | XC7Z015-2CLG485I | CLG485_XIL | [amd_zynq7000_soc_overview_datasheet_ds190.pdf](<../Datasheets/Zynq7000/amd_zynq7000_soc_overview_datasheet_ds190.pdf>) |
| U2 | 1 | LMS7002M | AQFN261_11P5X11P5_LIM | [lime_lms7002m_rf_transceiver_datasheet_v3_1r00.pdf](<../Datasheets/LMS7002M/lime_lms7002m_rf_transceiver_datasheet_v3_1r00.pdf>) |
| U3, U8 | 2 | PEC16-4220F-S0024 | PEC164120FS0012 | [bourns_pec16_rotary_encoder_datasheet.pdf](<../Datasheets/Mainboard/bourns_pec16_rotary_encoder_datasheet.pdf>) |
| U4, U5, U6, U7 | 4 | AMS1117-1.8 | Package_TO_SOT_SMD:SOT-223-3_TabPin2 | Not available locally |

## Source details requiring clarification

- U1 is XC7Z015-2CLG485I in the active schematic. The archived part-selection note lists XC7Z010 alternatives; those were not substituted into this BOM.
- R1 through R4 retain the unresolved value R. R7 and R8 have no footprint assignment in the source.
- PEC16-4220F-S0024 symbols retain the source PEC164120FS0012 footprint identifier. This naming pass does not verify their mechanical compatibility.

Archived records: [original component selection](<Archive/prism_component_selection_legacy.txt>).

Combined quantities, supplier links, pricing, and sourcing issues: [Excel bill of materials](prism_bill_of_materials.xlsx).
