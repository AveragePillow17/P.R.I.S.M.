# PRISM powerboard BOM

Source: active [KiCad schematic](<../CAD/KiCAD/prism_powerboard/prism_powerboard.kicad_sch>). Naming snapshot: 2026-10-01.

49 unique schematic components. Quantities count references; multi-unit symbols are counted once. Values and footprint identifiers are copied exactly from the source. This is a design BOM, not a released purchasing list.

| References | Quantity | Value / part number | Footprint | Local datasheet / reference |
|---|---:|---|---|---|
| C1, C6, C7 | 3 | 100nF | Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder | Not available locally |
| C2 | 1 | 47nF | Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder | Not available locally |
| C3 | 1 | 1uF | Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder | Not available locally |
| C4, C5, C9 | 3 | 10uF | Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder | Not available locally |
| C8 | 1 | 4.7uF | Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder | Not available locally |
| C14, C15, C16, C17 | 4 | 10uF | Capacitor_SMD:C_0805_2012Metric | Not available locally |
| C18, C19, C44, C46 | 4 | 22uF | Capacitor_SMD:C_1206_3216Metric | Not available locally |
| C20, C43, C45, C47 | 4 | 47uF | Capacitor_SMD:C_1206_3216Metric | Not available locally |
| C41 | 1 | 100nF | Capacitor_SMD:C_01005_0402Metric | Not available locally |
| C42 | 1 | 100nF | Capacitor_SMD:C_0201_0603Metric | Not available locally |
| IC2 | 1 | LP87564WRNFTQ1 | LP87564RNFRQ1:RNF0026C | [ti_lp87564w_q1_otp_technical_reference_manual.pdf](<../Datasheets/PowerDevices/ti_lp87564w_q1_otp_technical_reference_manual.pdf>) |
| J1 | 1 | UJ32-21-C-H-G-HMT-LT-P24-TR | LIB_UJ32-21-C-H-G-HMT-LT-P24-TR:UJ3221CHGHMTLTP24TR | Not available locally |
| L1 | 1 | 2.2uH | Inductor_SMD:L_0805_2012Metric_Pad1.05x1.20mm_HandSolder | Not available locally |
| L5, L6, L7, L8 | 4 | 0.47uH | Inductor_SMD:L_Vishay_IHLP-1616 | Not available locally |
| Q1, Q2 | 2 | AO3400A | Package_TO_SOT_SMD:SOT-23 | Not available locally |
| R1, R2, R3, R4, R5, R6 | 6 | 10k | Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder | Not available locally |
| R7 | 1 | 5.23k | Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder | Not available locally |
| R8 | 1 | 30.1k | Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder | Not available locally |
| R9 | 1 | 260 | Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder | Not available locally |
| R10 | 1 | 2.2k | Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder | Not available locally |
| R11 | 1 | 330 | Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder | Not available locally |
| TH1 | 1 | Thermistor_NTC_10k | Resistor_THT:R_Axial_DIN0204_L3.6mm_D1.6mm_P2.54mm_Vertical | Not available locally |
| U1 | 1 | STM32G031F6Px | Package_SO:TSSOP-20_4.4x6.5mm_P0.65mm | [st_stm32g031x4_x6_x8_microcontroller_datasheet_ds12992_rev04.pdf](<../Datasheets/st_stm32g031x4_x6_x8_microcontroller_datasheet_ds12992_rev04.pdf>) |
| U2 | 1 | BQ25895RTW | BQ25895:RTW0024H | [ti_bq25895_battery_charger_datasheet.pdf](<../Datasheets/PowerDevices/ti_bq25895_battery_charger_datasheet.pdf>) |
| U3 | 1 | BQ297xy | Package_SON:WSON-6_1.5x1.5mm_P0.5mm | [ti_bq297xx_battery_protection_datasheet_source_bq2970.pdf](<../Datasheets/PowerDevices/ti_bq297xx_battery_protection_datasheet_source_bq2970.pdf>) |
| U4 | 1 | MAX17048G+T10 | MAX17048G:21-0168E_T822-3_MXM | [maxim_max17048_max17049_fuel_gauge_datasheet_rev07.pdf](<../Datasheets/PowerDevices/maxim_max17048_max17049_fuel_gauge_datasheet_rev07.pdf>) |
| U5 | 1 | AMS1117-1.8 | Package_TO_SOT_SMD:SOT-223-3_TabPin2 | Not available locally |

## Source details requiring clarification

- IC2 has value LP87564WRNFTQ1, while its cached symbol ID is SamacSys:LP875610RNFTQ1. The downloaded LP87564RNFRQ1 library contains a P87561IRNFRQ1 symbol. These conflicting source identifiers are retained and documented, not silently treated as interchangeable.
- STM32G031F6Px and BQ297xy remain family/variant placeholders exactly as recorded in the schematic.
- The old exported CSV includes a malformed/unnamed connection-pad row. It is preserved in Archive; this current BOM is derived from schematic components.

Archived records: [original component selection](<Archive/prism_component_selection_legacy.txt>) and [original powerboard BOM export](<Archive/prism_powerboard_bom_legacy.csv>).

Combined quantities, supplier links, pricing, and sourcing issues: [Excel bill of materials](prism_bill_of_materials.xlsx).
