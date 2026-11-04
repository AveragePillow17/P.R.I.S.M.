# PRISM integrated engineering audit

Engineering review v0.02 — 2026-10-03. **Incomplete; not for fabrication.** The combined project opens and exports in KiCad 10.0.2. It contains a real combined hierarchical schematic and an unrouted six-layer placement candidate. It does not meet the user's final accuracy/routing requirement yet. This document states exactly what was checked and why release is blocked.

## Source evidence and scope

The recovered mainboard has 85 schematic components, 82 placed footprints and no tracks/vias. The recovered powerboard has 49 schematic components and 509 track segments / 81 vias, but its PCB also includes extra pads not present in its schematic. Source ERC reports contain 636 mainboard and 64 powerboard findings. Both source projects remain unchanged.

Mainboard references are retained. Powerboard references are offset by 100. Newly proposed USB/control parts start at 201, reset/DDR support at 301 and RF internal-LDO capacitors at 401. Filename, project basename, sheet metadata, exact selected MPNs and local-library conventions follow [repository naming conventions](../../../../Docs/prism_naming_convention.md). Non-stock footprints are copied into a project-local library to remove personal-path dependencies; their source names remain traceable.

Connectivity was reconstructed from KiCad-exported source netlists, not from visual proximity or similarly named local labels. Intentional pin-net changes are in [connectivity changes](verification/prism_integrated_connectivity_changes.csv); the resulting complete exported map is in [pin connectivity](verification/prism_integrated_pin_connectivity.csv). Rail renaming, component removal, replacement pin mapping and additional support parts are also described here and in the BOM. Source SHA-256 fingerprints are retained in verification.

## USB-C implementation and limits

J201 is the only USB-C connector. Both orientations of D+/D- are joined, all VBUS/GND pins are used, and CC1/CC2 connect to TUSB320LAI in sink GPIO mode. FT2232HL channel A provides MPSSE JTAG to the Zynq dedicated pins; channel B provides UART to MIO48 TX / MIO49 RX. This is a USB debug interface, so the original USB3320 ULPI transceiver is removed and its former SoC pins are explicitly disconnected. The firmware/device tree must select this UART mapping.

The design accepts **5 V only**. It has no USB Power Delivery negotiation and does not source power or act as a USB host. GPIO current detection is H/H unattached, H/L default, L/H 1.5 A, L/L 3 A. Charger enable is blocked in the first two states by hardware, independently of USB enumeration. A default-current host powers the USB bridge; the radio system requires its battery. A Type-C power supply advertising 1.5 A or 3 A can power the charger/power path without enumerating a USB host.

The BQ25895 ILIM pin has a 500 mA minimum clamp. A 620 ohm 1% resistor gives nominal 0.573 A and worst-case 0.635 A (KILIM maximum 390 A-ohm). With a switched 200 ohm 1% resistor in parallel, nominal input limit is 2.35 A and worst-case 2.61 A, leaving capacity for the USB bridge on a 3 A source. The MCU must enable this shunt only after both translated CC bits indicate 3 A; default 620-ohm operation remains below a 1.5 A advertisement. I2C limits, charger watchdog reset behavior, attach/detach, bad firmware, cold start and bridge enumeration/suspend current must be measured before release.

FT2232H uses a 12 MHz crystal, 12k REF resistor, filtered analog 3.3 V, internal 1.8 V decoupling and a 16-bit Microwire EEPROM. SN74LVC2G125 buffers provide partial-power-down Ioff isolation; debug output enables require USB enumeration and target PGOOD. Host software must configure channel A for MPSSE; Vivado/OpenOCD cable recognition is not guaranteed without software/EEPROM configuration and testing.

## Corrected source issues

- Zynq PS PLL supply moved from the 1.0 V core rail to filtered 1.8 V. UG865 requires RSVDVCC pins at VCCO_0; they now connect to 3.3 V. RSVDGND remains unconnected. The unused GTP quad follows UG482 Table5-4: analog supplies, RX inputs and MGTRREF grounded, TX/reference-clock pins left unconnected. XADC uses its internal reference with VREFP/VREFN at analog ground.
- INIT_B is released from ground; configuration/reset pullups and a controller-held POR path are added. POR must remain asserted for AMD's specified hold time after rails/clocks are valid. Boot strap and reference-clock design remain incomplete.
- DDR BA2 typo and two missing DM links corrected; memory resets connected; ZQ receives 240 ohm 1% resistors. External VREF remains the source matched divider, now also connected to the memory pins. DCI VRN goes to DDR supply through 80 ohm and VRP to GND through 80 ohm, contingent on a 40/80-ohm routing plan.
- LMS C25 internal 1.25 V output was grounded; it now has a dedicated 1 uF capacitor. CORE_LDO_EN is tied to 1.8 V. All five digital-pad supplies and source missing grounds are connected. Internal LDO outputs receive 1 uF capacitors and the required external J5/K6, K2/L5 and D6/F8 joins.
- RF regulator inputs moved from an insufficient 2.0 V to 3.3 V. Proposed TPS745 500 mA regulators supply analog/AUX/controller rails; TPS746 1 A regulators supply RF I/O and internal-LDO feed groups. Lime conditional maximum currents are 350 mA analog, 900 mA pad I/O, 545 mA LDO feed and 395 mA AUX. These are screening sums, not a validated load/thermal budget. At 900 mA, a 3.3-to-1.8 V LDO dissipates 1.35 W; a real copper/thermal design is mandatory.
- PMIC interrupt pullup corrected, thermal pad added, and all enables retained low by hardware. LP87564W OTP output voltages are 1.10/0.85/0.85/1.10 V. Firmware must program/read back 1.50 V DDR, 1.00 V core, 1.80 V auxiliary and provisional 3.30 V I/O before enable, with current limits and sequencing selected from validated budgets.
- MAX17048 ground/reference pins unified on protected pack ground. Raw cell negative is confined to the protection path. Controller LDO now uses SYS_BAT instead of raw battery ground/power. BQ25895 CE receives a default charge-inhibit pullup; battery bypass capacitor references protected GND and PMID bulk value is corrected.
- Source R5/R6 resistor footprints corrected. Unspecified battery protector replaced by an explicit pending BQ29700 choice; charger/PMIC inductors now have candidate exact MPNs. Vendor PMIC anonymous copper lands became numbered custom pads so DRC can associate their nets.

## Release blockers / required information

1. **Battery power architecture:** LP87564W is buck-only; SYS_BAT follows the cell below the required 3.3 V. A buck-boost rail or an approved higher battery cutoff is required. RF LDO losses, total power, PMIC current limits, connector/FET temperature and cell discharge capability need a joint budget. No low-battery operation claim is made.
2. **Clocks, RF and boot:** source PS_CLK has no driver; RF reference and external RF/matching/bias networks are incomplete. Frequency range, sample rate, required stability, clock plan, boot mode and pin/HDL constraints are needed to select and wire these parts.
3. **Battery profile:** cell chemistry, capacity, maximum charge/discharge current, permissible voltage and temperature range are unspecified. BQ29700, charger settings, NTC and connector selection remain provisional.
4. **Per-component qualification:** many source/new passives have only generic values. The component audit has one row for every component and explicitly identifies missing MPN/datasheet/rating/footprint evidence. It does not claim that generic values have manufacturer-level approval. Independent manufacturer pad/function maps for Zynq, LMS and both DDR devices agree across 938 entries, including the separate RF thermal pad. This proves pad identity; land dimensions, pin electrical modes, ratings, full application circuits and physical board performance still require review.
5. **Routing and fabrication:** provisional outline is 204 x 128 mm and six layers inherited from the mainboard. No approved enclosure, stackup/impedance, BGA escape strategy, RF keepouts, mounting holes, DDR lengths/termination, thermal copper or routed ground planes exist. All source tracks were removed from the candidate because changed rails/footprints and source-only PCB pads make copying them unsafe; they remain intact in the source project. Route after the architecture and parts are settled.
6. **Firmware/software:** MCU sequencing, PMIC readback, POR hold, CC current limits, charge profile, error handling and EEPROM provisioning are required. No firmware was present in the recovered STM32 work area and none is implemented by this CAD task.

## Verification results

249 components / 249 PCB footprints / 25 schematic pages. 0 tracks, 0 vias, 0 zones.

| Check | Result |
|---|---|
| Every specified schematic pin is on its intended net | PASS |
| One PCB footprint per BOM component | PASS |
| PCB pad nets match exported schematic | PASS |
| Only one USB-C port remains | PASS |
| Obsolete USB3320 removed | PASS |
| Raw cell negative has no signal-bus/MCU bypass | PASS |
| Reviewed critical pin connections | PASS |
| USB-C USB 2.0 orientations are joined | PASS |
| All hierarchy sheets exist | PASS |
| Every supplied local footprint loads through KiCad | PASS |
| Project root UUID matches schematic | PASS |
| All 90 manufacturer UNUSED LMS pads remain unconnected | PASS |
| KiCad schematic/PCB parity | 0 findings |
| ERC | 314 unresolved findings |
| DRC | 756 unresolved findings, plus 499 unrouted connections |

ERC and DRC **do not pass**. No design-specific ERC/DRC exclusions were added. Source severity settings are inherited and remaining reported errors are retained. Many footprint gaps are below the inherited 0.2 mm clearance rule; the rule/stackup and imported footprint drill/silkscreen constraints must be resolved with the fabricator.

All 40 supplied local footprint definitions load through KiCad in the direct-library check. Library-file version metadata was added to extracted through-hole footprints; project-library ERC/DRC warnings are now resolved. See [direct library checks](verification/prism_integrated_library_load_checks.json).

Independent manufacturer pin comparisons: [938 pad/function entries](verification/prism_integrated_manufacturer_pinout_comparison.csv), [scope and sources](verification/prism_integrated_manufacturer_pinout_summary.json). These checks do not certify the remaining application or manufacturing decisions.

ERC categories: isolated_pin_label: 7, endpoint_off_grid: 18, pin_not_connected: 244, pin_not_driven: 40, power_pin_not_driven: 5.

DRC categories: annular_width: 12, clearance: 453, drill_out_of_range: 8, solder_mask_bridge: 2, silk_edge_clearance: 2, hole_to_hole: 1, silk_overlap: 105, silk_over_copper: 165, nonmirrored_text_on_back_layer: 8.

Reports: [ERC](verification/prism_integrated_erc.json), [DRC](verification/prism_integrated_drc.json), [machine-readable summary](verification/prism_integrated_verification_summary.json), [per-component evidence](verification/prism_integrated_component_audit.csv).

## Per-device datasheet evidence

**C1 — T494D337K010AT**: Named manufacturer capacitor retained; package and nominal voltage/value reviewed from manufacturer document when available. DC-bias effective capacitance, ESR/inrush and regulator compensation remain to be validated.

[kemet_t494_tantalum_capacitor_datasheet_t2008](<../../../Datasheets/Mainboard/kemet_t494_tantalum_capacitor_datasheet_t2008.pdf>).

**C10 — GRM188R60G106ME47D**: Named manufacturer capacitor retained; package and nominal voltage/value reviewed from manufacturer document when available. DC-bias effective capacitance, ESR/inrush and regulator compensation remain to be validated.

No corresponding manufacturer datasheet selected.

**C11 — GRM155R60J474KE19D**: Named manufacturer capacitor retained; package and nominal voltage/value reviewed from manufacturer document when available. DC-bias effective capacitance, ESR/inrush and regulator compensation remain to be validated.

[murata_grm155r60j474ke19_capacitor_datasheet](<datasheets/murata_grm155r60j474ke19_capacitor_datasheet.pdf>).

**FB1 — BLM18SG121TN1D**: Murata manufacturer product data: 0603 / 1.6 x 0.8 x 0.5 mm; 120 ohm at 100 MHz +/-25%; 25 mOhm max DCR; 3 A at 85 C derating to 1 A at 125 C. D suffix is 180 mm paper tape. Source footprint name uses a different BLM18 variant; pad geometry and final filter response require review.

[Manufacturer product data](<https://www.murata.com/en-us/products/productdetail?partno=BLM18SG121TN1%23&videoId=6016744501001>).

**FB201 — BLM18SG121TN1D**: Murata manufacturer product data: 0603 / 1.6 x 0.8 x 0.5 mm; 120 ohm at 100 MHz +/-25%; 25 mOhm max DCR; 3 A at 85 C derating to 1 A at 125 C. D suffix is 180 mm paper tape. Source footprint name uses a different BLM18 variant; pad geometry and final filter response require review.

[Manufacturer product data](<https://www.murata.com/en-us/products/productdetail?partno=BLM18SG121TN1%23&videoId=6016744501001>).

**FB202 — BLM18SG121TN1D**: Murata manufacturer product data: 0603 / 1.6 x 0.8 x 0.5 mm; 120 ohm at 100 MHz +/-25%; 25 mOhm max DCR; 3 A at 85 C derating to 1 A at 125 C. D suffix is 180 mm paper tape. Source footprint name uses a different BLM18 variant; pad geometry and final filter response require review.

[Manufacturer product data](<https://www.murata.com/en-us/products/productdetail?partno=BLM18SG121TN1%23&videoId=6016744501001>).

**IC1 — KTDM4G3C618BGIEAT**: All 96 pad/function identities match a manual transcription of manufacturer Rev1.0 page9; explicit upper/lower byte, supply-index and active-low aliases are recorded in the comparison script. Local DDR family document decodes I as industrial. BA2 and VREF/reset/ZQ corrected. DDR termination, impedance and timing simulation pending.

[smartsemi_ktdm4g3c618bgxeat_ddr3_memory_datasheet_rev1_0](<../../../Datasheets/Mainboard/smartsemi_ktdm4g3c618bgxeat_ddr3_memory_datasheet_rev1_0.pdf>).

**IC2 — KTDM4G3C618BGIEAT**: All 96 pad/function identities match a manual transcription of manufacturer Rev1.0 page9; explicit upper/lower byte, supply-index and active-low aliases are recorded in the comparison script. Local DDR family document decodes I as industrial. BA2 and VREF/reset/ZQ corrected. DDR termination, impedance and timing simulation pending.

[smartsemi_ktdm4g3c618bgxeat_ddr3_memory_datasheet_rev1_0](<../../../Datasheets/Mainboard/smartsemi_ktdm4g3c618bgxeat_ddr3_memory_datasheet_rev1_0.pdf>).

**IC102 — LP87564WRNFTQ1**: Source value LP87564W conflicts with cached LP875610 symbol ID. Family pin-function table and thermal pin 27 reviewed; candidate retains intended LP87564W. OTP 1.10/0.85/0.85/1.10 V requires MCU reconfiguration before enabling. Buck 3 cannot maintain 3.3 V from a depleted 1S cell.

[ti_lp8756x_q1_buck_converter_datasheet](<../../../Datasheets/PowerDevices/ti_lp8756x_q1_buck_converter_datasheet.pdf>); [ti_lp87564w_q1_otp_technical_reference_manual](<../../../Datasheets/PowerDevices/ti_lp87564w_q1_otp_technical_reference_manual.pdf>); [ti_lp8756x_configuration_guide_snvu590a](<datasheets/ti_lp8756x_configuration_guide_snvu590a.pdf>).

**J1 — 503398-1892**: Molex drawing/product spec reviewed; microSD signal pins retained and four shell pads grounded. Card detect pullup/clock series damping and routing still need review.

[molex_5033981892_microsd_connector_mechanical_drawing](<../../../Datasheets/Mainboard/molex_5033981892_microsd_connector_mechanical_drawing.pdf>); [molex_5033981892_microsd_connector_product_specification_ps503398002001](<../../../Datasheets/Mainboard/molex_5033981892_microsd_connector_product_specification_ps503398002001.pdf>).

**J101 — B2B-PH-K-S(LF)(SN)**: Provisional JST PH two-pin raw cell connection. Exact connector/cell polarity and continuous current must be approved; a higher-current connector may be required.

[jst_ph_battery_connector_datasheet](<datasheets/jst_ph_battery_connector_datasheet.pdf>).

**J102 — STM32 SWD 1.8V**: Generic 2x3 2.54 mm STM32 1.8 V SWD service header. Supplier MPN and mating interface unresolved.

No corresponding manufacturer datasheet selected.

**J201 — UJ32-21-C-H-G-HMT-LT-P24-TR**: Manufacturer 24-pin mechanical drawing reviewed against numbered source footprint. All VBUS/GND pins and both USB 2.0 orientations joined; CC pins connected to TUSB320LAI. SS/SBU pins explicitly unused. Only USB-C connector.

[samesky_uj32_21_c_h_g_hmt_lt_p24_tr_usb_c_datasheet](<datasheets/samesky_uj32_21_c_h_g_hmt_lt_p24_tr_usb_c_datasheet.pdf>).

**L101 — XAL4020-102MEC**: 1 uH XAL4020-102MEC, 8.7 A typical 30%-drop Isat; 6.7 A at 20 C rise. Replaces generic 2.2 uH source per BQ25895 1 uH application recommendation. Check hot inductance/peak current and cell charging profile.

[coilcraft_xal40xx_power_inductor_datasheet](<datasheets/coilcraft_xal40xx_power_inductor_datasheet.pdf>).

**L105 — XFL4020-471MEC**: 0.47 uH XFL4020-471MEC; 5.1 mOhm max DCR, 6.6 A typical 20%-drop Isat. Custom lands follow Coilcraft Doc745-3: centers 2.37 mm, lands 0.98 x 3.4 mm. PMIC firmware peak limits must remain below qualified hot saturation current.

[coilcraft_xfl4020_power_inductor_datasheet](<datasheets/coilcraft_xfl4020_power_inductor_datasheet.pdf>).

**L106 — XFL4020-471MEC**: 0.47 uH XFL4020-471MEC; 5.1 mOhm max DCR, 6.6 A typical 20%-drop Isat. Custom lands follow Coilcraft Doc745-3: centers 2.37 mm, lands 0.98 x 3.4 mm. PMIC firmware peak limits must remain below qualified hot saturation current.

[coilcraft_xfl4020_power_inductor_datasheet](<datasheets/coilcraft_xfl4020_power_inductor_datasheet.pdf>).

**L107 — XFL4020-471MEC**: 0.47 uH XFL4020-471MEC; 5.1 mOhm max DCR, 6.6 A typical 20%-drop Isat. Custom lands follow Coilcraft Doc745-3: centers 2.37 mm, lands 0.98 x 3.4 mm. PMIC firmware peak limits must remain below qualified hot saturation current.

[coilcraft_xfl4020_power_inductor_datasheet](<datasheets/coilcraft_xfl4020_power_inductor_datasheet.pdf>).

**L108 — XFL4020-471MEC**: 0.47 uH XFL4020-471MEC; 5.1 mOhm max DCR, 6.6 A typical 20%-drop Isat. Custom lands follow Coilcraft Doc745-3: centers 2.37 mm, lands 0.98 x 3.4 mm. PMIC firmware peak limits must remain below qualified hot saturation current.

[coilcraft_xfl4020_power_inductor_datasheet](<datasheets/coilcraft_xfl4020_power_inductor_datasheet.pdf>).

**Q101 — AO3400A**: AOS SOT23 pin1 gate/2 source/3 drain reviewed. Source back-to-back battery protection topology retained. Cell/FET current and over-current thresholds require a joint calculation.

[aos_ao3400a_mosfet_datasheet](<datasheets/aos_ao3400a_mosfet_datasheet.pdf>).

**Q102 — AO3400A**: AOS SOT23 pin1 gate/2 source/3 drain reviewed. Source back-to-back battery protection topology retained. Cell/FET current and over-current thresholds require a joint calculation.

[aos_ao3400a_mosfet_datasheet](<datasheets/aos_ao3400a_mosfet_datasheet.pdf>).

**Q201 — MMBT3904-7-F**: Diodes MMBT3904-7-F SOT23 pin1 base/2 emitter/3 collector reviewed. Reset, enumeration, /OE or current-limit switching; verify cold-start and USB detach waveforms.

[diodes_mmbt3904_transistor_datasheet](<datasheets/diodes_mmbt3904_transistor_datasheet.pdf>).

**Q202 — MMBT3904-7-F**: Diodes MMBT3904-7-F SOT23 pin1 base/2 emitter/3 collector reviewed. Reset, enumeration, /OE or current-limit switching; verify cold-start and USB detach waveforms.

[diodes_mmbt3904_transistor_datasheet](<datasheets/diodes_mmbt3904_transistor_datasheet.pdf>).

**Q203 — MMBT3904-7-F**: Diodes MMBT3904-7-F SOT23 pin1 base/2 emitter/3 collector reviewed. Reset, enumeration, /OE or current-limit switching; verify cold-start and USB detach waveforms.

[diodes_mmbt3904_transistor_datasheet](<datasheets/diodes_mmbt3904_transistor_datasheet.pdf>).

**Q204 — MMBT3904-7-F**: Diodes MMBT3904-7-F SOT23 pin1 base/2 emitter/3 collector reviewed. Reset, enumeration, /OE or current-limit switching; verify cold-start and USB detach waveforms.

[diodes_mmbt3904_transistor_datasheet](<datasheets/diodes_mmbt3904_transistor_datasheet.pdf>).

**Q205 — MMBT3904-7-F**: Diodes MMBT3904-7-F SOT23 pin1 base/2 emitter/3 collector reviewed. Reset, enumeration, /OE or current-limit switching; verify cold-start and USB detach waveforms.

[diodes_mmbt3904_transistor_datasheet](<datasheets/diodes_mmbt3904_transistor_datasheet.pdf>).

**Q301 — MMBT3904-7-F**: Diodes MMBT3904-7-F SOT23 pin1 base/2 emitter/3 collector reviewed. Reset, enumeration, /OE or current-limit switching; verify cold-start and USB detach waveforms.

[diodes_mmbt3904_transistor_datasheet](<datasheets/diodes_mmbt3904_transistor_datasheet.pdf>).

**TH101 — Thermistor_NTC_10k**: Source is a generic 10k NTC with an axial resistor footprint. Beta, tolerance, package, placement at cell and charger temperature-window calculations are unresolved.

No corresponding manufacturer datasheet selected.

**U1 — XC7Z015-2CLG485I**: All 484 named package-file entries match the symbol by ball ID and function in the independent AMD ASCII pinout check. UG865: RSVDVCC tied to VCCO_0; PS PLL corrected to filtered 1.8 V; JTAG and MIO48/49 UART connected. UG482 unused GTP supply/RX/RREF policy applied; internal XADC reference mode. Missing PS oscillator/boot straps, land-pattern dimensions, loading/rail/current/timing checks remain release blockers.

[amd_zynq7000_package_pinout_ug865](<datasheets/amd_zynq7000_package_pinout_ug865.pdf>); [amd_zynq7000_pcb_design_guide_ug933](<../../../Datasheets/Zynq7000/amd_zynq7000_pcb_design_guide_ug933.pdf>); [amd_7series_gtp_transceiver_guide_ug482](<datasheets/amd_7series_gtp_transceiver_guide_ug482.pdf>); [amd_xc7z015_clg485_package_pinout](<datasheets/amd_xc7z015_clg485_package_pinout.txt>).

**U2 — LMS7002M**: All 261 pad IDs/functions match Lime v3.1r00 Tables12-15; extra CAD pad262 is the centre GND pad documented by Lime PCB-layout note. 90 UNUSED pins receive explicit no-connect markers. All five pad supplies, four external rail groups, internal LDO joins/capacitors, C25 and CORE_LDO_EN corrected. RF/reference-clock/matching/bias networks, physical land dimensions and operating-mode settings remain open.

[lime_lms7002m_rf_transceiver_datasheet_v3_1r00](<../../../Datasheets/LMS7002M/lime_lms7002m_rf_transceiver_datasheet_v3_1r00.pdf>); [lime_lms7002m_power_supply_connections_application_note_v01_r01](<../../../Datasheets/LMS7002M/lime_lms7002m_power_supply_connections_application_note_v01_r01.pdf>); [lime_lms7002m_pcb_layout_recommendations](<../../../Datasheets/LMS7002M/lime_lms7002m_pcb_layout_recommendations.pdf>).

**U3 — PEC16-4220F-S0024**: PEC16 family dimensions/terminal configuration reviewed. 4220F-S0024 has the same horizontal body/push-switch arrangement as source footprint named 4120F-S0012. Supplier drawing dimensions and panel alignment must be confirmed before fabrication.

[bourns_pec16_rotary_encoder_datasheet](<../../../Datasheets/Mainboard/bourns_pec16_rotary_encoder_datasheet.pdf>).

**U4 — TPS74518PQWDRVRQ1**: Fixed DRV pin map and WSON6+EP reviewed; input/output caps required. 3.3-to-1.8 V RF post-regulation or SYS-to-1.8 V controller supply. Current headroom reviewed against Lime Table 4; actual PCB thermal design and rail budgets pending.

[ti_tps745_q1_ldo_regulator_datasheet](<../../../Datasheets/PowerDevices/ti_tps745_q1_ldo_regulator_datasheet.pdf>).

**U5 — TPS74618PQWDRVRQ1**: Fixed DRV pin map and WSON6+EP reviewed; input/output caps required. 3.3-to-1.8 V RF post-regulation or SYS-to-1.8 V controller supply. Current headroom reviewed against Lime Table 4; actual PCB thermal design and rail budgets pending.

[ti_tps746_q1_ldo_regulator_datasheet](<datasheets/ti_tps746_q1_ldo_regulator_datasheet.pdf>).

**U6 — TPS74518PQWDRVRQ1**: Fixed DRV pin map and WSON6+EP reviewed; input/output caps required. 3.3-to-1.8 V RF post-regulation or SYS-to-1.8 V controller supply. Current headroom reviewed against Lime Table 4; actual PCB thermal design and rail budgets pending.

[ti_tps745_q1_ldo_regulator_datasheet](<../../../Datasheets/PowerDevices/ti_tps745_q1_ldo_regulator_datasheet.pdf>).

**U7 — TPS74618PQWDRVRQ1**: Fixed DRV pin map and WSON6+EP reviewed; input/output caps required. 3.3-to-1.8 V RF post-regulation or SYS-to-1.8 V controller supply. Current headroom reviewed against Lime Table 4; actual PCB thermal design and rail budgets pending.

[ti_tps746_q1_ldo_regulator_datasheet](<datasheets/ti_tps746_q1_ldo_regulator_datasheet.pdf>).

**U8 — PEC16-4220F-S0024**: PEC16 family dimensions/terminal configuration reviewed. 4220F-S0024 has the same horizontal body/push-switch arrangement as source footprint named 4120F-S0012. Supplier drawing dimensions and panel alignment must be confirmed before fabrication.

[bourns_pec16_rotary_encoder_datasheet](<../../../Datasheets/Mainboard/bourns_pec16_rotary_encoder_datasheet.pdf>).

**U101 — STM32G031F6P6**: TSSOP20 candidate ordering code selected; power/reset/I2C/CC GPIO and SWD reviewed. STM32 firmware does not exist in recovered backup. Pin PA1 is no longer described as SPI_SCK.

[st_stm32g031x4_x6_x8_microcontroller_datasheet_ds12992_rev04](<../../../Datasheets/st_stm32g031x4_x6_x8_microcontroller_datasheet_ds12992_rev04.pdf>).

**U102 — BQ25895RTW**: Pin-function/current-limit/application sections reviewed. CE default pullup added; no BC1.2 data-line connection. ILIM floor is 500 mA, so hardware blocks charger on default-current USB. PMID changed to 8.2 uF; battery cap ground corrected. Exact orderable suffix and cell charge/temperature settings pending.

[ti_bq25895_battery_charger_datasheet](<../../../Datasheets/PowerDevices/ti_bq25895_battery_charger_datasheet.pdf>).

**U103 — BQ29700DSER**: Candidate BQ29700DSER replaces unspecified BQ297xy. Final thresholds depend on approved cell and FET resistance/current; not a universal battery-protection selection.

[ti_bq297xx_battery_protection_datasheet_source_bq2970](<../../../Datasheets/PowerDevices/ti_bq297xx_battery_protection_datasheet_source_bq2970.pdf>).

**U104 — MAX17048G+T10**: Ground, CTG, QSTRT and thermal pad all reference protected pack GND. Cell input/VDD reference CELL_POS. ALRT corrected to open-drain electrical type. Verify gauge calibration and pack disconnection behavior.

[maxim_max17048_max17049_fuel_gauge_datasheet_rev07](<../../../Datasheets/maxim_max17048_max17049_fuel_gauge_datasheet_rev07.pdf>).

**U105 — TPS74518PQWDRVRQ1**: Fixed DRV pin map and WSON6+EP reviewed; input/output caps required. 3.3-to-1.8 V RF post-regulation or SYS-to-1.8 V controller supply. Current headroom reviewed against Lime Table 4; actual PCB thermal design and rail budgets pending.

[ti_tps745_q1_ldo_regulator_datasheet](<../../../Datasheets/PowerDevices/ti_tps745_q1_ldo_regulator_datasheet.pdf>).

**U201 — FT2232HL**: FT2232HL LQFP64 pin table reviewed: channel A MPSSE JTAG, channel B UART, 12 MHz crystal, 12k REF, 3.3 V rails, internal 1.8 V and Microwire EEPROM. EEPROM bus-power/suspend settings and host JTAG configuration must be tested.

[ftdi_ft2232h_dual_usb_uart_jtag_datasheet](<datasheets/ftdi_ft2232h_dual_usb_uart_jtag_datasheet.pdf>).

**U202 — AP2112K-3.3TRG1**: AP2112K SOT23-5 pin map, voltage/current range reviewed. 3.3 V USB-only bridge regulator. Enumeration and suspend current must be measured on assembled hardware.

[diodes_ap2112_ldo_datasheet](<datasheets/diodes_ap2112_ldo_datasheet.pdf>).

**U203 — SN74LVC2G125DCUR**: DCU VSSOP8 mapping, 5.5 V tolerant inputs and Ioff reviewed. Target supply /OE isolation or 3.3-to-1.8 V CC translation. Timing and JTAG signal integrity validation pending.

[ti_sn74lvc2g125_buffer_datasheet](<datasheets/ti_sn74lvc2g125_buffer_datasheet.pdf>).

**U204 — SN74LVC2G125DCUR**: DCU VSSOP8 mapping, 5.5 V tolerant inputs and Ioff reviewed. Target supply /OE isolation or 3.3-to-1.8 V CC translation. Timing and JTAG signal integrity validation pending.

[ti_sn74lvc2g125_buffer_datasheet](<datasheets/ti_sn74lvc2g125_buffer_datasheet.pdf>).

**U205 — TUSB320LAIRWBR**: RWB X2QFN12 pinout verified; sink GPIO mode. OUT1/OUT2 H/H=unattached, H/L=default, L/H=1.5 A, L/L=3 A. Charger gate is controlled by OUT1; high current shunt also requires MCU detection of 3 A.

[ti_tusb320lai_cc_controller_datasheet](<datasheets/ti_tusb320lai_cc_controller_datasheet.pdf>).

**U206 — TPD2EUSB30DRTR**: DRT three-pad package and pin order verified. Protects D+/D-. USB-C VBUS/CC protection and connector-level ESD test remain open.

[ti_tpd2eusb30_usb_esd_datasheet](<datasheets/ti_tpd2eusb30_usb_esd_datasheet.pdf>).

**U207 — TPS22965DSGR**: DSG WSON8 plus EP9 verified; VIN, VBIAS, ON, CT and VOUT reviewed. 6 A switch limits inrush with CT, not operating current by itself; no reverse blocking or PD negotiation.

[ti_tps22965_load_switch_datasheet](<datasheets/ti_tps22965_load_switch_datasheet.pdf>).

**U208 — SN74LVC2G125DCUR**: DCU VSSOP8 mapping, 5.5 V tolerant inputs and Ioff reviewed. Target supply /OE isolation or 3.3-to-1.8 V CC translation. Timing and JTAG signal integrity validation pending.

[ti_sn74lvc2g125_buffer_datasheet](<datasheets/ti_sn74lvc2g125_buffer_datasheet.pdf>).

**U209 — 93LC46BT-I/SN**: Microchip 93LC46B is fixed 64x16 Microwire at 2.5–5.5 V. SOIC pin1 CS/2 CLK/3 DI/4 DO/5 GND/8 VCC; 6/7 NC. EEPROM provisioning required.

[microchip_93lc46b_eeprom_datasheet](<datasheets/microchip_93lc46b_eeprom_datasheet.pdf>).

**U210 — SN74LVC2G125DCUR**: DCU VSSOP8 mapping, 5.5 V tolerant inputs and Ioff reviewed. Target supply /OE isolation or 3.3-to-1.8 V CC translation. Timing and JTAG signal integrity validation pending.

[ti_sn74lvc2g125_buffer_datasheet](<datasheets/ti_sn74lvc2g125_buffer_datasheet.pdf>).

**Y201 — ABM8-12.000MHZ-B2-T**: ABM8 3225 four-pad 12 MHz / 18 pF load / B2 option reviewed. 27 pF external loads assume roughly 4.5 pF stray capacitance; validate oscillator start-up and load after routing.

[abracon_abm8_crystal_datasheet](<datasheets/abracon_abm8_crystal_datasheet.pdf>).

Downloaded files and source URLs/hashes are in [datasheet manifest](datasheets/prism_integrated_datasheet_manifest.json). Manufacturer-authored Murata documents are mirrored by distributors where the official product pages were inaccessible; missing downloads remain marked missing. Existing project datasheets were used first.
