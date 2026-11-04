"""Assert the candidate's logical and physical synchronization; never waive ERC/DRC."""
from pathlib import Path
from collections import Counter
import json,xml.etree.ElementTree as ET,hashlib,csv
from sexpr import read,children,child,prop
import pcbnew
ROOT=Path(__file__).resolve().parents[1]
D=json.loads((ROOT/'verification/prism_integrated_design_data.json').read_text())
NET=ET.parse(ROOT/'verification/prism_integrated_netlist.xml').getroot()
ACT={(p.get('ref'),p.get('pin')):n.get('name') for n in NET.findall('nets/net') for p in n.findall('node')}
PARTS=D['parts'];PCB=read(ROOT/'prism_integrated.kicad_pcb')
FPS={prop(f,'Reference'):f for f in children(PCB,'footprint')}
checks=[]
def check(name,errors):
    checks.append({'check':name,'passed':not errors,'errors':errors})
check('Every specified schematic pin is on its intended net',[(r,p,n,ACT.get((r,p))) for r,c in PARTS.items() for p,n in c['nets'].items() if n and ACT.get((r,p))!=n])
check('One PCB footprint per BOM component',sorted(set(PARTS)^set(FPS)))
check('PCB pad nets match exported schematic',[(r,p[1],ACT.get((r,p[1])),child(p,'net')[1] if child(p,'net') else None) for r,f in FPS.items() for p in children(f,'pad') if p[1] and ACT.get((r,p[1])) and (not child(p,'net') or child(p,'net')[1]!=ACT[(r,p[1])])])
check('Only one USB-C port remains',[] if [r for r,c in PARTS.items() if 'USB4105' in c['value'] or 'UJ32' in c['value']]==['J201'] else ['USB connector inventory mismatch'])
check('Obsolete USB3320 removed',[r for r,c in PARTS.items() if 'USB3320' in c['value']])
check('Raw cell negative has no signal-bus/MCU bypass',[(r,p) for (r,p),n in ACT.items() if n=='CELL_NEG' and r not in ('J101','U103','Q101','Q102','C106','#FLG004')])
required={('U1','H11'):'JTAG_TCK',('U1','H10'):'JTAG_TMS',('U1','H9'):'JTAG_TDI',('U1','G9'):'JTAG_TDO',('U1','C9'):'SOC_UART_RX',('U1','D12'):'SOC_UART_TX',('U1','G13'):'+1V8_PLL',('U1','T11'):'+3V3_TARGET',('U1','T14'):'+3V3_TARGET',('U1','T15'):'+3V3_TARGET',('U2','C25'):'LMS_CORE_1V25',('U2','U33'):'+1V8_RF_IO',('U104','4'):'GND'}
check('Reviewed critical pin connections',[(r,p,n,ACT.get((r,p))) for (r,p),n in required.items() if ACT.get((r,p))!=n])
check('USB-C USB 2.0 orientations are joined',[(p,n,ACT.get(('J201',p))) for p,n in {'A6':'USB_DP','B6':'USB_DP','A7':'USB_DM','B7':'USB_DM','A5':'USB_CC1','B5':'USB_CC2'}.items() if ACT.get(('J201',p))!=n])
check('All hierarchy sheets exist',[s['file'] for s in D['sheets'] if not (ROOT/s['file']).exists()])
table=read(ROOT/'fp-lib-table')
libraries={child(l,'name')[1]:child(l,'uri')[1].replace('${KIPRJMOD}',str(ROOT)) for l in children(table,'lib')}
local_loads=[]
for fp_id in sorted({c['fp'] for c in PARTS.values()}):
    namespace,name=fp_id.split(':',1)
    loaded=pcbnew.FootprintLoad(libraries[namespace],name)
    local_loads.append({'footprint':fp_id,'library':libraries[namespace],'loaded':loaded is not None,'pad_count':len(list(loaded.Pads())) if loaded else 0})
check('Every supplied local footprint loads through KiCad',[x['footprint'] for x in local_loads if not x['loaded']])
check('Project root UUID matches schematic',[] if json.loads((ROOT/'prism_integrated.kicad_pro').read_text())['schematic']['top_level_sheets'][0]['uuid']==D['root_uuid'] else ['root UUID mismatch'])
with (ROOT/'verification/prism_integrated_manufacturer_pinout_comparison.csv').open(newline='') as f:
    unused=[r['Pin'] for r in csv.DictReader(f) if r['Reference']=='U2' and r['ManufacturerFunction']=='UNUSED']
check('All 90 manufacturer UNUSED LMS pads remain unconnected',[(p,ACT.get(('U2',p))) for p in unused if PARTS['U2']['nets'].get(p) is not None or ACT.get(('U2',p)) and not ACT[('U2',p)].startswith('unconnected-')])
(ROOT/'verification/prism_integrated_library_load_checks.json').write_text(json.dumps(local_loads,indent=2))
ERC=json.loads((ROOT/'verification/prism_integrated_erc.json').read_text())
DRC=json.loads((ROOT/'verification/prism_integrated_drc.json').read_text())
ev=[v for s in ERC['sheets'] for v in s['violations']]
summary={'candidate_status':'INCOMPLETE ENGINEERING REVIEW; NOT FOR FABRICATION','component_count':len(PARTS),'schematic_pages':len(D['sheets'])+1,'footprints':len(FPS),'tracks':len(children(PCB,'segment')),'vias':len(children(PCB,'via')),'copper_zones':sum(child(z,'keepout') is None for z in children(PCB,'zone')),'mounting_keepout_rule_areas':sum(child(z,'keepout') is not None for z in children(PCB,'zone')),'checks':checks,'erc':{'total':len(ev),'by_type':dict(Counter(v['type'] for v in ev))},'drc':{'total':len(DRC['violations']),'by_type':dict(Counter(v['type'] for v in DRC['violations'])),'unconnected_items':len(DRC['unconnected_items']),'schematic_parity':len(DRC['schematic_parity'])}}
(ROOT/'verification/prism_integrated_verification_summary.json').write_text(json.dumps(summary,indent=2))
fresh_board=pcbnew.LoadBoard(str(ROOT/'prism_integrated.kicad_pcb'))
fresh_board.BuildConnectivity();fresh_board.GetConnectivity().RecalculateRatsnest()
summary['drc']['unconnected_total_uncapped']=fresh_board.GetConnectivity().GetUnconnectedCount(False)
summary['drc']['report_may_be_truncated']=summary['drc']['unconnected_total_uncapped']>summary['drc']['unconnected_items']
(ROOT/'verification/prism_integrated_verification_summary.json').write_text(json.dumps(summary,indent=2))
with (ROOT/'verification/prism_integrated_pin_connectivity.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['Reference','Pin','Net','SchematicFieldValue','Footprint'])
    w.writerows((r,p,n,PARTS[r]['value'],PARTS[r]['fp']) for (r,p),n in sorted(ACT.items()) if r in PARTS)
sources=[]
for b in ('mainboard','powerboard'):
    for p in sorted((ROOT.parent/f'prism_{b}').glob('*.kicad_*')):
        sources.append({'file':p.relative_to(ROOT.parents[3]).as_posix(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(ROOT/'verification/prism_integrated_source_fingerprints.json').write_text(json.dumps(sources,indent=2))
print(json.dumps({k:v for k,v in summary.items() if k!='checks'},indent=2))
for c in checks: print(('PASS' if c['passed'] else 'FAIL'),c['check'],c['errors'][:8])
assert all(c['passed'] for c in checks),'Integration synchronization failed'
