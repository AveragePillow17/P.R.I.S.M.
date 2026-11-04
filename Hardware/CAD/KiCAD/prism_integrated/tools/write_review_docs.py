"""Generate BOMs and an honest component-by-component engineering review."""
from pathlib import Path
from collections import defaultdict,Counter
import json,csv,re
ROOT=Path(__file__).resolve().parents[1]
HW=ROOT.parents[2]
D=json.loads((ROOT/'verification/prism_integrated_design_data.json').read_text())
P=D['parts']; V=json.loads((ROOT/'verification/prism_integrated_verification_summary.json').read_text())
PDFS=list((HW/'Datasheets').rglob('*.pdf'))+list((ROOT/'datasheets').glob('*.pdf'))+list((ROOT/'datasheets').glob('*.txt'))
def doc(token):
    candidates=[p for p in PDFS if token in p.stem]
    return sorted(candidates,key=lambda p:len(str(p)))[0] if candidates else None
DOCS={
 'XC7Z015':['package_pinout_ug865','pcb_design_guide_ug933','gtp_transceiver_guide_ug482','xc7z015_clg485_package_pinout'],
 'LMS7002M':['rf_transceiver_datasheet','power_supply_connections','pcb_layout_recommendations'],
 'KTDM4G3C618':['ktdm4g3c618'], 'PEC16':['pec16_rotary'], '503398':['microsd_connector_mechanical','microsd_connector_product_specification'],
 'BQ25895':['bq25895_battery_charger'], 'BQ29700':['bq297xx_battery_protection_datasheet_source_bq2970'],
 'LP87564':['lp8756x_q1_buck','lp87564w_q1_otp','lp8756x_configuration'],
 'MAX17048':['max17048_max17049'], 'STM32G031':['stm32g031'],
 'TPS74518':['tps745_q1'], 'TPS74618':['tps746_q1'],
 'UJ32':['samesky_uj32'], 'FT2232HL':['ftdi_ft2232h'], 'AP2112':['diodes_ap2112'],
 'TUSB320':['tusb320lai'], 'TPD2EUSB30':['tpd2eusb30'], 'TPS22965':['tps22965'],
 'SN74LVC2G125':['sn74lvc2g125'], '93LC46':['93lc46b'], 'ABM8':['abm8_crystal'],
 'MMBT3904':['mmbt3904_transistor'], 'AO3400A':['ao3400a'],
 'XAL4020':['xal40xx'], 'XFL4020':['xfl4020'],
 'GRM155':['grm155r60j474'], 'GRM188':['grm188r60g106'], 'T494':['t494_tantalum'],
 'B2B-PH':['jst_ph_battery_connector']}
ONLINE_DOCS={'BLM18SG121TN1D':['https://www.murata.com/en-us/products/productdetail?partno=BLM18SG121TN1%23&videoId=6016744501001']}
NOTES={
 'U1':'All 484 named package-file entries match the symbol by ball ID and function in the independent AMD ASCII pinout check. UG865: RSVDVCC tied to VCCO_0; PS PLL corrected to filtered 1.8 V; JTAG and MIO48/49 UART connected. UG482 unused GTP supply/RX/RREF policy applied; internal XADC reference mode. Missing PS oscillator/boot straps, land-pattern dimensions, loading/rail/current/timing checks remain release blockers.',
 'U2':'All 261 pad IDs/functions match Lime v3.1r00 Tables12-15; extra CAD pad262 is the centre GND pad documented by Lime PCB-layout note. 90 UNUSED pins receive explicit no-connect markers. All five pad supplies, four external rail groups, internal LDO joins/capacitors, C25 and CORE_LDO_EN corrected. RF/reference-clock/matching/bias networks, physical land dimensions and operating-mode settings remain open.',
 'IC1':'All 96 pad/function identities match a manual transcription of manufacturer Rev1.0 page9; explicit upper/lower byte, supply-index and active-low aliases are recorded in the comparison script. Local DDR family document decodes I as industrial. BA2 and VREF/reset/ZQ corrected. DDR termination, impedance and timing simulation pending.',
 'IC2':'All 96 pad/function identities match a manual transcription of manufacturer Rev1.0 page9; explicit upper/lower byte, supply-index and active-low aliases are recorded in the comparison script. Local DDR family document decodes I as industrial. BA2 and VREF/reset/ZQ corrected. DDR termination, impedance and timing simulation pending.',
 'IC102':'Source value LP87564W conflicts with cached LP875610 symbol ID. Family pin-function table and thermal pin 27 reviewed; candidate retains intended LP87564W. OTP 1.10/0.85/0.85/1.10 V requires MCU reconfiguration before enabling. Buck 3 cannot maintain 3.3 V from a depleted 1S cell.',
 'U101':'TSSOP20 candidate ordering code selected; power/reset/I2C/CC GPIO and SWD reviewed. STM32 firmware does not exist in recovered backup. Pin PA1 is no longer described as SPI_SCK.',
 'U102':'Pin-function/current-limit/application sections reviewed. CE default pullup added; no BC1.2 data-line connection. ILIM floor is 500 mA, so hardware blocks charger on default-current USB. PMID changed to 8.2 uF; battery cap ground corrected. Exact orderable suffix and cell charge/temperature settings pending.',
 'U103':'Candidate BQ29700DSER replaces unspecified BQ297xy. Final thresholds depend on approved cell and FET resistance/current; not a universal battery-protection selection.',
 'U104':'Ground, CTG, QSTRT and thermal pad all reference protected pack GND. Cell input/VDD reference CELL_POS. ALRT corrected to open-drain electrical type. Verify gauge calibration and pack disconnection behavior.',
 'J201':'Manufacturer 24-pin mechanical drawing reviewed against numbered source footprint. All VBUS/GND pins and both USB 2.0 orientations joined; CC pins connected to TUSB320LAI. SS/SBU pins explicitly unused. Only USB-C connector.',
 'U201':'FT2232HL LQFP64 pin table reviewed: channel A MPSSE JTAG, channel B UART, 12 MHz crystal, 12k REF, 3.3 V rails, internal 1.8 V and Microwire EEPROM. EEPROM bus-power/suspend settings and host JTAG configuration must be tested.',
 'U205':'RWB X2QFN12 pinout verified; sink GPIO mode. OUT1/OUT2 H/H=unattached, H/L=default, L/H=1.5 A, L/L=3 A. Charger gate is controlled by OUT1; high current shunt also requires MCU detection of 3 A.',
 'U207':'DSG WSON8 plus EP9 verified; VIN, VBIAS, ON, CT and VOUT reviewed. 6 A switch limits inrush with CT, not operating current by itself; no reverse blocking or PD negotiation.',
 'U206':'DRT three-pad package and pin order verified. Protects D+/D-. USB-C VBUS/CC protection and connector-level ESD test remain open.',
 'U209':'Microchip 93LC46B is fixed 64x16 Microwire at 2.5–5.5 V. SOIC pin1 CS/2 CLK/3 DI/4 DO/5 GND/8 VCC; 6/7 NC. EEPROM provisioning required.',
 'Y201':'ABM8 3225 four-pad 12 MHz / 18 pF load / B2 option reviewed. 27 pF external loads assume roughly 4.5 pF stray capacitance; validate oscillator start-up and load after routing.',
 'U202':'AP2112K SOT23-5 pin map, voltage/current range reviewed. 3.3 V USB-only bridge regulator. Enumeration and suspend current must be measured on assembled hardware.',
 'J101':'Provisional JST PH two-pin raw cell connection. Exact connector/cell polarity and continuous current must be approved; a higher-current connector may be required.',
 'J102':'Generic 2x3 2.54 mm STM32 1.8 V SWD service header. Supplier MPN and mating interface unresolved.',
 'TH101':'Source is a generic 10k NTC with an axial resistor footprint. Beta, tolerance, package, placement at cell and charger temperature-window calculations are unresolved.'}
def general(c,r):
    v=c['value']
    if 'TPS745' in v or 'TPS746' in v:
        return 'Fixed DRV pin map and WSON6+EP reviewed; input/output caps required. 3.3-to-1.8 V RF post-regulation or SYS-to-1.8 V controller supply. Current headroom reviewed against Lime Table 4; actual PCB thermal design and rail budgets pending.'
    if 'SN74LVC2G125' in v:
        return 'DCU VSSOP8 mapping, 5.5 V tolerant inputs and Ioff reviewed. Target supply /OE isolation or 3.3-to-1.8 V CC translation. Timing and JTAG signal integrity validation pending.'
    if 'MMBT3904' in v:
        return 'Diodes MMBT3904-7-F SOT23 pin1 base/2 emitter/3 collector reviewed. Reset, enumeration, /OE or current-limit switching; verify cold-start and USB detach waveforms.'
    if 'AO3400A' in v:
        return 'AOS SOT23 pin1 gate/2 source/3 drain reviewed. Source back-to-back battery protection topology retained. Cell/FET current and over-current thresholds require a joint calculation.'
    if 'XAL4020' in v:
        return '1 uH XAL4020-102MEC, 8.7 A typical 30%-drop Isat; 6.7 A at 20 C rise. Replaces generic 2.2 uH source per BQ25895 1 uH application recommendation. Check hot inductance/peak current and cell charging profile.'
    if 'XFL4020' in v:
        return '0.47 uH XFL4020-471MEC; 5.1 mOhm max DCR, 6.6 A typical 20%-drop Isat. Custom lands follow Coilcraft Doc745-3: centers 2.37 mm, lands 0.98 x 3.4 mm. PMIC firmware peak limits must remain below qualified hot saturation current.'
    if 'PEC16' in v:
        return 'PEC16 family dimensions/terminal configuration reviewed. 4220F-S0024 has the same horizontal body/push-switch arrangement as source footprint named 4120F-S0012. Supplier drawing dimensions and panel alignment must be confirmed before fabrication.'
    if '503398' in v:
        return 'Molex drawing/product spec reviewed; microSD signal pins retained and four shell pads grounded. Card detect pullup/clock series damping and routing still need review.'
    if 'BLM18' in v:
        return 'Murata manufacturer product data: 0603 / 1.6 x 0.8 x 0.5 mm; 120 ohm at 100 MHz +/-25%; 25 mOhm max DCR; 3 A at 85 C derating to 1 A at 125 C. D suffix is 180 mm paper tape. Source footprint name uses a different BLM18 variant; pad geometry and final filter response require review.'
    if v.startswith(('GRM','T494')):
        return 'Named manufacturer capacitor retained; package and nominal voltage/value reviewed from manufacturer document when available. DC-bias effective capacitance, ESR/inrush and regulator compensation remain to be validated.'
    if r.startswith('C'):
        return 'Generic value only; exact MPN, dielectric, voltage rating and effective capacitance are not specified. Nominal connectivity retained or added per relevant IC application section. Supplier/package selection required before fabrication.'
    if r.startswith('R'):
        return 'Generic value only; exact MPN, tolerance, power rating and package availability are not specified. Function/value checked where described in engineering audit; approve a supplier part before fabrication.'
    return 'Full application/footprint verification pending; do not treat retained source data as approved.'
def docs_for(c):
    return [p for key,tokens in DOCS.items() if c['value'].startswith(key) for t in tokens if (p:=doc(t))]+ONLINE_DOCS.get(c['value'],[])
def rel(p):
    import os
    if isinstance(p,str) and p.startswith('https://'): return p
    return Path(os.path.relpath(p,ROOT)).as_posix()
def dslinks(c):
    found=docs_for(c)
    return '; '.join(f'[{p.stem if isinstance(p,Path) else "Manufacturer product data"}](<{rel(p)}>)' for p in found) or 'No corresponding manufacturer datasheet selected'
def generic(c,r):
    return r.startswith(('C','R','TH')) and not c['value'].startswith(('GRM','T494')) or r=='J102'
def refkey(r):
    m=re.fullmatch(r'([A-Za-z]+)(\d+)',r)
    return (m[1],int(m[2])) if m else (r,0)
rows=[]
for r,c in sorted(P.items(),key=lambda x:refkey(x[0])):
    found=docs_for(c)
    status='PART SELECTION REQUIRED' if generic(c,r) else 'DOCUMENTED REVIEW; RELEASE VALIDATION OPEN' if found else 'MANUFACTURER DATA MISSING'
    rows.append({'Reference':r,'Quantity':1,'CandidateValue':c['value'],'Source':f"{c.get('source_board','new')}:{c.get('source_reference',r)}",'Footprint':c['fp'],'Approval':c['approval'],'AuditStatus':status,'ManufacturerDocuments':'; '.join(rel(p) for p in found),'Review':NOTES.get(r,general(c,r))})
with (ROOT/'verification/prism_integrated_component_audit.csv').open('w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
with (ROOT/'prism_integrated_bom.csv').open('w',newline='',encoding='utf-8-sig') as f:
    keys=['Reference','Quantity','CandidateValue','Footprint','Source','Approval','AuditStatus']
    w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows({k:x[k] for k in keys} for x in rows)
pending=[x for x in rows if x['Approval'].startswith('PENDING') or x['AuditStatus'] in ('PART SELECTION REQUIRED','MANUFACTURER DATA MISSING')]
with (ROOT/'prism_integrated_temporary_bom.csv').open('w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(pending)
groups=defaultdict(list)
for x in rows: groups[(x['CandidateValue'],x['Footprint'],x['Approval'],x['AuditStatus'])].append(x['Reference'])
def table(selected):
    out=['| References | Qty | Candidate value / MPN | Footprint | Approval / validation |','|---|---:|---|---|---|']
    for (v,fp,ap,st),refs in sorted(groups.items()):
        refs=[r for r in refs if r in selected]
        if refs: out.append(f"| {', '.join(refs)} | {len(refs)} | {v} | {fp} | {ap}; {st} |")
    return '\n'.join(out)
(ROOT/'prism_integrated_bom.md').write_text('# PRISM integrated candidate BOM\n\nEngineering review v0.02, 2026-10-03. '+str(len(P))+' schematic/PCB components. This BOM is not a fabrication or purchasing release. Exact MPNs are preserved where selected; generic values are explicitly unresolved.\n\n'+table(set(P))+'\n\nDetailed per-reference evidence is in [component audit](verification/prism_integrated_component_audit.csv).\n',encoding='utf-8')
temporary='''# PRISM integrated temporary BOM — approval pending

Review v0.02, 2026-10-03. No new part or replacement has been approved. Parts below are already represented in the draft schematic/layout unless explicitly listed as a future decision. Generic retained passives are included because the source projects never selected their manufacturer, voltage/power rating or tolerance.

Approve exact devices and ratings, then resolve the release blockers in [engineering audit](prism_integrated_engineering_audit.md). Approval alone does not make this layout ready for manufacture.

## New or replaced devices with selected candidate MPNs

'''+table({x['Reference'] for x in pending if x['Approval'].startswith('PENDING') and not generic(P[x['Reference']],x['Reference'])})+'''

## Support components and retained parts awaiting qualification

'''+table({x['Reference'] for x in pending if generic(P[x['Reference']],x['Reference']) or x['AuditStatus']=='MANUFACTURER DATA MISSING'})+'''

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
'''
(ROOT/'prism_integrated_temporary_bom.md').write_text(temporary,encoding='utf-8')
audit='''# PRISM integrated engineering audit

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

'''
audit+=f"{V['component_count']} components / {V['footprints']} PCB footprints / {V['schematic_pages']} schematic pages. {V['tracks']} tracks, {V['vias']} vias, {V['copper_zones']} zones.\n\n"
audit+='| Check | Result |\n|---|---|\n'+''.join(f"| {x['check']} | {'PASS' if x['passed'] else 'FAIL'} |\n" for x in V['checks'])
audit+=f"| KiCad schematic/PCB parity | {V['drc']['schematic_parity']} findings |\n| ERC | {V['erc']['total']} unresolved findings |\n| DRC | {V['drc']['total']} unresolved findings, plus {V['drc']['unconnected_items']} unrouted connections |\n"
audit+='\nERC and DRC **do not pass**. No design-specific ERC/DRC exclusions were added. Source severity settings are inherited and remaining reported errors are retained. Many footprint gaps are below the inherited 0.2 mm clearance rule; the rule/stackup and imported footprint drill/silkscreen constraints must be resolved with the fabricator.\n\n'
audit+='All 40 supplied local footprint definitions load through KiCad in the direct-library check. Library-file version metadata was added to extracted through-hole footprints; project-library ERC/DRC warnings are now resolved. See [direct library checks](verification/prism_integrated_library_load_checks.json).\n\n'
audit+='Independent manufacturer pin comparisons: [938 pad/function entries](verification/prism_integrated_manufacturer_pinout_comparison.csv), [scope and sources](verification/prism_integrated_manufacturer_pinout_summary.json). These checks do not certify the remaining application or manufacturing decisions.\n\n'
audit+='ERC categories: '+', '.join(f'{k}: {n}' for k,n in V['erc']['by_type'].items())+'.\n\nDRC categories: '+', '.join(f'{k}: {n}' for k,n in V['drc']['by_type'].items())+'.\n\n'
audit+='Reports: [ERC](verification/prism_integrated_erc.json), [DRC](verification/prism_integrated_drc.json), [machine-readable summary](verification/prism_integrated_verification_summary.json), [per-component evidence](verification/prism_integrated_component_audit.csv).\n\n## Per-device datasheet evidence\n\n'
for r,c in sorted(P.items(),key=lambda x:refkey(x[0])):
    if r.startswith(('U','IC','Q','J','Y','FB','L','TH')) or c['value'].startswith(('GRM','T494')):
        audit+=f"**{r} — {c['value']}**: {NOTES.get(r,general(c,r))}\n\n{dslinks(c)}.\n\n"
audit+='Downloaded files and source URLs/hashes are in [datasheet manifest](datasheets/prism_integrated_datasheet_manifest.json). Manufacturer-authored Murata documents are mirrored by distributors where the official product pages were inaccessible; missing downloads remain marked missing. Existing project datasheets were used first.\n'
(ROOT/'prism_integrated_engineering_audit.md').write_text(audit,encoding='utf-8')
(ROOT/'README.md').write_text('''# PRISM integrated KiCad review project

**Engineering review v0.02 — incomplete; not for fabrication.** Combines the recovered mainboard and powerboard and proposes one USB-C port for JTAG, UART and 5 V power. The original projects are preserved.

Open [prism_integrated.kicad_pro](prism_integrated.kicad_pro) in KiCad 10. The [root schematic](prism_integrated.kicad_sch) and [PCB placement](prism_integrated.kicad_pcb) share the project basename. Project-local symbol/footprint tables are included. New components have an Approval field; their values are proposals.

Read [engineering audit](prism_integrated_engineering_audit.md) before editing or approving. Review [temporary BOM](prism_integrated_temporary_bom.md) / [CSV](prism_integrated_temporary_bom.csv); the [full BOM](prism_integrated_bom.md) / [CSV](prism_integrated_bom.csv) includes every placed component. [Component audit](verification/prism_integrated_component_audit.csv) records datasheet evidence and unresolved qualifications individually.

The PCB is an unrouted placement on a provisional 204 x 128 mm six-layer outline. ERC/DRC failures are retained in verification, with zero schematic/PCB parity mismatches in the latest run. No Gerbers or fabrication release are supplied. Remaining decisions include battery-compatible 3.3 V conversion, RF/processor clock plans, RF interfaces, battery/charge specification, passive MPNs, enclosure and stackup/routing.

The shared connector supports an FT2232H MPSSE JTAG channel and a Zynq UART channel. USB charging requires a Type-C source advertising 1.5 A or 3 A; a default-current host powers the bridge while the radio uses its battery. USB PD is not implemented. Host cable recognition and enumeration/suspend behavior require configuration and hardware validation.

`tools/` contains reproducible source extraction, design construction and verification utilities. Construction scripts rebuild the draft and will overwrite manual candidate edits; use them only deliberately. After schematic edits, export a fresh KiCad XML netlist before running layout synchronization. The final source files and the exported verification reports are the deliverables.
''',encoding='utf-8')
print('Generated full and temporary BOMs, per-component audit, engineering audit and README')
print('Approval rows:',len(pending),'Component audit:',len(rows),'Status:',dict(Counter(x['AuditStatus'] for x in rows)))
