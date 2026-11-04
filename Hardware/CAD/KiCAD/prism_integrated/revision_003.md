# Revision 003 engineering checkpoint — 2026-10-30

**Incomplete; do not manufacture or energize as a finished product.** Target: SISO transmit/receive, 30 MHz–3.8 GHz tuning and up to 20 MHz instantaneous bandwidth. The integrated project is the active candidate. Original mainboard/powerboard files remain preserved. Earlier v002 reports and previews are historical.

## Saved implementation and checks

420 PCB sites, 34 schematic pages, 55 project-local footprint definitions. The synchronized BOM contains 390 fitted parts, 12 DNP sites and 18 board features. Nine purchase groups still lack exact MPNs. No supplier pricing or stock is assumed.

Latest KiCad checks: zero ERC findings; zero geometric DRC findings; zero schematic/PCB parity mismatches. **DRC separately reports 499 unconnected items.** Only ground routing is implemented: 377 short segments, 463 vias and two filled reference planes. Six additional zones are mounting keepouts, not copper pours. These checks do not establish RF performance, safe power operation or routability. All logical integration assertions and local footprint loads pass.

Implemented support includes processor and RF clocks, SD boot straps, DDR references and termination, display/control connectors, a dedicated 3.3 V buck-boost supply, RF LDO pre-regulation, five RF connector paths, mounting holes and test points. RF pre-regulation is now **2.50 V**; C106 is on the filtered BAT side of R111, as required by the BQ29700 application topology.

The low TX path now has 100 nF DC blocks and independent Coilcraft 4310LC-352KEC wideband bias feeds ahead of its 47 nH tuning elements. The custom choke land pattern follows manufacturer document 878-1; it is not a qualified replacement for the reference design's 100 µH choke. Five TPD1E0B04DPYR ESD devices were added at the antenna paths. Complete matching, layout parasitics and RF overload protection remain unqualified. The 100 pF blocks on the receive paths do not establish acceptable 30 MHz reception.

## Release blockers, in priority order

1. **Battery current path:** the BQ29700/AO3400A combination remains unsuitable for an assumed multiamp load without redesign. Two 48 mΩ worst-case FET resistances at 2.5 V gate drive imply about 1.04 A at a nominal 100 mV trip threshold, before temperature and threshold tolerances. Select the protection topology, FETs, fuse, harness and connector contacts together from a completed worst-case power budget. Do not bypass protection to obtain more current.
2. **Power-fault reset:** MCU control of Q301 provides startup reset, but PMIC_PGOOD is not a hardware rail-fault reset path. Add and verify an independent core/auxiliary supply supervisor and shutdown sequencing; PMIC PG alone can mask disabled rails. No supervisor has yet been implemented. PMIC voltage, slew and enable sequencing firmware is mandatory; OTP voltages are not the required rail voltages.
3. Complete FPGA/DDR escape, termination placement, signal and power routing, length matching and return paths. Confirm impedance against the chosen fabricator's actual stackup and run SI/PI analysis. Current widths and six-layer stackup are preliminary; neither JLCPCB nor PCBWay has approved them.
4. Complete per-band RF matching, low-frequency RX design, bias-network models, clock integrity and conducted RF tests. Select band filters before radiated TX. The board has no external PA or validated emission filter. A nominal 6 GHz balun rating does not qualify the complete 3.8 GHz signal path.
5. Close regulator stability, effective capacitor values under bias, thermal dissipation, load transients and charge behavior. Validate display/SD/USB firmware. FT2232H is a JTAG/UART bridge, not a verified full-bandwidth IQ streaming interface.
6. Select remaining passive MPNs, pack supplier, harness SKUs and display sample; qualify footprints and complete physical enclosure fit. Printed plastic is not RF shielding. Thermal and ESD tests remain required.

## Useful calculation bounds

- Four 3.5 Ah, 3.6 V cells in 1S4P give **50.4 Wh nominal**, not guaranteed usable energy. Runtime depends on measured average power, conversion losses, temperature, cell aging and cutoff.
- Target buck-boost feedback: 0.5 × (1 + 1000/178) = **3.309 V nominal**; resistor/reference tolerances and line/load regulation still apply.
- At an assumed aggregate RF LDO load of 2.19 A, 2.5-to-1.8 V conversion dissipates **1.533 W**, versus 3.285 W from 3.3 V. The 2.19 A assumption is not a completed power budget. Nominal LDO headroom is 0.7 V, with actual minimum set by tolerances and ripple.
- Twenty-four 40.2 Ω branches at a 0.75 V logic-to-VTT difference give **0.448 A** as a simple simultaneous static bound; simulation must include switching behavior and driver impedance.
- At 30 MHz, an ideal 100 pF capacitor has **53.05 Ω** reactance; 100 nF has **0.053 Ω**. Real RF behavior requires capacitor impedance models, not ideal arithmetic alone.
- At 30.72 MS/s and 12 bits each for I and Q, payload is **737.28 Mbit/s per direction**, before framing. A 20 MHz complex bandwidth also needs allowance for filter transitions.

## Primary references

- [LimeSDR USB reference schematic](https://raw.githubusercontent.com/myriadrf/LimeSDR-USB/master/hardware/plug/1v4/Project%20Outputs%20for%20LimeSDR-USB_1v4_LMS031pad/LimeSDR-USB_1v4_schematic_r7.PDF)
- [BQ297xx protection](https://www.ti.com/lit/ds/symlink/bq2970.pdf), [AO3400A](https://www.aosmd.com/sites/default/files/res/datasheets/AO3400A.pdf)
- [TPS746 RF LDO](https://www.ti.com/lit/ds/symlink/tps746.pdf), [TPS63020](https://www.ti.com/lit/ds/symlink/tps63020.pdf), [TPS51200](https://www.ti.com/lit/ds/symlink/tps51200.pdf)
- [AMD UG933 board design](https://docs.amd.com/api/khub/documents/emfVNNoDnc5paYCtwGzwPg/content)
- [Waveshare display](https://www.waveshare.com/wiki/3.5inch_Capacitive_Touch_LCD), [Molicel M35A](https://www.molicel.com/product/inr-18650-m35a/)

Construction scripts regenerate the candidate and overwrite its generated placement. Preserve a backup and check for manually routed nets before running them. No manufacturing outputs are supplied for this unfinished revision.
