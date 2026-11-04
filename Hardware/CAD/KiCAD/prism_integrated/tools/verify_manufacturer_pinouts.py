"""Compare independent manufacturer pin maps with cached CAD symbol pin names.

This checks pad identity, not complete application design, timing or ratings.
DDR rows are transcribed from the rendered SMARTsemi Rev1.0 page 9 top view.
LMS EP uses the local footprint's additional 262 designation; Lime's PCB layout
note confirms the centre ground pad separately from the 261 signal/power pads.
"""
from pathlib import Path
import re,json,csv,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
NET=ET.parse(ROOT/'verification/prism_integrated_netlist.xml').getroot()
D=json.loads((ROOT/'verification/prism_integrated_design_data.json').read_text())
def symbol_pins(ref):
    c=next(c for c in NET.findall('components/comp') if c.get('ref')==ref)
    src=c.find('libsource')
    lib=next(p for p in NET.findall('libparts/libpart') if p.get('part')==src.get('part') and p.get('lib')==src.get('lib'))
    return {p.get('num'):p.get('name') for p in lib.findall('pins/pin')}
maps={}
t=(ROOT/'datasheets/amd_xc7z015_clg485_package_pinout.txt').read_text()
maps['U1']={m[1]:m[2] for m in re.finditer(r'^([A-Z]{1,2}[0-9]{1,2})\s+(\S+)',t,re.M)}
assert len(maps['U1'])==484
t=(ROOT/'verification/datasheet_text/lime_lms7002m_rf_transceiver_datasheet_v3_1r00.txt').read_text(encoding='utf-8')
maps['U2']={m[2]:m[3] for m in re.finditer(r'^([0-9]{1,3}) ([A-Z]{1,2}[0-9]{1,2}) +(\S+)',t,re.M) if int(m[1])<=261}
assert len(maps['U2'])==261
maps['U2'].update({'T32':'DIGPRVDD2/DIGPRPOC','T30':'DIGPRGND1/DIGPRGND2','R33':'ENABLE_IQSEL2','262':'GND'})
ddr_rows={
 'A':'VDDQ DQU5 DQU7 DQU4 VDDQ VSS',
 'B':'VSSQ VDD VSS DQSU_N DQU6 VSSQ',
 'C':'VDDQ DQU3 DQU1 DQSU_P DQU2 VDDQ',
 'D':'VSSQ VDDQ DMU DQU0 VSSQ VDD',
 'E':'VSS VSSQ DQL0 DML VSSQ VDDQ',
 'F':'VDDQ DQL2 DQSL_P DQL1 DQL3 VSSQ',
 'G':'VSSQ DQL6 DQSL_N VDD VSS VSSQ',
 'H':'VREFDQ VDDQ DQL4 DQL7 DQL5 VDDQ',
 'J':'NC VSS RAS_N CK_P VSS NC',
 'K':'ODT VDD CAS_N CK_N VDD CKE',
 'L':'NC CS_N WE_N A10_AP ZQ NC',
 'M':'VSS BA0 BA2 NC VREFCA VSS',
 'N':'VDD A3 A0 A12_BC BA1 VDD',
 'P':'VSS A5 A2 A1 A4 VSS',
 'R':'VDD A7 A9 A11 A6 VDD',
 'T':'VSS RESET_N A13 A14 A8 VSS'}
ddr={r+str(col):name for r,names in ddr_rows.items() for col,name in zip((1,2,3,7,8,9),names.split())}
maps['IC1']=ddr;maps['IC2']=ddr
def normalize(name):
    aliases={'DQSU':'DQSU_P','~{DQSU}':'DQSU_N','DQSL':'DQSL_P','~{DQSL}':'DQSL_N',
             'CK':'CK_P','~{CK}':'CK_N','~{RAS}':'RAS_N','~{CAS}':'CAS_N',
             '~{CS}':'CS_N','~{WE}':'WE_N','~{RESET}':'RESET_N',
             'A10_AP':'A10','A10/AP':'A10','A12_BC':'A12','A12/~{BC}':'A12'}
    name=aliases.get(name,name)
    name=re.sub(r'^(VDDQ|VSSQ|VDD|VSS|NC)_[0-9]+$',r'\1',name)
    if re.fullmatch(r'DQU[0-7]',name): name='DQ'+str(8+int(name[-1]))
    if re.fullmatch(r'DQL[0-7]',name): name='DQ'+name[-1]
    return re.sub(r'[^A-Z0-9]','',name.upper())
rows=[];issues=[]
for ref,expected in maps.items():
    actual=symbol_pins(ref)
    for pin in sorted(set(expected)|set(actual)):
        exp=expected.get(pin);act=actual.get(pin)
        same=exp is not None and act is not None and normalize(exp)==normalize(act)
        rows.append({'Reference':ref,'Pin':pin,'ManufacturerFunction':exp,'SymbolFunction':act,'Result':'MATCH' if same else 'REVIEW REQUIRED'})
        if not same: issues.append(rows[-1])
with (ROOT/'verification/prism_integrated_manufacturer_pinout_comparison.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
summary={'scope':'Independent pad-number/function comparison only; not application, electrical-rating or manufacturing approval.',
 'sources':{'U1':'datasheets/amd_xc7z015_clg485_package_pinout.txt; 484 entries as supplied by AMD',
 'U2':'Local Lime v3.1r00 Tables12-15; separate centre ground pad per PCB layout note',
 'IC1/IC2':'Local SMARTsemi Rev1.0 page9 top-view diagram; manual transcription and explicit function aliases'},
 'rows_checked':len(rows),'mismatches':issues}
(ROOT/'verification/prism_integrated_manufacturer_pinout_summary.json').write_text(json.dumps(summary,indent=2))
print('Manufacturer pad/function comparisons:',len(rows),'rows;',len(issues),'mismatches')
for issue in issues: print(issue)
assert not issues,'Manufacturer pin identity mismatches require repair'
