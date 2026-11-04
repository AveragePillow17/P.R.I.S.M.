"""Build the review candidate from source netlists, preserving symbol UUIDs.

All intentional changes are recorded in prism_integrated_connectivity_changes.csv.
This produces an approval-stage design, not fabrication outputs.
"""
from pathlib import Path
from copy import deepcopy
import json, math, re, uuid, csv
from collections import defaultdict
from sexpr import Atom, a, read, write, child, children, prop, walk, parse

ROOT=Path(__file__).resolve().parents[1]
CAD=ROOT.parent
KICAD=Path('C:/Program Files/KiCad/10.0/share/kicad')
NAME='prism_integrated'
UID=str(uuid.uuid5(uuid.NAMESPACE_URL, 'prism/integrated/rev0.02'))
INV=json.loads((ROOT/'verification/prism_source_inventory.json').read_text())
LIBS={}
PARTS={}
CHANGES=[]
SHEETS=[]
NAMESPACE=uuid.UUID(UID)

def uid(text): return str(uuid.uuid5(NAMESPACE,text))
def effects(size=1.0,hide=False,justify=None):
    result=[Atom('effects'),[Atom('font'),a('size',size,size)]]
    if hide: result.append(a('hide','yes'))
    if justify: result.append(a('justify',justify))
    return result
def property_(key,value,x=0,y=0,hide=False):
    return [Atom('property'),key,str(value),a('at',x,y,0),effects(1.0,hide)]
def setprop(node,key,value):
    p=next((p for p in children(node,'property') if p[1]==key),None)
    if p: p[2]=str(value)
    else: node.append(property_(key,value,hide=True))
def label(name,x,y,angle=0,size=.8):
    return [Atom('global_label'),name,a('shape','passive'),a('at',round(x,4),round(y,4),angle),effects(size,justify='right' if angle in (180,270) else 'left'),[Atom('uuid'),str(uuid.uuid4())],property_('Intersheetrefs','',x,y,True)]
def text_(message,x,y,size=1.27):
    return [Atom('text'),message,a('at',x,y,0),effects(size),[Atom('uuid'),str(uuid.uuid4())]]
def source_ref(board,ref):
    if board=='mainboard': return ref
    m=re.fullmatch(r'([A-Za-z]+)(\d+)',ref)
    return f'{m[1]}{int(m[2])+100}' if m else ref
def canonical(board,name):
    rails={
      'GND':'GND','+BATT':'CELL_POS','-BATT':'CELL_NEG',
      'VCCINT':'+1V0_CORE','VCCPINT':'+1V0_CORE','VCCBRAM':'+1V0_CORE',
      'VCCAUX':'+1V8_SOC','VCCPAUX':'+1V8_SOC','VCCO_34':'+1V8_RF_IO',
      'VCCO_35':'+1V8_RF_IO','VCCO_MIO0':'+1V8_SOC','VCCO_0':'+3V3_TARGET',
      'VCCO_MIO1':'+3V3_TARGET','VCCO_DDR':'+1V5_DDR','VCCPLL':'+1V8_PLL',
      '+2V0':'+3V3_TARGET','VDD_1V8':'+1V8_RF_ANA','VDD_1V8_DIG':'+1V8_RF_IO',
      'VDD_1V8_AUX':'+1V8_RF_AUX','VDD_1V8_LDO':'+1V8_RF_LDO',
      'FB_B0':'+1V5_DDR','FB_B1':'+1V0_CORE','FB_B2':'+1V8_SOC','FB_B3':'+3V3_TARGET',
      'SYS_3V5':'SYS_BAT','+1V8':'+1V8_AON','USB_VCC':'USB_VBUS_CHARGER',
      'I2C_SCL_1V8':'PWR_I2C_SCL','I2C_SDA_1V8':'PWR_I2C_SDA',
      'EN1':'PMIC_EN1','EN2':'PMIC_EN2','EN3':'PMIC_EN3','PMIC_RST':'PMIC_RESET_N',
      'PGD_S':'PMIC_PGOOD','INT_PMIC':'PMIC_INT_N','INT_CHRG':'CHARGER_INT_N',
      'ALRT_GAUGE':'GAUGE_ALERT_N','CE_CHRG':'CHARGER_CE_N','STAT_CHG':'CHARGER_STAT_N',
      'NRST':'MCU_RESET_N','SWDIO':'MCU_SWDIO','SWCLK':'MCU_SWCLK',
    }
    if name in rails: return rails[name]
    if name=='NC' or name.startswith('unconnected-'): return None
    if name.startswith(('Net-', '/')):
        names=sorted(n for n in INV[board]['nets'] if n.startswith(('Net-','/')))
        return ('MB' if board=='mainboard' else 'PWR')+f'_N{names.index(name)+1:03}'
    return ('PWR_' if board=='powerboard' else '')+name

def override(board,ref,pin,name):
    c=INV[board]['comps'][ref]
    old=c['pins'].get(pin,{}).get('net')
    CHANGES.append({'source_board':board,'source_reference':ref,'integrated_reference':source_ref(board,ref),
                    'pin':pin,'source_net':old,'candidate_net':name or 'NO_CONNECT'})
    OVERRIDES[(board,ref,pin)]=name

OVERRIDES={}
# Correct the PS PLL supply and make the dedicated JTAG and UART connections.
for p,n in {'H11':'JTAG_TCK','H10':'JTAG_TMS','H9':'JTAG_TDI','G9':'JTAG_TDO',
            'C9':'SOC_UART_RX','D12':'SOC_UART_TX','G13':'+1V8_PLL',
            'T8':'SOC_INIT_N','T9':'+3V3_TARGET','B18':'SOC_POR_N','C14':'SOC_SRST_N',
            'V10':'SOC_PROGRAM_N','T10':'SOC_DONE','K12':'+1V8_SOC','G14':'GND',
            'L11':'GND','M12':'GND','L12':'GND','M11':'GND',
            'T11':'+3V3_TARGET','T14':'+3V3_TARGET','T15':'+3V3_TARGET'}.items(): override('mainboard','U1',p,n)
for p,v in INV['mainboard']['comps']['U1']['pins'].items():
    if (v['name'] or '').startswith(('GND','DXP','DXN')): override('mainboard','U1',p,'GND')
    if (v['name'] or '').startswith('VCCO_13'): override('mainboard','U1',p,'+1V8_SOC')
    if (v['name'] or '').startswith(('MGTAVCC','MGTAVTT')): override('mainboard','U1',p,'GND')
    if (v['name'] or '').startswith(('MGTRXP','MGTRXN','MGTRREF')): override('mainboard','U1',p,'GND')
    if (v['name'] or '').startswith(('MGTREFCLK','MGTTXP','MGTTXN','RSVDGND')): override('mainboard','U1',p,None)
    if v['net'] in [f'USB_D{i}' for i in range(8)]+['CLKOUT','DIR','NXT','STP','RST_B']:
        override('mainboard','U1',p,None)
# All five LMS digital pad supplies must have the same voltage. The source
# omitted two of them. C25 is an internal 1.25 V output, never a ground pin.
for p in ('AH30','W33','W31','H32','T32'): override('mainboard','U2',p,'+1V8_RF_IO')
override('mainboard','U2','C25','LMS_CORE_1V25')
override('mainboard','U2','U33','+1V8_RF_IO')
# Lime power application note, Table 4 / Figure 3: four external groups.
for p in ('G3','D16','H6','AK22','AM26','E21','E17'): override('mainboard','U2',p,'+1V8_RF_ANA')
for p in ('N1','AF4','D24'): override('mainboard','U2',p,'+1V8_RF_LDO')
for p in ('AE3','AM18'): override('mainboard','U2',p,'+1V8_RF_AUX')
override('mainboard','U2','AA31','GND')
for p,v in INV['mainboard']['comps']['U2']['pins'].items():
    if 'GND' in (v['name'] or ''): override('mainboard','U2',p,'GND')
# Manufacturer v3.1r00 Tables 12-15: UNUSED pads have no external function.
rf_text=(ROOT/'verification/datasheet_text/lime_lms7002m_rf_transceiver_datasheet_v3_1r00.txt').read_text(encoding='utf-8')
rf_unused=[m[2] for m in re.finditer(r'^([0-9]{1,3}) ([A-Z]{1,2}[0-9]{1,2}) +(\S+)',rf_text,re.M) if m[3]=='UNUSED']
assert len(rf_unused)==90
for p in rf_unused: override('mainboard','U2',p,None)
RF_INTERNAL_GROUPS=[('J5','K6'),('K2','L5'),('D6','F8')]+[(p,) for p in ('A17','M4','AG5','AD6','G5','AF6','AD4','AF2','J3','P4','L33','R31','C21','F20','E19','F24','B16','AA29','AE29','AL21','AP26','AN23','AJ25','AL19','AM20','AN17')]
for group in RF_INTERNAL_GROUPS:
    for p in group: override('mainboard','U2',p,'LMS_INT_'+group[0])
# DDR references and calibration; the source has no ZQ resistors.
for ref,index in [('IC1',0),('IC2',1)]:
    for p,v in INV['mainboard']['comps'][ref]['pins'].items():
        n=v['name'] or ''
        if n.startswith(('VREFCA','VREFDQ')): override('mainboard',ref,p,f'PS_DDR_VREF{index}')
        if n.startswith('ZQ'): override('mainboard',ref,p,f'DDR_ZQ_{index}')
        if 'RESET' in n: override('mainboard',ref,p,'DDR_RESET_N')
for p,v in INV['mainboard']['comps']['U1']['pins'].items():
    if 'PS_DDR_DRST_B' in (v['name'] or ''): override('mainboard','U1',p,'DDR_RESET_N')
for p in ('11','12','13','14'): override('mainboard','J1',p,'GND')
for ref in ('IC1','IC2'): override('mainboard',ref,'M3','BA2')
for p,n in {'H20':'DM1','AA21':'DM3','M16':'DDR_VRN','N16':'DDR_VRP'}.items(): override('mainboard','U1',p,n)
# Gauge and controller are referenced to protected pack ground. No signal bus
# is routed to raw CELL_NEG. Only the protection IC and FET are on CELL_NEG.
override('powerboard','U4','4','GND')
override('powerboard','IC2','19','PMIC_INT_N')
override('powerboard','IC2','3','GND')
override('powerboard','U1','7','CC_CURRENT_1V8_1')
override('powerboard','U1','8','CC_CURRENT_1V8_2')
override('powerboard','U1','11','USB_HIGH_CURRENT_EN')
override('powerboard','U1','13','PMIC_RESET_N')
override('powerboard','U1','14','MCU_GAUGE_ALERT')
override('powerboard','U1','10','PWR_UART_RX')
override('powerboard','U1','9','PWR_UART_TX')
override('powerboard','R3','2','+1V8_AON')
override('powerboard','R4','2','+1V8_AON')
override('powerboard','U2','2',None)
override('powerboard','U2','3',None)
override('powerboard','U2','12',None)
override('powerboard','U2','24',None)
override('powerboard','U1','4','+1V8_AON')
override('powerboard','C9','2','GND')
# Exact footprint/source corrections.
REPLACEMENTS={('mainboard',r):('TPS74518PQWDRVRQ1','prism_integrated:TPS745_DRV_FIXED') for r in ('U4','U5','U6','U7')}
REPLACEMENTS[('powerboard','U5')]=('TPS74518PQWDRVRQ1','prism_integrated:TPS745_DRV_FIXED')
REPLACEMENTS[('powerboard','U1')]=('STM32G031F6P6',None)
REPLACEMENTS[('powerboard','U3')]=('BQ29700DSER',None)
for r in ('U5','U7'): REPLACEMENTS[('mainboard',r)]=('TPS74618PQWDRVRQ1','prism_integrated:TPS746_DRV_FIXED')
VALUE_FIX={('mainboard',r):'10k 0.1%' for r in ('R1','R2','R3','R4')}
VALUE_FIX[('powerboard','R9')]='620 1%'
VALUE_FIX[('powerboard','C1')]='8.2uF'
VALUE_FIX[('powerboard','L1')]='XAL4020-102MEC'
for r in ('L5','L6','L7','L8'): VALUE_FIX[('powerboard',r)]='XFL4020-471MEC'
REMOVE={'mainboard':{'IC3','J2','R7','R8'},'powerboard':{'J1'}}

def add_library(lib_id, definition):
    LIBS[lib_id]=deepcopy(definition)
    return LIBS[lib_id]

def import_standard(lib_id):
    if lib_id in LIBS: return LIBS[lib_id]
    namespace,name=lib_id.split(':',1)
    lib=read(KICAD/'symbols'/f'{namespace}.kicad_sym')
    byname={s[1]:s for s in children(lib,'symbol')}
    def expand(n):
        s=deepcopy(byname[n])
        ext=child(s,'extends')
        if ext:
            base=expand(ext[1]); base[1]=n
            for k in children(s,'property'): setprop(base,k[1],k[2])
            for inner in children(base,'symbol'): inner[1]=n+inner[1][inner[1].rfind('_',0,inner[1].rfind('_')):]
            return base
        return s
    symbol=expand(name); symbol[1]=lib_id
    return add_library(lib_id,symbol)

# Load the retained connector definition even though its original instances are
# removed. Prefer the fully wired mainboard's cached symbol for provenance.
connector_source=read(CAD/'prism_mainboard/prism_mainboard_usb_c_rotary_encoders.kicad_sch')
for definition in children(child(connector_source,'lib_symbols'),'symbol'):
    add_library(definition[1],definition)

def block_symbol(name,pins,fp='',datasheet=''):
    # pins: number, name, electrical type; uniform endpoint spacing.
    s=[Atom('symbol'),f'prism_integrated:{name}',a('pin_names',[Atom('offset'),Atom('1')]),a('exclude_from_sim','no'),a('in_bom','yes'),a('on_board','yes'),
       property_('Reference','U'),property_('Value',name),property_('Footprint',fp,hide=True),property_('Datasheet',datasheet,hide=True)]
    # Use a plain block with half the pins on each side.
    halfway=math.ceil(len(pins)/2); height=max(5.08,(halfway+1)*2.54)
    body=[Atom('symbol'),name+'_0_1',[Atom('rectangle'),a('start',-12.7,height/2),a('end',12.7,-height/2),[Atom('stroke'),a('width',.254),a('type','default')],[Atom('fill'),a('type','background')]]]
    unit=[Atom('symbol'),name+'_1_1']
    for i,(number,pname,typ) in enumerate(pins):
        left=i<halfway; row=i if left else i-halfway; y=height/2-2.54*(row+1)
        unit.append([Atom('pin'),Atom(typ),Atom('line'),a('at',-15.24 if left else 15.24,y,0 if left else 180),a('length',2.54),
                     [Atom('name'),pname,effects(.8)],[Atom('number'),str(number),effects(.8)]])
    s.extend([body,unit,a('embedded_fonts','no')])
    # Correct the pin_names expression, whose offset is a subexpression.
    child(s,'pin_names')[:]=[Atom('pin_names'),a('offset',1)]
    return add_library(s[1],s)

def pins_of(definition,unit=1):
    pins=[]
    for s in children(definition,'symbol'):
        m=re.search(r'_(\d+)_(\d+)$',s[1])
        if m and int(m[1]) in (0,unit): pins.extend(children(s,'pin'))
    return pins

def pin_position(inst,pin):
    at=child(inst,'at'); sx,sy,ang=map(float,at[1:4]); px,py,pa=map(float,child(pin,'at')[1:4])
    mirror=child(inst,'mirror')
    if mirror:
        if mirror[1]=='x': py=-py; pa=-pa
        if mirror[1]=='y': px=-px; pa=180-pa
    t=math.radians(ang)
    x=sx+px*math.cos(t)-py*math.sin(t); y=sy-px*math.sin(t)-py*math.cos(t)
    # Vector away from the body; convert library coordinates to drawing coordinates.
    t2=math.radians(pa+ang)
    vx=-math.cos(t2); vy=math.sin(t2)
    return round(x,4),round(y,4),vx,vy

def connect(inst,definition,nets,page,nc_pins=()):
    for pin in pins_of(definition,int(child(inst,'unit')[1])):
        number=child(pin,'number')[1]
        if not any(p[1]==number for p in children(inst,'pin')):
            inst.append([Atom('pin'),number,[Atom('uuid'),uid('pin/'+child(inst,'uuid')[1]+'/'+number)]])
        x,y,vx,vy=pin_position(inst,pin)
        net=nets.get(number)
        if net:
            ex,ey=round(x+vx*2.54,4),round(y+vy*2.54,4)
            page.append([Atom('wire'),[Atom('pts'),a('xy',x,y),a('xy',ex,ey)],[Atom('stroke'),a('width',0),a('type','default')],[Atom('uuid'),str(uuid.uuid4())]])
            angle=180 if vx<-.5 else 0 if vx>.5 else 90 if vy<0 else 270
            page.append(label(net,ex,ey,angle))
        elif pin[1]=='no_connect' or number in nc_pins:
            page.append([Atom('no_connect'),a('at',x,y),[Atom('uuid'),str(uuid.uuid4())]])

def new_page(suffix,title,paper='A3'):
    sheet_uid=uid('sheet/'+suffix)
    page=[Atom('kicad_sch'),a('version',20260306),[Atom('generator'),'eeschema'],[Atom('generator_version'),'10.0'],[Atom('uuid'),uid('file/'+suffix)],
          [Atom('paper'),paper],[Atom('title_block'),[Atom('title'),title],[Atom('date'),'2026-10-02'],[Atom('rev'),'v0.03 PROTOTYPE'],[Atom('company'),'Stark Interests'],[Atom('comment'),Atom('1'),'PROPOSED PARTS - PENDING APPROVAL; NOT FOR FABRICATION']], [Atom('lib_symbols')]]
    info={'suffix':suffix,'title':title,'uuid':sheet_uid,'page':page,'file':f'{NAME}_{suffix}.kicad_sch'}
    SHEETS.append(info)
    return info

def new_part(info,ref,value,lib_id,nets,x,y,fp=None,datasheet='',approval='PENDING',notes='',mpn=None):
    if value=='MMBT3904':
        value='MMBT3904-7-F'
        datasheet='${KIPRJMOD}/datasheets/diodes_mmbt3904_transistor_datasheet.pdf'
    definition=LIBS.get(lib_id) or import_standard(lib_id)
    instance_uid=uid('part/'+ref)
    footprint=fp or prop(definition,'Footprint')
    instance=[Atom('symbol'),[Atom('lib_id'),lib_id],a('at',x,y,0),a('unit',1),a('exclude_from_sim','no'),a('in_bom','yes'),a('on_board','yes'),a('dnp','no'),[Atom('uuid'),instance_uid],
              property_('Reference',ref,x,y-6),property_('Value',value,x,y+6),property_('Footprint',footprint,x,y,True),property_('Datasheet',datasheet or prop(definition,'Datasheet'),x,y,True),property_('Approval',approval,x,y,True),
              [Atom('instances'),[Atom('project'),NAME,[Atom('path'),f'/{UID}/{info["uuid"]}',[Atom('reference'),ref],a('unit',1)]]]]
    if mpn: instance.append(property_('ManufacturerPartNumber',mpn,x,y,True))
    info['page'].append(instance)
    # NC is explicit for deliberately unused pins on newly designed support ICs.
    connect(instance,definition,nets,info['page'],{child(p,'number')[1] for p in pins_of(definition) if child(p,'number')[1] not in nets})
    PARTS[ref]={'value':value,'fp':footprint,'lib_id':lib_id,'nets':nets,'uuid':instance_uid,'sheet_uuid':info['uuid'],'sheet_file':info['file'],'approval':approval,'notes':notes,'mpn':mpn or value}
    return instance

def passive(info,ref,value,n1,n2,x,y,kind='R',fp=None,notes=''):
    fp=fp or ('Resistor_SMD:R_0805_2012Metric' if kind=='R' else 'Capacitor_SMD:C_0805_2012Metric')
    return new_part(info,ref,value,'Device:'+kind,{'1':n1,'2':n2},x,y,fp=fp,notes=notes)

# The fixed TPS745 has NC at pin 2, not an adjustment pin.
block_symbol('TPS745_DRV_FIXED',[('1','OUT','power_out'),('2','NC','no_connect'),('3','GND','power_in'),('4','EN','input'),('5','PG','open_collector'),('6','IN','power_in'),('7','EP','power_in')],
             'Package_SON:WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm','${KIPRJMOD}/../../../Datasheets/PowerDevices/ti_tps745_q1_ldo_regulator_datasheet.pdf')
block_symbol('TPS746_DRV_FIXED',[('1','OUT','power_out'),('2','NC','no_connect'),('3','GND','power_in'),('4','EN','input'),('5','PG','open_collector'),('6','IN','power_in'),('7','EP','power_in')],
             'Package_SON:WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm','${KIPRJMOD}/datasheets/ti_tps746_q1_ldo_regulator_datasheet.pdf')
block_symbol('TUSB320LAI',[('1','CC1','bidirectional'),('2','CC2','bidirectional'),('3','PORT','input'),('4','VBUS_DET','input'),('5','ADDR','input'),('6','OUT3','open_collector'),('7','OUT1','open_collector'),('8','OUT2','open_collector'),('9','ID','open_collector'),('10','GND','power_in'),('11','EN_N','input'),('12','VDD','power_in')],
             'Package_DFN_QFN:Texas_X2QFN-12_1.6x1.6mm_P0.4mm','${KIPRJMOD}/datasheets/ti_tusb320lai_cc_controller_datasheet.pdf')
block_symbol('SN74LVC2G125_DCU',[('1','1OE_N','input'),('2','1A','input'),('3','2Y','tri_state'),('4','GND','power_in'),('5','2A','input'),('6','1Y','tri_state'),('7','2OE_N','input'),('8','VCC','power_in')],
             'Package_SO:VSSOP-8_2.3x2mm_P0.5mm','${KIPRJMOD}/datasheets/ti_sn74lvc2g125_buffer_datasheet.pdf')
for pin in pins_of(LIBS['prism_integrated:SN74LVC2G125_DCU']):
    if child(pin,'number')[1]=='4': child(pin,'at')[:]=a('at',0,-12.7,90)
    if child(pin,'number')[1]=='8': child(pin,'at')[:]=a('at',0,12.7,270)
block_symbol('TPS22965_DSG',[('1','VIN','power_in'),('2','VIN','power_in'),('3','ON','input'),('4','VBIAS','power_in'),('5','GND','power_in'),('6','CT','passive'),('7','VOUT','passive'),('8','VOUT','power_out'),('9','EP','power_in')],
             'Package_SON:Texas_DSG0008A_WSON-8-1EP_2x2mm_P0.5mm_EP0.9x1.6mm','${KIPRJMOD}/datasheets/ti_tps22965_load_switch_datasheet.pdf')

# Reconstruct source sheet connectivity from KiCad's netlist, so renumbering
# cannot accidentally merge same-named local nets from the two projects.
for board in ('mainboard','powerboard'):
    folder=CAD/f'prism_{board}'
    for source in sorted(folder.glob('*.kicad_sch')):
        original=read(source)
        instances=[s for s in children(original,'symbol') if prop(s,'Reference') in INV[board]['comps'] and prop(s,'Reference') not in REMOVE[board]]
        if not instances: continue
        suffix=('main_' if board=='mainboard' else 'power_')+source.stem.replace(f'prism_{board}_','')
        suffix=suffix.replace('usb3320_microsd','microsd').replace('usb_c_rotary_encoders','rotary_encoders')
        info=new_page(suffix,suffix.replace('_',' ').upper(),paper=child(original,'paper')[1])
        definitions={s[1]:s for s in children(child(original,'lib_symbols'),'symbol')}
        old_root=read(folder/f'prism_{board}.kicad_sch')
        source_sheet=next(s for s in children(old_root,'sheet') if prop(s,'Sheetfile')==source.name)
        info['uuid']=child(source_sheet,'uuid')[1]
        # UUID of the sheet instance is preserved, enabling exact provenance.
        for instance in instances:
            old_ref=prop(instance,'Reference'); ref=source_ref(board,old_ref)
            c=INV[board]['comps'][old_ref]
            lib_id=child(instance,'lib_id')[1]
            definition=add_library(lib_id,definitions[lib_id]) if lib_id not in LIBS else LIBS[lib_id]
            replacement=REPLACEMENTS.get((board,old_ref))
            nets={p:OVERRIDES.get((board,old_ref,p),canonical(board,v['net'])) for p,v in c['pins'].items()}
            value=VALUE_FIX.get((board,old_ref),c['value'])
            footprint=c['fp']
            approval='SOURCE RETAINED'
            if replacement:
                value,replacement_lib=replacement; approval='PENDING REPLACEMENT'
                if replacement_lib:
                    lib_id=replacement_lib; definition=LIBS[lib_id]; footprint=prop(definition,'Footprint')
                    # Preserve existing input/output rail purpose, not old pin numbering.
                    output=canonical(board,c['pins']['2']['net'])
                    if board=='powerboard': output='+1V8_AON'
                    vin='SYS_BAT' if board=='powerboard' else '+3V3_TARGET'
                    nets={'1':output,'3':'GND','4':vin,'6':vin,'7':'GND'}
                    child(instance,'unit')[1]=Atom('1')
            if old_ref in ('R5','R6') and board=='mainboard': footprint='Resistor_SMD:R_0805_2012Metric'
            if old_ref=='L1' and board=='powerboard':
                footprint='Inductor_SMD:L_Coilcraft_XAL4020-XXX'; approval='PENDING REPLACEMENT'
            if old_ref in ('L5','L6','L7','L8') and board=='powerboard':
                footprint='Inductor_SMD:L_Coilcraft_XFL4020-XXX'; approval='PENDING SELECTION'
            if old_ref in ('R1','R2','R3','R4') and board=='mainboard': approval='PENDING VALUE SELECTION'
            if (board,old_ref) in VALUE_FIX: approval='PENDING VALUE SELECTION'
            if footprint and ':' not in footprint: footprint='prism_integrated:'+footprint
            # Repair incomplete PMIC symbol: connect the thermal pad explicitly.
            if board=='powerboard' and old_ref=='IC2':
                if not any(child(p,'number')[1]=='27' for p in pins_of(definition)):
                    unit=children(definition,'symbol')[-1]
                    unit.append([Atom('pin'),Atom('power_in'),Atom('line'),a('at',0,-53.34,90),a('length',2.54),[Atom('name'),'EP',effects(.8)],[Atom('number'),'27',effects(.8)]])
                nets['27']='GND'
                setprop(instance,'SourceSymbolId',child(instance,'lib_id')[1])
                setprop(definition,'Value','LP87564WRNFTQ1')
            # Ground pins are power inputs, not competing power outputs.
            for node in walk(definition):
                if node and node[0]=='pin' and len(node)>3:
                    pn=child(node,'name')
                    if pn and 'GND' in pn[1] and node[1]=='power_out': node[1]=Atom('power_in')
            if board=='powerboard' and old_ref=='U4':
                for p in pins_of(definition):
                    if child(p,'number')[1]=='5': p[1]=Atom('open_collector')
                    elif child(p,'number')[1] in ('1','9'): p[1]=Atom('power_in')
                    elif child(p,'number')[1]=='2': p[1]=Atom('input')
            if board=='mainboard' and old_ref=='U2':
                for p in pins_of(definition,0)+sum([pins_of(definition,u) for u in (1,2,3)],[]):
                    pn=child(p,'number')[1]
                    if pn in [g[0] for g in RF_INTERNAL_GROUPS]+['C25']: p[1]=Atom('power_out')
                    elif pn=='W31': p[1]=Atom('power_in')
                    elif pn=='R33':
                        child(p,'name')[1]='ENABLE_IQSEL2'; p[1]=Atom('bidirectional')
            if board=='mainboard' and old_ref=='U1':
                for p in pins_of(definition,0)+sum([pins_of(definition,u) for u in (1,2,3,4,5)],[]):
                    if child(p,'name')[1] in ('DXP_0','DXN_0'): p[1]=Atom('passive')
            instance=deepcopy(instance)
            child(instance,'lib_id')[1]=lib_id
            setprop(instance,'Reference',ref); setprop(instance,'Value',value); setprop(instance,'Footprint',footprint)
            if replacement and replacement_lib:
                setprop(instance,'Datasheet',prop(definition,'Datasheet'))
            setprop(instance,'Approval',approval); setprop(instance,'SourceReference',f'{board}:{old_ref}')
            instance[:]=[x for x in instance if not (isinstance(x,list) and x[0] in ('instances','pin'))]
            instance.append([Atom('instances'),[Atom('project'),NAME,[Atom('path'),f'/{UID}/{info["uuid"]}',[Atom('reference'),ref],a('unit',child(instance,'unit')[1])]]])
            info['page'].append(instance)
            nc=set()
            if board=='mainboard' and old_ref=='U1':
                nc={p for (b,r,p),n in OVERRIDES.items() if b==board and r==old_ref and n is None}
            if board=='powerboard' and old_ref=='U2': nc={'2','3','12','24'}
            connect(instance,definition,nets,info['page'],nc)
            if ref not in PARTS:
                PARTS[ref]={'value':value,'fp':footprint,'lib_id':lib_id,'nets':nets,'uuid':child(instance,'uuid')[1],'sheet_uuid':info['uuid'],'sheet_file':info['file'],'source_board':board,'source_reference':old_ref,'approval':approval,'notes':'','mpn':value}
            else: PARTS[ref]['nets'].update(nets)
        info['page'].append(text_('INTEGRATION REVIEW: proposed replacements require BOM approval.',145,190,1))

# Shared Type-C connector, charge input gate and current advertisement sensing.
usb=new_page('usb_c_power_input','USB-C INPUT AND POWER CONTROL')
new_part(usb,'J201','UJ32-21-C-H-G-HMT-LT-P24-TR','SamacSys:UJ32-21-C-H-G-HMT-LT-P24-TR',
         {**{p:'GND' for p in ('A1','A12','B1','B12','MH1','MH2','MH3','MH4')},**{p:'USB_VBUS_RAW' for p in ('A4','A9','B4','B9')},'A6':'USB_DP','B6':'USB_DP','A7':'USB_DM','B7':'USB_DM','A5':'USB_CC1','B5':'USB_CC2'},
         60,90,fp='prism_integrated:UJ3221CHGHMTLTP24TR',datasheet='${KIPRJMOD}/datasheets/samesky_uj32_21_c_h_g_hmt_lt_p24_tr_usb_c_datasheet.pdf',approval='SOURCE CONSOLIDATED',notes='Retain one existing connector; parallel both USB 2.0 orientations. No SuperSpeed routing.')
new_part(usb,'U205','TUSB320LAIRWBR','prism_integrated:TUSB320LAI',{'1':'USB_CC1','2':'USB_CC2','3':'GND','4':'USB_VBUS_DET','7':'CC_CURRENT_3V3_1','8':'CC_CURRENT_3V3_2','10':'GND','11':'GND','12':'USB_3V3'},170,85,notes='UFP GPIO mode; ADDR open; integrated Rd. Do not fit external 5.1k Rd in parallel.')
passive(usb,'R201','900k 1%','USB_VBUS_RAW','USB_VBUS_DET',120,150)
for ref,net,x in [('R202','CC_CURRENT_3V3_1',170),('R203','CC_CURRENT_3V3_2',220)]: passive(usb,ref,'10k','USB_3V3',net,x,150)
passive(usb,'C201','100nF','USB_3V3','GND',270,150,kind='C')
new_part(usb,'U206','TPD2EUSB30DRTR','Power_Protection:TPD2EUSB30',{'1':'USB_DP','2':'USB_DM','3':'GND'},60,180,fp='Package_TO_SOT_SMD:Texas_DRT-3',datasheet='${KIPRJMOD}/datasheets/ti_tpd2eusb30_usb_esd_datasheet.pdf')
new_part(usb,'U207','TPS22965DSGR','prism_integrated:TPS22965_DSG',{'1':'USB_VBUS_RAW','2':'USB_VBUS_RAW','3':'USB_CHARGER_ALLOWED','4':'USB_VBUS_RAW','5':'GND','6':'USB_SLEW_CT','7':'USB_VBUS_CHARGER','8':'USB_VBUS_CHARGER','9':'GND'},300,80,notes='Charger enabled only when CC advertises 1.5 A or 3 A. Default-current hosts power the bridge only. QOD is at charger input, not SYS.')
passive(usb,'C202','2.2nF','USB_SLEW_CT','GND',320,150,kind='C')
passive(usb,'C203','1uF','USB_VBUS_RAW','GND',365,150,kind='C')
new_part(usb,'Q204','MMBT3904','Transistor_BJT:MMBT3904',{'1':'PWREN_BASE','2':'GND','3':'USB_ENUMERATED'},300,200,fp='Package_TO_SOT_SMD:SOT-23')
passive(usb,'R204','10k','USB_PWREN_N','PWREN_BASE',240,200)
passive(usb,'R205','10k','USB_3V3','USB_ENUMERATED',350,200)
new_part(usb,'Q205','MMBT3904','Transistor_BJT:MMBT3904',{'1':'CC_DEFAULT_BASE','2':'GND','3':'USB_CHARGER_ALLOWED'},300,235,fp='Package_TO_SOT_SMD:SOT-23')
passive(usb,'R228','10k','CC_CURRENT_3V3_1','CC_DEFAULT_BASE',240,235)
passive(usb,'R229','10k','USB_3V3','USB_CHARGER_ALLOWED',350,235)
usb['page'].append(text_('5 V sink only. Charging requires Type-C 1.5 A or 3 A advertisement.\nDefault-current USB hosts power the debug bridge; the system uses its battery.\nThe BQ25895 ILIM pin cannot enforce a limit below 500 mA.\nUSB Power Delivery and USB host mode are not implemented.',205,252,1.1))

# FT2232HL bridge and a programmed 16-bit Microwire EEPROM.
bridge=new_page('ft2232h_uart_jtag','DUAL USB BRIDGE JTAG CHANNEL A AND UART CHANNEL B')
ft=import_standard('Interface_USB:FT2232HL')
fnets={p:'GND' for p in ('1','5','10','11','15','25','35','47','51','13')}
fnets.update({p:'USB_3V3' for p in ('20','31','42','56','50')})
fnets.update({p:'FT_1V8' for p in ('12','37','64')})
fnets.update({'2':'FT_XTAL_IN','3':'FT_XTAL_OUT','4':'FT_PHY_3V3','6':'FT_REF','7':'USB_DM','8':'USB_DP','9':'FT_PLL_3V3',
             '14':'USB_3V3','49':'FT_1V8','16':'FT_TCK','17':'FT_TDI','18':'FT_TDO','19':'FT_TMS','38':'FT_UART_TX','39':'FT_UART_RX',
             '59':'USB_3V3','60':'USB_PWREN_N','61':'FT_EEDATA','62':'FT_EECLK','63':'FT_EECS'})
new_part(bridge,'U201','FT2232HL','Interface_USB:FT2232HL',fnets,90,95,fp='Package_QFP:LQFP-64_10x10mm_P0.5mm',datasheet='${KIPRJMOD}/datasheets/ftdi_ft2232h_dual_usb_uart_jtag_datasheet.pdf',notes='Channel A MPSSE JTAG; channel B UART. Host software configures MPSSE. No ULPI data interface.')
for p in pins_of(LIBS['Interface_USB:FT2232HL']):
    if child(p,'number')[1]=='59':
        child(p,'name')[1]='BCBUS7/PWRSAV'; p[1]=Atom('input')
new_part(bridge,'U202','AP2112K-3.3TRG1','Regulator_Linear:AP2112K-3.3',{'1':'USB_VBUS_RAW','2':'GND','3':'USB_VBUS_RAW','5':'USB_3V3'},215,42,fp='Package_TO_SOT_SMD:SOT-23-5',datasheet='${KIPRJMOD}/datasheets/diodes_ap2112_ldo_datasheet.pdf')
new_part(bridge,'Y201','ABM8-12.000MHZ-B2-T','Device:Crystal_GND24',{'1':'FT_XTAL_IN','2':'GND','3':'FT_XTAL_OUT','4':'GND'},215,95,fp='Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm',notes='18 pF load crystal; 27 pF capacitors assume ~4.5 pF board/pin stray capacitance.')
passive(bridge,'C204','27pF C0G','FT_XTAL_IN','GND',175,132,kind='C')
passive(bridge,'C205','27pF C0G','FT_XTAL_OUT','GND',240,132,kind='C')
passive(bridge,'R206','12k 1%','FT_REF','GND',300,132)
passive(bridge,'C206','3.3uF','FT_1V8','GND',350,132,kind='C')
new_part(bridge,'U209','93LC46BT-I/SN','Memory_EEPROM:93LCxxB',{'1':'FT_EECS','2':'FT_EECLK','3':'FT_EEDATA','4':'FT_EEDO','5':'GND','8':'USB_3V3'},310,210,fp='Package_SO:SOIC-8_3.9x4.9mm_P1.27mm',notes='Program 16-bit EEPROM: 500 mA bus descriptor, channel B VCP, unique serial; no copied Digilent identity.')
passive(bridge,'R207','1k','FT_EEDATA','FT_EEDO',230,190)
passive(bridge,'R208','10k','FT_EECS','GND',230,225)
passive(bridge,'R209','10k','USB_3V3','FT_EEDATA',165,225)
passive(bridge,'C207','100nF','USB_3V3','GND',370,225,kind='C')
bridge['page'].append(text_('FTDI core is bus powered; target may be battery powered.\nFT2232H has 3.3 V I/O; target isolation prevents driving an unpowered SoC.\nVivado cable support requires a separately validated host driver/configuration.',190,267,1.1))

# Per-pin bypassing and separate PHY/PLL filtered supplies.
bypass=new_page('usb_bridge_decoupling','USB BRIDGE SUPPLY FILTERING AND DECOUPLING')
new_part(bypass,'FB201','BLM18SG121TN1D','Device:FerriteBead',{'1':'USB_3V3','2':'FT_PHY_3V3'},65,40,fp='Inductor_SMD:L_0603_1608Metric')
new_part(bypass,'FB202','BLM18SG121TN1D','Device:FerriteBead',{'1':'USB_3V3','2':'FT_PLL_3V3'},205,40,fp='Inductor_SMD:L_0603_1608Metric')
cap_specs=[('C208','1uF','USB_3V3'),('C209','1uF','USB_VBUS_RAW'),('C210','4.7uF','FT_PHY_3V3'),('C211','100nF','FT_PHY_3V3'),
           ('C212','4.7uF','FT_PLL_3V3'),('C213','100nF','FT_PLL_3V3'),('C214','100nF','USB_3V3'),('C215','100nF','USB_3V3'),
           ('C216','100nF','USB_3V3'),('C217','100nF','USB_3V3'),('C218','100nF','USB_3V3'),('C219','100nF','FT_1V8'),
           ('C220','100nF','FT_1V8'),('C221','100nF','FT_1V8')]
for i,(ref,value,net) in enumerate(cap_specs): passive(bypass,ref,value,net,'GND',45+(i%6)*65,85+(i//6)*65,kind='C')
bypass['page'].append(text_('Place a dedicated 100 nF capacitor at each FTDI supply pin.\nVREGOUT must be routed to all three VCORE pins; it is not connected internally.\nPort-side capacitance is separate from switched charger bulk capacitance.',190,265,1.27))

isol=new_page('debug_isolation','POWER ISOLATION FOR UART AND ZYNQ JTAG')
for ref,pair,x in [('U203',('FT_TCK','FT_TDI','TCK_SER','TDI_SER'),65),('U204',('FT_TMS','FT_UART_TX','TMS_SER','UART_RX_SER'),185),('U208',('JTAG_TDO','SOC_UART_TX','FT_TDO','FT_UART_RX'),305)]:
    n={'1':'DEBUG_OE_N','2':pair[0],'3':pair[3],'4':'GND','5':pair[1],'6':pair[2],'7':'DEBUG_OE_N','8':'+3V3_TARGET'}
    new_part(isol,ref,'SN74LVC2G125DCUR','prism_integrated:SN74LVC2G125_DCU',n,x,45,notes='Ioff partial-power-down isolation; enable only with target PGOOD and USB enumerated.')
for i,(net1,net2) in enumerate([('TCK_SER','JTAG_TCK'),('TDI_SER','JTAG_TDI'),('TMS_SER','JTAG_TMS'),('UART_RX_SER','SOC_UART_RX')]): passive(isol,f'R{210+i}','33',net1,net2,45+i*90,105)
for i in range(3): passive(isol,f'C{222+i}','100nF','+3V3_TARGET','GND',65+i*120,155,kind='C')
new_part(isol,'Q201','MMBT3904','Transistor_BJT:MMBT3904',{'1':'OE_USB_BASE','2':'OE_MID','3':'DEBUG_OE_N'},65,220,fp='Package_TO_SOT_SMD:SOT-23')
new_part(isol,'Q202','MMBT3904','Transistor_BJT:MMBT3904',{'1':'OE_PG_BASE','2':'GND','3':'OE_MID'},185,220,fp='Package_TO_SOT_SMD:SOT-23')
for ref,val,n1,n2,x,y in [('R214','10k','+3V3_TARGET','DEBUG_OE_N',370,155),('R215','10k','USB_ENUMERATED','OE_USB_BASE',45,260),('R216','10k','PMIC_PGOOD','OE_PG_BASE',170,260),('R217','100k','OE_USB_BASE','GND',275,220),('R218','100k','OE_PG_BASE','GND',350,220)]: passive(isol,ref,val,n1,n2,x,y)

ctl=new_page('power_startup_control','POWER STARTUP AND TYPE-C CURRENT LIMIT CONTROL')
new_part(ctl,'U210','SN74LVC2G125DCUR','prism_integrated:SN74LVC2G125_DCU',{'1':'GND','2':'CC_CURRENT_3V3_1','3':'CC_CURRENT_1V8_2','4':'GND','5':'CC_CURRENT_3V3_2','6':'CC_CURRENT_1V8_1','7':'GND','8':'+1V8_AON'},65,45,notes='Translate CC status to 1.8 V; Ioff prevents back-powering an unpowered controller.')
new_part(ctl,'Q203','MMBT3904','Transistor_BJT:MMBT3904',{'1':'ILIM_BASE','2':'GND','3':'ILIM_HIGH_SINK'},185,45,fp='Package_TO_SOT_SMD:SOT-23',notes='Switched charger ILIM shunt; default off, raise only for verified 3 A Type-C source.')
passive(ctl,'R219','10k','USB_HIGH_CURRENT_EN','ILIM_BASE',300,40)
passive(ctl,'R220','100k','ILIM_BASE','GND',365,40)
ilim_net=PARTS['R109']['nets']['1']
passive(ctl,'R221','200 1%',ilim_net,'ILIM_HIGH_SINK',185,105,notes='620 || 200 = 151.2 ohm; nominal ~2.35 A, worst KILIM/resistor upper bound ~2.61 A. Reserve bridge current within 3 A advertisement.')
for i,(net,val) in enumerate([('PMIC_EN1','100k'),('PMIC_EN2','100k'),('PMIC_EN3','100k')]): passive(ctl,f'R{222+i}',val,net,'GND',45+i*95,165)
for i,net in enumerate(['PMIC_RESET_N','MCU_RESET_N','PMIC_PGOOD']): passive(ctl,f'R{225+i}','10k','+1V8_AON',net,45+i*95,220)
passive(ctl,'C225','100nF','MCU_RESET_N','GND',350,220,kind='C')
passive(ctl,'C226','100nF','+1V8_AON','GND',65,105,kind='C')
# This status is already pulled up; route the gauge alarm to the controller.
PARTS['U101']['nets']['14']='GAUGE_ALERT_N'
for info in SHEETS:
    for inst in children(info['page'],'symbol'):
        if prop(inst,'Reference')=='U101':
            # Change label generated from the former candidate GPIO assignment.
            for node in children(info['page'],'global_label'):
                if node[1]=='MCU_GAUGE_ALERT': node[1]='GAUGE_ALERT_N'
ctl['page'].append(text_('Firmware is required before the PMIC enables are asserted.\nHold EN1/2/3 low; validate I2C identity; configure rail voltage/current/ramp settings;\nread back configuration; sequence 1.0 V core, 1.8 V auxiliary, then 1.5 V / 3.3 V I/O.\nOnly enable the 200 ohm ILIM shunt for a verified 5 V / 3 A source.',190,270,1.1))

support=new_page('soc_ddr_support','ZYNQ RESET / DDR CALIBRATION AND SERVICE CONNECTORS')
for i,net in enumerate(['SOC_INIT_N','SOC_SRST_N','SOC_PROGRAM_N','SOC_DONE']): passive(support,f'R{301+i}','4.7k','+3V3_TARGET',net,45+i*90,40)
passive(support,'R305','10k','+1V8_AON','SOC_POR_N',45,100)
# A PGOOD-to-POR connection alone does not enforce AMD's minimum POR hold time.
# POR is therefore a controller GPIO via fail-safe open-drain transistor, and
# defaults low until the required hold time has elapsed.
new_part(support,'Q301','MMBT3904','Transistor_BJT:MMBT3904',{'1':'POR_HOLD_BASE','2':'GND','3':'SOC_POR_N'},155,100,fp='Package_TO_SOT_SMD:SOT-23')
passive(support,'R306','10k','+1V8_AON','POR_HOLD_BASE',250,100)
passive(support,'R307','1k','PWR_POR_RELEASE','POR_HOLD_BASE',345,100)
override('powerboard','U1','3','PWR_POR_RELEASE')
# Repair candidate after changing this spare GPIO from the unused EN2 signal.
PARTS['U101']['nets']['3']='PWR_POR_RELEASE'
for info in SHEETS:
    if info['suffix']=='power_stm32g031_controller':
        for node in children(info['page'],'global_label'):
            if node[1]=='PMIC_EN2': node[1]='PWR_POR_RELEASE'
for i in (0,1): passive(support,f'R{308+i}','240 1%',f'DDR_ZQ_{i}','GND',45+i*90,160)
passive(support,'R310','80 1%','+1V5_DDR','DDR_VRN',45,185,notes='DDR DCI calibration for provisional 40 ohm single-ended / 80 ohm differential routing; review with stackup and IBIS.')
passive(support,'R311','80 1%','DDR_VRP','GND',145,185,notes='AMD UG933 PS DDR DCI: VRP low and VRN high, two times termination impedance.')
passive(support,'C301','1uF','LMS_CORE_1V25','GND',260,160,kind='C')
passive(support,'C302','1uF','+1V8_AON','GND',345,160,kind='C')
passive(ctl,'R230','10k','+1V8_AON','CHARGER_CE_N',345,210,notes='Default charge inhibit until the cell profile is configured; BQ25895 requires CE to be driven.')
block_symbol('CELL_CONNECTOR',[('1','CELL+','passive'),('2','CELL-','passive')])
new_part(support,'J101','B2B-PH-K-S(LF)(SN)','prism_integrated:CELL_CONNECTOR',{'1':'CELL_POS','2':'CELL_NEG'},65,220,fp='Connector_JST:JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical',datasheet='${KIPRJMOD}/datasheets/jst_ph_battery_connector_datasheet.pdf',notes='Raw 1S 4.2 V cell only; cell capacity, allowable current and connector rating need approval.')
block_symbol('SWD_SERVICE',[('1','VTREF','passive'),('2','GND','passive'),('3','SWDIO','passive'),('4','SWCLK','passive'),('5','RESET_N','passive'),('6','GND','passive')])
new_part(support,'J102','STM32 SWD 1.8V','prism_integrated:SWD_SERVICE',{'1':'+1V8_AON','2':'GND','3':'MCU_SWDIO','4':'MCU_SWCLK','5':'MCU_RESET_N','6':'GND'},205,220,fp='Connector_PinHeader_2.54mm:PinHeader_2x03_P2.54mm_Vertical')
support['page'].append(text_('Pending release blockers: PS reference oscillator, RF reference and matching networks,\nLMS internal LDO decoupling/enable configuration, clock and boot strap review,\nDDR termination topology and timing, rail load/thermal budgets, and final routing.',200,270,1.1))
rfpower=new_page('lms_internal_ldo_decoupling','LMS INTERNAL LDO OUTPUT DECOUPLING')
for i,group in enumerate(RF_INTERNAL_GROUPS):
    passive(rfpower,f'C{401+i}','1uF','LMS_INT_'+group[0],'GND',40+(i%6)*60,45+(i//6)*40,kind='C',notes='Lime power supply connections application note section 2.2: 1 uF directly at the internal LDO output; keep J5/K6, K2/L5 and D6/F8 externally joined.')
rfpower['page'].append(text_('Internal LDO mode requires the register settings in Lime power supply application note Table 3.\nReview RF and DSP operating conditions, capacitor bias derating and local thermal budget before release.',200,270,1.1))

# Add power flags only where there is a real external supply or converter output.
flags=new_page('power_rail_contract','POWER RAIL CONTRACT - FIRMWARE CONFIGURATION REQUIRED')
for i,net in enumerate(['USB_VBUS_RAW','GND','CELL_POS','CELL_NEG','SYS_BAT','+1V5_DDR','+1V0_CORE','+1V8_SOC','+3V3_TARGET']):
    definition=import_standard('power:PWR_FLAG')
    inst=new_part(flags,f'#FLG{i+1:03}','PWR_FLAG','power:PWR_FLAG',{'1':net},55+(i%5)*75,60+(i//5)*80,approval='SUPPLY DECLARATION')
    inst[:]=[x for x in inst if not (isinstance(x,list) and x[0] in ('in_bom','on_board'))]
    inst.extend([a('in_bom','no'),a('on_board','no')])
    PARTS.pop(f'#FLG{i+1:03}')
flags['page'].append(text_('Buck 0: 1.50 V DDR. Buck 1: 1.00 V core / BRAM / PS core.\nBuck 2: 1.80 V SoC auxiliary. Buck 3: 3.30 V target I/O and RF LDO inputs.\nLP87564W OTP is 1.10 / 0.85 / 0.85 / 1.10 V, not these values.\nHardware pulls every enable low; MCU firmware must configure and verify before enable.\nCurrent-limit and slew settings remain subject to a complete load / capacitance budget.',200,220,1.27))

from revision003 import apply as apply_revision003
apply_revision003(globals())

# Place symbols on the 50 mil connection grid. Leave room outside every pin for
# the global net labels and put passive fields beside, rather than over, labels.
for info in SHEETS:
    if info['suffix']=='power_rail_contract': continue
    page=info['page']; instances=children(page,'symbol')
    page[:]=[n for n in page if not (isinstance(n,list) and n[0] in ('wire','global_label','no_connect'))]
    wide_page=len(instances)>40
    row_limit=550 if wide_page else 405
    row_x,row_y,row_height=25.4,25.4,0
    placements=[]
    for inst in sorted(instances,key=lambda s: -len(pins_of(LIBS[child(s,'lib_id')[1]],int(child(s,'unit')[1])))):
        definition=LIBS[child(inst,'lib_id')[1]]
        pin_list=pins_of(definition,int(child(inst,'unit')[1]))
        xs=[float(child(p,'at')[1]) for p in pin_list]; ys=[-float(child(p,'at')[2]) for p in pin_list]
        xmin,xmax=min(xs or [0]),max(xs or [0]); ymin,ymax=min(ys or [0]),max(ys or [0])
        width=max(35.56,xmax-xmin+40.64);height=max(35.56,ymax-ymin+30.48)
        width=math.ceil(width/1.27)*1.27;height=math.ceil(height/1.27)*1.27
        if row_x+width>row_limit: row_x=25.4;row_y+=row_height+8.89;row_height=0
        x=round(round((row_x-xmin+17.78)/1.27)*1.27,4);y=round(round((row_y-ymin+15.24)/1.27)*1.27,4)
        if child(inst,'mirror'): inst.remove(child(inst,'mirror'))
        child(inst,'at')[:]=a('at',x,y,0)
        ref=prop(inst,'Reference'); passive_symbol=len(pin_list)<=2 and ref.startswith(('C','R','L','FB'))
        for key in ('Reference','Value'):
            field=next(p for p in children(inst,'property') if p[1]==key)
            fy=y+(-1.27 if key=='Reference' else 2.54) if passive_symbol else y+ymin-20.32+(0 if key=='Reference' else 3.81)
            fx=x+6.35 if passive_symbol else x
            child(field,'at')[:]=a('at',fx,round(fy,4),0)
            child(field,'effects')[:]=effects(1.0,justify='left' if passive_symbol else None)
        for p in children(inst,'property'):
            if p[1] not in ('Reference','Value'):
                child(p,'at')[:]=a('at',x,y,0)
        c=PARTS.get(ref)
        if c:
            nc={p for (b,r,p),n in OVERRIDES.items() if c.get('source_board')==b and c.get('source_reference')==r and n is None}
            if not c.get('source_board'): nc.update(child(p,'number')[1] for p in pin_list if child(p,'number')[1] not in c['nets'])
            connect(inst,definition,c['nets'],page,nc)
        row_x+=width+5.08;row_height=max(row_height,height)
    # Source sheets with many power capacitors need a larger drawing area.
    content_height=row_y+row_height
    paper='A1' if content_height>370 else 'A2' if wide_page or content_height>240 else 'A3'
    child(page,'paper')[1]=paper
    pw,ph={'A3':(420,297),'A2':(594,420),'A1':(841,594)}[paper]
    for n in children(page,'text'):
        child(n,'at')[1]=Atom(str(pw/2))
        child(n,'at')[2]=Atom(str(ph-40))
    child(child(page,'title_block'),'date')[1]='2026-10-30'

# Synchronize all cached definitions after edits to shared symbols.
for info in SHEETS:
    required={child(s,'lib_id')[1] for s in children(info['page'],'symbol')}
    child(info['page'],'lib_symbols')[:]=[Atom('lib_symbols')]+[deepcopy(LIBS[k]) for k in sorted(required)]
    write(ROOT/info['file'],info['page'])

root=[Atom('kicad_sch'),a('version',20260306),[Atom('generator'),'eeschema'],[Atom('generator_version'),'10.0'],[Atom('uuid'),UID],
      [Atom('paper'),'A3'],[Atom('title_block'),[Atom('title'),'PRISM INTEGRATED MAINBOARD + POWERBOARD'],[Atom('date'),'2026-10-30'],[Atom('rev'),'v0.03 PROTOTYPE'],[Atom('company'),'Stark Interests'],[Atom('comment'),Atom('1'),'ROUTING AND VALIDATION INCOMPLETE']],[Atom('lib_symbols')]]
for i,info in enumerate(SHEETS):
    col=i//12; row=i%12; x=20+col*130; y=25+row*18
    root.append([Atom('sheet'),a('at',x,y),a('size',115,10),a('exclude_from_sim','no'),a('in_bom','yes'),a('on_board','yes'),a('dnp','no'),
                 [Atom('stroke'),a('width',.1524),a('type','solid')],[Atom('fill'),a('color',0,0,0,0)],[Atom('uuid'),info['uuid']],
                 [Atom('property'),'Sheetname',info['title'],a('at',x,y-1,0),effects(1.0,justify='left')],
                 [Atom('property'),'Sheetfile',info['file'],a('at',x,y+11,0),effects(1.0,justify='left')],
                 [Atom('instances'),[Atom('project'),NAME,[Atom('path'),'/'+UID,[Atom('page'),str(i+2)]]]]])
root.append(text_('PRISM integrated approval candidate\nMainboard references retained; powerboard references offset by +100.\nJ201 is the only USB-C connector. New support parts start at 201.\nSee temporary BOM and engineering audit before approving replacements.',210,263,1.27))
root.append([Atom('sheet_instances'),[Atom('path'),'/',[Atom('page'),'1']]])
root.append(a('embedded_fonts','no'))
write(ROOT/(NAME+'.kicad_sch'),root)

# Local symbol tables include all definitions; no personal paths or cached-only
# symbols are needed to open the integrated project.
tables=[Atom('sym_lib_table'),a('version',7)]
for namespace in sorted({k.split(':')[0] for k in LIBS}):
    descriptive={'2026-05-17_20-58-30':'lms7002m','2026-07-07_23-39-17':'max17048','prism_integrated':'support'}
    filename=f'{NAME}_{descriptive.get(namespace,re.sub("[^a-z0-9]+","_",namespace.lower()).strip("_"))}_symbols.kicad_sym'
    library=[Atom('kicad_symbol_lib'),a('version',20241209),[Atom('generator'),'kicad_symbol_editor'],[Atom('generator_version'),'10.0']]
    for k,s in sorted(LIBS.items()):
        if k.split(':')[0]!=namespace: continue
        s=deepcopy(s); s[1]=k.split(':',1)[1]; library.append(s)
    write(ROOT/filename,library)
    tables.append([Atom('lib'),[Atom('name'),namespace],[Atom('type'),'KiCad'],[Atom('uri'),'${KIPRJMOD}/'+filename],[Atom('options'),''],[Atom('descr'),'Project-local reviewed symbols']])
write(ROOT/'sym-lib-table',tables)

project=json.loads((CAD/'prism_mainboard/prism_mainboard.kicad_pro').read_text())
project['meta']['filename']=NAME+'.kicad_pro'
project['schematic']['top_level_sheets']=[{'filename':NAME+'.kicad_sch','name':NAME,'uuid':UID}]
project['sheets']=[[UID,NAME]]+[[s['uuid'],s['title']] for s in SHEETS]
project['board']['design_settings']['drc_exclusions']=[]
project['erc']['erc_exclusions']=[]
project['text_variables']={'DESIGN_STATUS':'ENGINEERING PROTOTYPE - NOT FOR FABRICATION','REVISION':'v0.03 PROTOTYPE'}
(ROOT/(NAME+'.kicad_pro')).write_text(json.dumps(project,indent=2)+'\n')
(ROOT/'verification/prism_integrated_design_data.json').write_text(json.dumps({'root_uuid':UID,'parts':PARTS,'sheets':[{k:v for k,v in s.items() if k!='page'} for s in SHEETS]},indent=2))
with (ROOT/'verification/prism_integrated_connectivity_changes.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(CHANGES[0]));w.writeheader();w.writerows(CHANGES)
print('Created',len(SHEETS)+1,'schematic pages and',len(PARTS),'unique components')
