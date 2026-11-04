# PRISM integrated temporary BOM — approval pending

Review v0.02, 2026-10-03. No new part or replacement has been approved. Parts below are already represented in the draft schematic/layout unless explicitly listed as a future decision. Generic retained passives are included because the source projects never selected their manufacturer, voltage/power rating or tolerance.

Approve exact devices and ratings, then resolve the release blockers in [engineering audit](prism_integrated_engineering_audit.md). Approval alone does not make this layout ready for manufacture.

## New or replaced devices with selected candidate MPNs

| References | Qty | Candidate value / MPN | Footprint | Approval / validation |
|---|---:|---|---|---|
| U209 | 1 | 93LC46BT-I/SN | Package_SO:SOIC-8_3.9x4.9mm_P1.27mm | PENDING; DOCUMENTED REVIEW; RELEASE VALIDATION OPEN |
| Y201 | 1 | ABM8-12.000MHZ-B2-T | Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm | PENDING; DOCUMENTED REVIEW; RELEASE VALIDATION OPEN |
| U202 | 1 | AP2112K-3.3TRG1 | Package_TO_SOT_SMD:SOT-23-5 | PENDING; DOCUMENTED REVIEW; RELEASE VALIDATION OPEN |
| J101 | 1 | B2B-PH-K-S(LF)(SN) | Connector_JST:JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical | PENDING; DOCUMENTED REVIEW; RELEASE VALIDATION OPEN |
| FB201, FB202 | 2 | BLM18SG121TN1D | Inductor_SMD:L_0603_1608Metric | PENDING; DOCUMENTED REVIEW; RELEASE VALIDATION OPEN |
| U103 | 1 | BQ29700DSER | Package_SON:WSON-6_1.5x1.5mm_P0.5mm | PENDING REPLACEMENT; DOCUMENTED REVIEW; RELEASE VALIDATION OPEN |
| U201 | 1 | FT2232HL | Package_QFP:LQFP-64_10x10mm_P0.5mm | PENDING; DOCUMENTED REVIEW; RELEASE VALIDATION OPEN |
| Q201, Q202, Q203, Q204, Q205, Q301 | 6 | MMBT3904-7-F | Package_TO_SOT_SMD:SOT-23 | PENDING; DOCUMENTED REVIEW; RELEASE VALIDATION OPEN |
| U203, U204, U208, U210 | 4 | SN74LVC2G125DCUR | Package_SO:VSSOP-8_2.3x2mm_P0.5mm | PENDING; DOCUMENTED REVIEW; RELEASE VALIDATION OPEN |
| U101 | 1 | STM32G031F6P6 | Package_SO:TSSOP-20_4.4x6.5mm_P0.65mm | PENDING REPLACEMENT; DOCUMENTED REVIEW; RELEASE VALIDATION OPEN |
| U206 | 1 | TPD2EUSB30DRTR | Package_TO_SOT_SMD:Texas_DRT-3 | PENDING; DOCUMENTED REVIEW; RELEASE VALIDATION OPEN |
| U207 | 1 | TPS22965DSGR | Package_SON:Texas_DSG0008A_WSON-8-1EP_2x2mm_P0.5mm_EP0.9x1.6mm | PENDING; DOCUMENTED REVIEW; RELEASE VALIDATION OPEN |
| U4, U6, U105 | 3 | TPS74518PQWDRVRQ1 | Package_SON:WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm | PENDING REPLACEMENT; DOCUMENTED REVIEW; RELEASE VALIDATION OPEN |
| U5, U7 | 2 | TPS74618PQWDRVRQ1 | Package_SON:WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm | PENDING REPLACEMENT; DOCUMENTED REVIEW; RELEASE VALIDATION OPEN |
| U205 | 1 | TUSB320LAIRWBR | Package_DFN_QFN:Texas_X2QFN-12_1.6x1.6mm_P0.4mm | PENDING; DOCUMENTED REVIEW; RELEASE VALIDATION OPEN |
| L101 | 1 | XAL4020-102MEC | Inductor_SMD:L_Coilcraft_XAL4020-XXX | PENDING VALUE SELECTION; DOCUMENTED REVIEW; RELEASE VALIDATION OPEN |
| L105, L106, L107, L108 | 4 | XFL4020-471MEC | prism_integrated:L_Coilcraft_XFL4020-XXX | PENDING VALUE SELECTION; DOCUMENTED REVIEW; RELEASE VALIDATION OPEN |

## Support components and retained parts awaiting qualification

| References | Qty | Candidate value / MPN | Footprint | Approval / validation |
|---|---:|---|---|---|
| C54, C55, C58, C59, C60 | 5 | 0.1uF | Capacitor_SMD:C_0402_1005Metric | SOURCE RETAINED; PART SELECTION REQUIRED |
| R217, R218, R220, R222, R223, R224 | 6 | 100k | Resistor_SMD:R_0805_2012Metric | PENDING; PART SELECTION REQUIRED |
| C141 | 1 | 100nF | Capacitor_SMD:C_01005_0402Metric | SOURCE RETAINED; PART SELECTION REQUIRED |
| C142 | 1 | 100nF | Capacitor_SMD:C_0201_0603Metric | SOURCE RETAINED; PART SELECTION REQUIRED |
| C201, C207, C211, C213, C214, C215, C216, C217, C218, C219, C220, C221, C222, C223, C224, C225, C226 | 17 | 100nF | Capacitor_SMD:C_0805_2012Metric | PENDING; PART SELECTION REQUIRED |
| C106, C107 | 2 | 100nF | Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder | SOURCE RETAINED; PART SELECTION REQUIRED |
| C8, C24, C30, C33 | 4 | 100uF | Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder | SOURCE RETAINED; PART SELECTION REQUIRED |
| R202, R203, R204, R205, R208, R209, R214, R215, R216, R219, R225, R226, R227, R228, R229, R230, R305, R306 | 18 | 10k | Resistor_SMD:R_0805_2012Metric | PENDING; PART SELECTION REQUIRED |
| R101, R102, R103, R104, R105, R106 | 6 | 10k | Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder | SOURCE RETAINED; PART SELECTION REQUIRED |
| R1, R2, R3, R4 | 4 | 10k 0.1% | Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder | PENDING VALUE SELECTION; PART SELECTION REQUIRED |
| C56 | 1 | 10nF | Capacitor_SMD:C_0402_1005Metric | SOURCE RETAINED; PART SELECTION REQUIRED |
| C57 | 1 | 10nF | Capacitor_SMD:C_0402_1005Metric_Pad0.74x0.62mm_HandSolder | SOURCE RETAINED; PART SELECTION REQUIRED |
| C114, C115, C116, C117 | 4 | 10uF | Capacitor_SMD:C_0805_2012Metric | SOURCE RETAINED; PART SELECTION REQUIRED |
| C104, C105, C109 | 3 | 10uF | Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder | SOURCE RETAINED; PART SELECTION REQUIRED |
| R206 | 1 | 12k 1% | Resistor_SMD:R_0805_2012Metric | PENDING; PART SELECTION REQUIRED |
| R207, R307 | 2 | 1k | Resistor_SMD:R_0805_2012Metric | PENDING; PART SELECTION REQUIRED |
| C203, C208, C209, C301, C302, C401, C402, C403, C404, C405, C406, C407, C408, C409, C410, C411, C412, C413, C414, C415, C416, C417, C418, C419, C420, C421, C422, C423, C424, C425, C426, C427, C428, C429 | 34 | 1uF | Capacitor_SMD:C_0805_2012Metric | PENDING; PART SELECTION REQUIRED |
| C50, C51, C52, C53, C103 | 5 | 1uF | Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder | SOURCE RETAINED; PART SELECTION REQUIRED |
| R110 | 1 | 2.2k | Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder | SOURCE RETAINED; PART SELECTION REQUIRED |
| C202 | 1 | 2.2nF | Capacitor_SMD:C_0805_2012Metric | PENDING; PART SELECTION REQUIRED |
| R221 | 1 | 200 1% | Resistor_SMD:R_0805_2012Metric | PENDING; PART SELECTION REQUIRED |
| R5, R6 | 2 | 20k | Resistor_SMD:R_0805_2012Metric | SOURCE RETAINED; PART SELECTION REQUIRED |
| C118, C119, C144, C146 | 4 | 22uF | Capacitor_SMD:C_1206_3216Metric | SOURCE RETAINED; PART SELECTION REQUIRED |
| R308, R309 | 2 | 240 1% | Resistor_SMD:R_0805_2012Metric | PENDING; PART SELECTION REQUIRED |
| C204, C205 | 2 | 27pF C0G | Capacitor_SMD:C_0805_2012Metric | PENDING; PART SELECTION REQUIRED |
| C206 | 1 | 3.3uF | Capacitor_SMD:C_0805_2012Metric | PENDING; PART SELECTION REQUIRED |
| R108 | 1 | 30.1k | Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder | SOURCE RETAINED; PART SELECTION REQUIRED |
| R210, R211, R212, R213 | 4 | 33 | Resistor_SMD:R_0805_2012Metric | PENDING; PART SELECTION REQUIRED |
| R111 | 1 | 330 | Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder | SOURCE RETAINED; PART SELECTION REQUIRED |
| R301, R302, R303, R304 | 4 | 4.7k | Resistor_SMD:R_0805_2012Metric | PENDING; PART SELECTION REQUIRED |
| C61 | 1 | 4.7uF | Capacitor_SMD:C_0402_1005Metric_Pad0.74x0.62mm_HandSolder | SOURCE RETAINED; PART SELECTION REQUIRED |
| C210, C212 | 2 | 4.7uF | Capacitor_SMD:C_0805_2012Metric | PENDING; PART SELECTION REQUIRED |
| C2, C3, C9, C16, C20, C25, C31, C34, C38, C40, C44, C45, C108 | 13 | 4.7uF | Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder | SOURCE RETAINED; PART SELECTION REQUIRED |
| C4, C5, C6, C7, C12, C13, C14, C17, C18, C21, C22, C23, C26, C27, C28, C29, C32, C35, C39, C41, C42, C43, C46, C47, C48, C49 | 26 | 470nF | Capacitor_SMD:C_0402_1005Metric_Pad0.74x0.62mm_HandSolder | SOURCE RETAINED; PART SELECTION REQUIRED |
| C102 | 1 | 47nF | Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder | SOURCE RETAINED; PART SELECTION REQUIRED |
| C15, C19, C36, C37, C62, C63 | 6 | 47uF | Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder | SOURCE RETAINED; PART SELECTION REQUIRED |
| C120, C143, C145, C147 | 4 | 47uF | Capacitor_SMD:C_1206_3216Metric | SOURCE RETAINED; PART SELECTION REQUIRED |
| R107 | 1 | 5.23k | Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder | SOURCE RETAINED; PART SELECTION REQUIRED |
| R109 | 1 | 620 1% | Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder | PENDING VALUE SELECTION; PART SELECTION REQUIRED |
| C101 | 1 | 8.2uF | Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder | PENDING VALUE SELECTION; PART SELECTION REQUIRED |
| R310, R311 | 2 | 80 1% | Resistor_SMD:R_0805_2012Metric | PENDING; PART SELECTION REQUIRED |
| R201 | 1 | 900k 1% | Resistor_SMD:R_0805_2012Metric | PENDING; PART SELECTION REQUIRED |
| C10 | 1 | GRM188R60G106ME47D | prism_integrated:CAPC1608X90N | SOURCE RETAINED; MANUFACTURER DATA MISSING |
| J102 | 1 | STM32 SWD 1.8V | Connector_PinHeader_2.54mm:PinHeader_2x03_P2.54mm_Vertical | PENDING; PART SELECTION REQUIRED |
| TH101 | 1 | Thermistor_NTC_10k | Resistor_THT:R_Axial_DIN0204_L3.6mm_D1.6mm_P2.54mm_Vertical | SOURCE RETAINED; PART SELECTION REQUIRED |

## Additional devices required by unresolved design decisions

| Function | Candidate / required choice | Quantity | Status |
|---|---|---:|---|
| Battery-compatible 3.3 V supply | [TPS63806YFFR](datasheets/ti_tps63806_buck_boost_candidate_datasheet.pdf) buck-boost is a candidate to evaluate; exact current/thermal/capacitor/inductor budget and symbol/footprint review required | 1 + support parts | NOT PLACED; pending RF load and cell requirements |
| PS reference clock | 1.8 V LVCMOS oscillator, frequency selected with Zynq boot/PLL configuration; 33.333333 MHz is a starting candidate | 1 + decoupling/termination | NOT PLACED; MPN pending clock plan |
| LMS reference clock | Low-jitter oscillator / TCXO selected for RF frequency, bandwidth and stability targets | 1 + conditioning | NOT PLACED; MPN and frequency pending |
| RF interfaces | Baluns, DC blocking, bias-feed and matching parts plus SMA connectors selected for target frequency ranges | TBD | NOT PLACED; RF requirements pending |
| DDR termination | VTT regulator / address-command termination network if required by approved topology and IBIS results | TBD | NOT PLACED; timing/topology decision pending |
| USB-C power/CC ESD protection | VBUS transient clamp and CC protection selected with USB-C controller ratings and system ESD target | TBD | NOT PLACED; validation pending |
| Battery temperature sensing and connector | Exact 10k NTC beta/accuracy/package and connector current/polarity choice | 1 each | Source placeholders/provisional connector require approval |

The future entries are engineering requirements, not silently approved substitutions. No invented MPN has been inserted for an oscillator, RF network, thermistor or generic passive.
