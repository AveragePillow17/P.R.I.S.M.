from pathlib import Path
from collections import Counter
import xml.etree.ElementTree as ET
import json
from sexpr import read, child, children, prop

ROOT = Path(__file__).resolve().parents[1]
CAD = ROOT.parent
out = {}
for board in ('mainboard', 'powerboard'):
    folder = CAD/f'prism_{board}'
    net = ET.parse(ROOT/f'verification/prism_{board}_source_netlist.xml').getroot()
    comps = {c.get('ref'): {'value':c.findtext('value'), 'fp':c.findtext('footprint'), 'pins':{}}
             for c in net.findall('components/comp')}
    nets = {}
    for n in net.findall('nets/net'):
        name = n.get('name')
        nodes = [(p.get('ref'),p.get('pin'),p.get('pinfunction'),p.get('pintype')) for p in n.findall('node')]
        nets[name] = nodes
        for ref,pin,fn,typ in nodes:
            if ref in comps:
                comps[ref]['pins'][pin] = {'name':fn,'net':name,'type':typ}
    pcb = read(folder/f'prism_{board}.kicad_pcb')
    fps = {prop(f,'Reference'):{'value':prop(f,'Value'),'fp':f[1], 'at':child(f,'at')[1:],
                              'pads':[(p[1], child(p,'net'),child(p,'pinfunction')) for p in children(f,'pad')]}
           for f in children(pcb,'footprint')}
    summary = {'components':len(comps),'pcb_footprints':len(fps),'pcb_items':dict(Counter(str(x[0]) for x in pcb if isinstance(x,list))),
               'pcb_bounds':[x for x in children(pcb,'gr_rect')],
               'global_labels':sorted({str(c[1]) for f in folder.glob('*.kicad_sch') for c in children(read(f),'global_label')}),
               'comps':comps, 'nets':nets, 'fps':fps}
    out[board] = summary
    print(board, 'components',len(comps),'footprints',len(fps),'items',summary['pcb_items'])
    print('Labels:',summary['global_labels'])
    print('Outline:',summary['pcb_bounds'])
    for ref,c in comps.items():
        if ref.startswith(('U','IC','J','Q','TH','L')):
            print(ref,c['value'],c['fp'],c['pins'] if ref!='U1' or board=='powerboard' else {p:v for p,v in c['pins'].items() if any(k in (v['name'] or '') for k in ['TCK','TDI','TDO','TMS','VCC','MIO48','MIO49','MIO8','MIO9'])})
    print('PCB differences:',[(r,f['value'], comps.get(r,{}).get('value')) for r,f in fps.items() if r not in comps or comps[r]['value'] != f['value']])
    print('Missing PCB:',set(comps)-set(fps))
(ROOT/'verification/prism_source_inventory.json').write_text(json.dumps(out,indent=2))
