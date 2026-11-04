"""Export a restricted low-speed routing experiment; never overwrite active PCB."""
from pathlib import Path
import json,hashlib,re
import pcbnew
from sexpr import parse,write,child,children,a,Atom
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'routing';OUT.mkdir(exist_ok=True)
b=pcbnew.LoadBoard(str(ROOT/'prism_integrated.kicad_pcb'))
pcbnew.ExportSpecctraDSN(b,str(OUT/'baseline.dsn'))
s=(OUT/'baseline.dsn').read_text();start=s.index('(parser');end=s.index('(resolution')
d=parse(s[:start]+s[end:]);network=child(d,'network')
prefixes=('BOOT_MIO','ENC1_','ENC2_','PWR_UART_','SOC_UART_','FT_UART_','PWR_I2C_','SOC_I2C_','TOUCH_','TP_')
exact={'CHARGER_CE_N','CHARGER_INT_N','CHARGER_STAT_N','GAUGE_ALERT_N','PMIC_PGOOD','SOC_POR_N','DISP_RESET_N','DISP_BL','DISP_DC','DISP_CS_N','PMIC_EN0','PMIC_EN1','PMIC_EN2','PMIC_EN3'}
selected={str(n[1]) for n in children(network,'net') if str(n[1]).startswith(prefixes) or str(n[1]) in exact}
for c in children(network,'class'):c[:]=[x for i,x in enumerate(c) if i<2 or isinstance(x,list) or str(x) not in selected]
network.append([Atom('class'),Atom('CONTROL_REVIEW')]+[Atom(n) for n in sorted(selected)]+[[Atom('circuit'),[Atom('use_via'),'Via[0-5]_450:200_um']],[Atom('rule'),a('width',100),a('clearance',100)]])
for layer in children(child(d,'structure'),'layer'):
    child(layer,'type')[1]=Atom('power' if layer[1] in ('In1.Cu','In4.Cu') else 'signal')
for item in child(d,'wiring')[1:]:
    if isinstance(item,list) and child(item,'type'):child(item,'type')[1]=Atom('protect')
write(OUT/'control_candidate.dsn',d)
ignored=[str(c[1]) for c in children(network,'class') if c[1]!='CONTROL_REVIEW']
(OUT/'control_manifest.json').write_text(json.dumps({'baseline_sha256':hashlib.sha256((ROOT/'prism_integrated.kicad_pcb').read_bytes()).hexdigest(),'baseline_missing_connections':b.GetConnectivity().GetUnconnectedCount(False),'selected_nets':sorted(selected),'ignore_classes':ignored,'trace_width_mm':.1,'via_diameter_mm':.45,'drill_mm':.2,'reserved_ground_layers':['In1.Cu','In4.Cu'],'status':'routing experiment, not a qualified layout'},indent=2))
print('Selected',len(selected),'control nets; ignore classes:',','.join(ignored))
