"""Revision 0.03 circuit additions, called by build_integration before drawing.

This module deliberately does not declare a fabrication release. RF tuning,
power limits and stackup need the verification described in revision_003.md.
"""
from pathlib import Path
from copy import deepcopy
from sexpr import Atom, a, child, children, prop, write, read

def apply(g):
    parts, sheets = g['PARTS'], g['SHEETS']
    new, block, page = g['new_part'], g['block_symbol'], g['new_page']
    setprop = g['setprop']
    def change(ref, pin, net):
        old=parts[ref]['nets'].get(pin)
        parts[ref]['nets'][pin]=net
        c=parts[ref]
        g['CHANGES'].append(dict(source_board=c.get('source_board','v0.02'),source_reference=c.get('source_reference',ref),integrated_reference=ref,pin=pin,source_net=old,candidate_net=net or 'NO_CONNECT'))
        # An earlier source no-connect override must not survive this fix.
        if c.get('source_board'): g['OVERRIDES'][(c['source_board'],c['source_reference'],pin)]=net
    def update(ref,**kw):
        parts[ref].update(kw)
        for s in sheets:
            for inst in children(s['page'],'symbol'):
                if prop(inst,'Reference')==ref:
                    for k,v in kw.items():
                        if k in ['value','fp','mpn','approval']: setprop(inst,{'value':'Value','fp':'Footprint','mpn':'ManufacturerPartNumber','approval':'Approval'}[k],v)
    def passive(s,ref,val,n1,n2,kind='R',mpn=None,fp=None,notes='',dnp=False):
        fp=fp or (('Resistor_SMD:R_' if kind=='R' else 'Capacitor_SMD:C_')+'0402_1005Metric')
        inst=new(s,ref,val,'Device:'+kind,{'1':n1,'2':n2},50,50,fp=fp,mpn=mpn,approval='ENGINEERING SELECTION',notes=notes)
        if dnp: child(inst,'dnp')[1]=Atom('yes');parts[ref]['dnp']=True
        return inst
    def remove(ref):
        old=parts.pop(ref)
        for sh in sheets:
            sh['page'][:]=[x for x in sh['page'] if not (isinstance(x,list) and x[0]=='symbol' and prop(x,'Reference')==ref)]
        return old
    # Use a USB2-only SMT contact row: the recovered 24-contact mixed-hole
    # footprint violated its own annular-ring and hole-spacing constraints.
    old=remove('J201');s=next(x for x in sheets if x['file']==old['sheet_file'])
    usb_pins=['A1','A4','A5','A6','A7','A8','A9','A12','B1','B4','B5','B6','B7','B8','B9','B12','SH']
    block('USB4105_USB2',[(p,p,'passive') for p in usb_pins],'Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal','https://gct.co/connector/usb4105')
    nets={p:n for p,n in old['nets'].items() if p in usb_pins};nets['SH']='GND'
    new(s,'J201','USB4105-GF-A','prism_integrated:USB4105_USB2',nets,50,50,mpn='USB4105-GF-A',approval='ENGINEERING SELECTION',notes='USB2 16-contact SMT receptacle; four plated shield slots. No SuperSpeed contacts. Validate connector-to-case opening with sample.')
    # Temperature sensing must be at the cells, not beside warm board ICs.
    old=remove('TH101');s=next(x for x in sheets if x['file']==old['sheet_file'])
    block('PACK_NTC', [('1','PACK_10K_NTC','passive'),('2','GND','passive'),('MP','MOUNT','passive')],'Connector_JST:JST_GH_SM02B-GHS-TB_1x02-1MP_P1.25mm_Horizontal')
    old['nets']['MP']='GND'
    new(s,'J103','SM02B-GHS-TB(LF)(SN)','prism_integrated:PACK_NTC',old['nets'],50,50,mpn='SM02B-GHS-TB(LF)(SN)',approval='ENGINEERING SELECTION',notes='Remote Semitec 103AT-2 10k NTC bonded electrically insulated to central cell pair. Open harness inhibits charging via TS; verify hot/cold thresholds.')
    # BQ29700 BAT must be bypassed after its 330-ohm input filter resistor.
    # A capacitor across the raw cell terminals does not provide that RC filter.
    change('C106','1',parts['U103']['nets']['5'])
    update('C106',notes='100nF at BQ29700 BAT pin 5 to VSS pin 4, after R111 330ohm; TI BQ297xx typical application.')
    # Processor clock, explicit boot straps and real DDR reference connections.
    s=page('v003_soc_clock_boot','SOC CLOCK, BOOT STRAPS AND SD SUPPORT')
    change('U1','H16','PS_DDR_VREF0');change('U1','P16','PS_DDR_VREF1')
    change('U1','F16','PS_CLK')
    block('SiT1602_2520',[('1','OE','input'),('2','GND','power_in'),('3','OUT','output'),('4','VDD','power_in')], 'prism_integrated:SiT1602_2520','https://www.sitime.com/datasheet/sit1602')
    new(s,'Y501','33.333330MHz 1.8V','prism_integrated:SiT1602_2520',{'1':'+1V8_SOC','2':'GND','3':'PS_CLK_SRC','4':'+1V8_SOC'},50,50,mpn='SiT1602BI-12-18E-33.333330',approval='ENGINEERING SELECTION')
    passive(s,'R501','33','PS_CLK_SRC','PS_CLK',mpn='RC0402FR-0733RL',notes='Source termination starting value; tune with IBIS.')
    passive(s,'C501','100nF','+1V8_SOC','GND','C','GRM155R71C104KA88D')
    # UG585 pin-order table: SD uses MIO5/4/3 = 1/1/0.
    boot={'A21':(2,0),'F17':(3,0),'E19':(4,1),'A20':(5,1),'A19':(6,0),'D18':(7,1),'E18':(8,0)}
    for pin,(mio,high) in boot.items():
        n=f'BOOT_MIO{mio}';change('U1',pin,n)
        passive(s,f'R{502+mio-2}','20k',n,'+1V8_SOC' if high else 'GND',mpn='RC0402FR-0720KL',notes='SD boot; MIO0=1.8 V, MIO1=3.3 V. All pullups use MIO0 supply.')
    for i,net in enumerate(['SD_CMD','SD_D0','SD_D1','SD_D2','SD_D3']):passive(s,f'R{510+i}','47k',net,'+3V3_TARGET',mpn='RC0402FR-0747KL')
    passive(s,'R515','10k','SD_SWITCH','+3V3_TARGET',mpn='RC0402FR-0710KL')
    change('U1','E9','SD_CLK_SRC')
    passive(s,'R516','33','SD_CLK_SRC','SD_CLK',mpn='RC0402FR-0733RL')
    for i,n in enumerate(['PS_DDR_VREF0','PS_DDR_VREF1']):passive(s,f'C{502+i}','100nF',n,'GND','C','GRM155R71C104KA88D')
    # Both encoders acquire GPIOs, pullups and conservative RC debounce.
    ctrl=page('v003_user_controls','ROTARY CONTROL GPIO AND DEBOUNCE')
    for k,(ref,pins) in enumerate([('U3',['D17','E14','A16']),('U8',['E13','A15','F12'])]):
        for idx,sp in enumerate(['A1','B1','D1']):
            n=f'ENC{k+1}_{["A","B","SW"][idx]}';change(ref,sp,n);change('U1',pins[idx],n)
            passive(ctrl,f'R{530+k*3+idx}','10k',n,'+3V3_TARGET',mpn='RC0402FR-0710KL')
            passive(ctrl,f'C{530+k*3+idx}','10nF',n,'GND','C','GRM155R71H103KA88D',notes='100 us nominal RC; debounce further in firmware.')
        for sp in ['C1','E1','MH1','MH2']:change(ref,sp,'GND')
    # DDR fly-by address/command termination; DQ/DQS use controller/DRAM ODT.
    s=page('v003_ddr_termination','DDR3 VTT AND FLY-BY TERMINATION')
    new(s,'U551','TPS51200DRCR','Regulator_Linear:TPS51200DRC',{'1':'PS_DDR_VREF0','2':'+1V5_DDR','3':'+0V75_DDR_VTT','4':'GND','5':'+0V75_DDR_VTT','6':'DDR_VTT_REFOUT','7':'+3V3_TARGET','8':'GND','9':'PMIC_PGOOD','10':'+3V3_TARGET','11':'GND'},50,50,approval='ENGINEERING SELECTION',notes='VOSNS Kelvin sense at termination bank. Do not route DDR timing-critical signals across split power planes.')
    passive(s,'C551','1uF','+3V3_TARGET','GND','C','GRM188R61A105KA61D','Capacitor_SMD:C_0603_1608Metric')
    passive(s,'C552','10uF','+1V5_DDR','GND','C','GRM188R60J106ME47D','Capacitor_SMD:C_0603_1608Metric')
    passive(s,'C553','100nF','DDR_VTT_REFOUT','GND','C','GRM155R71C104KA88D')
    for i in range(3):passive(s,f'C{554+i}','22uF','+0V75_DDR_VTT','GND','C','GRM21BR61A226ME51L','Capacitor_SMD:C_0805_2012Metric',notes='>=20uF aggregate effective capacitance required.')
    terms=[f'A{i}' for i in range(15)]+['BA0','BA1','BA2','CAS','RAS','WE','CS','CKE','ODT']
    for i,n in enumerate(terms):passive(s,f'R{550+i}','40.2',n,'+0V75_DDR_VTT',mpn='RC0402FR-0740R2L',notes='At the end of DDR fly-by chain beyond IC2; 40ohm single ended target.')
    passive(s,'R574','80.6','CKP','CKN',mpn='RC0402FR-0780R6L',notes='End-of-chain clock termination; nominal target 80ohm differential.')
    passive(s,'R575','4.7k','DDR_RESET_N','GND',mpn='RC0402FR-074K7L')
    # Portable display uses the documented 15-pin module harness at 3.3V.
    s=page('v003_display','3.5 INCH CAPACITIVE SPI DISPLAY HARNESS')
    dpins=['VCC','3V3','GND','MISO','MOSI','SCLK','SD_CS','LCD_CS','LCD_DC','LCD_RST','LCD_BL','TP_SDA','TP_SCL','TP_INT','TP_RST']
    block('DISPLAY_GH15',[(str(i+1),n,'passive') for i,n in enumerate(dpins)]+[('MP','MOUNT','passive')],'Connector_JST:JST_GH_SM15B-GHS-TB_1x15-1MP_P1.25mm_Horizontal','https://www.waveshare.com/wiki/3.5inch_Capacitive_Touch_LCD')
    # Use GPIO bitbang SPI/I2C first, avoiding an unverified PS hard-mux claim.
    pinmap={'A11':'DISP_SCLK_SRC','E15':'DISP_MOSI_SRC','A12':'DISP_MISO','F14':'DISP_CS_N','C16':'DISP_DC','G11':'DISP_RESET_N','B11':'DISP_BL','F9':'TOUCH_SDA','A14':'TOUCH_SCL','B9':'TOUCH_IRQ_N','F10':'TOUCH_RESET_N'}
    for pin,n in pinmap.items():change('U1',pin,n)
    new(s,'J801','SM15B-GHS-TB(LF)(SN)','prism_integrated:DISPLAY_GH15',{'1':'+3V3_TARGET','2':'+3V3_TARGET','3':'GND','4':'DISP_MISO','5':'DISP_MOSI','6':'DISP_SCLK','7':'+3V3_TARGET','8':'DISP_CS_N','9':'DISP_DC','10':'DISP_RESET_N','11':'DISP_BL','12':'TOUCH_SDA','13':'TOUCH_SCL','14':'TOUCH_IRQ_N','15':'TOUCH_RESET_N','MP':'GND'},50,50,approval='ENGINEERING SELECTION',notes='Matched straight-through 15-pin GH cable to Waveshare 3.5inch Capacitive Touch LCD. 3.3V-only: VCC and 3V3 both supplied; never add 5V. Display SD slot deselected.')
    for i,n in enumerate(['SCLK','MOSI']):passive(s,f'R{801+i}','33',f'DISP_{n}_SRC',f'DISP_{n}',mpn='RC0402FR-0733RL')
    for i,n in enumerate(['DISP_CS_N','DISP_RESET_N','TOUCH_IRQ_N','TOUCH_RESET_N']):passive(s,f'R{803+i}','10k',n,'+3V3_TARGET',mpn='RC0402FR-0710KL')
    passive(s,'R807','10k','DISP_BL','GND',mpn='RC0402FR-0710KL')
    for i,n in enumerate(['TOUCH_SDA','TOUCH_SCL']):passive(s,f'R{808+i}','4.7k',n,'+3V3_TARGET',mpn='RC0402FR-074K7L',dnp=True,notes='Module already has 4.7k pullups; populate only if needed after harness measurement.')
    passive(s,'C801','10uF','+3V3_TARGET','GND','C','GRM188R60J106ME47D','Capacitor_SMD:C_0603_1608Metric')
    # 2.5 V retains 0.7 V nominal headroom for the 1.8 V RF LDOs.
    # TPS746 can require 0.4 V dropout at 1 A; 2.2 V had no tolerance margin.
    for ref,c in parts.items():
        if c['sheet_file'].endswith('power_lp87564w_buck_regulator.kicad_sch'):
            for pin,n in list(c['nets'].items()):
                if n=='+3V3_TARGET':change(ref,pin,'+2V5_RF_PRE')
    for ref in ['U4','U5','U6','U7']:
        for pin in ['4','6']:change(ref,pin,'+2V5_RF_PRE')
    s=page('v003_target_buckboost','3.3 V TARGET BUCK-BOOST AND RF PRE-REGULATOR')
    block('TPS63020_DSJ',[('1','VINA','power_in'),('2','GND','power_in'),('3','FB','input'),('4','VOUT','power_out'),('5','VOUT','passive'),('6','L2','passive'),('7','L2','passive'),('8','L1','passive'),('9','L1','passive'),('10','VIN','power_in'),('11','VIN','power_in'),('12','EN','input'),('13','PS_SYNC','input'),('14','PG','open_collector'),('15','PGND_EP','power_in')], 'prism_integrated:TPS63020_DSJ0014','https://www.ti.com/lit/ds/symlink/tps63020.pdf')
    new(s,'U601','TPS63020DSJR','prism_integrated:TPS63020_DSJ',{'1':'SYS_BAT','2':'GND','3':'BB33_FB','4':'+3V3_TARGET','5':'+3V3_TARGET','6':'BB33_L2','7':'BB33_L2','8':'BB33_L1','9':'BB33_L1','10':'SYS_BAT','11':'SYS_BAT','12':'PMIC_EN3','13':'SYS_BAT','14':'PMIC_PGOOD','15':'GND'},50,50,approval='ENGINEERING SELECTION',notes='PG wired-AND with PMIC PG. Forced PWM. Enable only after battery/load checks. 2 A product rating is not a board power-budget validation.')
    passive(s,'L601','1.5uH','BB33_L1','BB33_L2','L','XFL4020-152MEC','Inductor_SMD:L_Coilcraft_XFL4020-XXX',notes='TI recommended inductor family; verify DC bias/current/temperature.')
    passive(s,'R601','1M','+3V3_TARGET','BB33_FB',mpn='RC0402FR-071ML')
    passive(s,'R602','178k','BB33_FB','GND',mpn='RC0402FR-07178KL',notes='0.5*(1+1000/178)=3.309 V nominal; 1% tolerance budget is documented.')
    passive(s,'C601','100nF','SYS_BAT','GND','C','GRM155R71C104KA88D')
    for i in range(2):passive(s,f'C{602+i}','10uF','SYS_BAT','GND','C','GRM21BR61A106KE19L','Capacitor_SMD:C_0805_2012Metric')
    for i in range(3):passive(s,f'C{604+i}','22uF','+3V3_TARGET','GND','C','GRM21BR61A226ME51L','Capacitor_SMD:C_0805_2012Metric',notes='Require >=30uF aggregate effective capacitance at 3.3V.')
    for i in range(4):passive(s,f'C{607+i}','10uF','+2V5_RF_PRE','GND','C','GRM188R60J106ME47D','Capacitor_SMD:C_0603_1608Metric')
    update('J101',value='B2P-VH(LF)(SN)',mpn='B2P-VH(LF)(SN)',fp='Connector_JST:JST_VH_B2P-VH_1x02_P3.96mm_Vertical',approval='ENGINEERING SELECTION',notes='Replaces 2 A PH header. VH rating depends on contacts/wire; pack protection and complete discharge path remain to qualify.')
    s['page'].append(g['text_']('PMIC Buck 3 must be programmed to 2.50 V before enable.\nTarget 3.3 V now comes only from U601. RF LDO input is 2.50 V.\nTPS746 maximum dropout at 1 A is 0.40 V; verify input droop and heat.\nDo not reuse v0.02 PMIC configuration. PG alone does not validate all sequencing.',180,250))
    # RF reference uses precision 30.72 MHz TCXO and independent 1.8 V outputs.
    s=page('v003_rf_clock','30.72 MHz RF REFERENCE AND 1.8 V CLOCK BUFFER')
    block('AST3TQ_T',[('1','NC','no_connect'),('2','GND','power_in'),('3','OUT','output'),('4','VDD','power_in')],'prism_integrated:AST3TQ_7050','https://abracon.com/Oscillators/AST3TQ-28.pdf')
    new(s,'Y701','30.72MHz TCXO','prism_integrated:AST3TQ_T',{'2':'GND','3':'RF_TCXO_OUT','4':'+3V3_RF_CLK'},50,50,mpn='AST3TQ-T-30.720MHZ-28-T5',approval='ENGINEERING SELECTION',notes='Temperature stability 0.28 ppm; full accuracy includes initial offset, aging and voltage/load sensitivity.')
    pins=[('1','GND','power_in'),('2','VDDOA','power_in'),('3','OUT0','output'),('4','GND','power_in'),('5','OUT1','output'),('6','VDDOA','power_in'),('7','GND','power_in'),('8','VDD','power_in'),('9','OSCIN','input'),('10','OSCOUT','output'),('11','GND','power_in'),('12','GND','power_in'),('13','OUT2','output'),('14','VDDOB','power_in'),('15','OUT3','output'),('16','GND','power_in'),('17','OUT4','output'),('18','VDDOB','power_in'),('19','GND','power_in'),('20','CLKIN_N','input'),('21','CLKIN_P','input'),('22','SEL','input'),('23','VDD','power_in'),('24','OE','input'),('25','DAP','power_in')]
    block('LMK00105_SQ',pins,'Package_DFN_QFN:Texas_RTW_WQFN-24-1EP_4x4mm_P0.5mm_EP2.7x2.7mm','https://www.ti.com/lit/ds/symlink/lmk00105.pdf')
    nets={str(n):'GND' for n in [1,4,7,11,12,16,19,22,25]}
    nets.update({str(n):'+1V8_RF_IO' for n in [2,6,14,18]});nets.update({'8':'+3V3_RF_CLK','23':'+3V3_RF_CLK','24':'+3V3_RF_CLK','21':'RF_CLK_AC','20':'RF_CLK_N_AC','3':'RF_RX_CLK_SRC','5':'RF_TX_CLK_SRC'})
    new(s,'U701','LMK00105SQ/NOPB','prism_integrated:LMK00105_SQ',nets,50,50,approval='ENGINEERING SELECTION')
    passive(s,'R701','10','+3V3_TARGET','+3V3_RF_CLK',mpn='RC0603FR-0710RL',fp='Resistor_SMD:R_0603_1608Metric',notes='RC supply isolation: verify total buffer+TCXO current and minimum 3.135 V TCXO rail.')
    # Use a bead instead of a resistive drop on a 3.3 V precision TCXO rail.
    update('R701',value='0R',mpn='RC0603JR-070RL',notes='0-ohm supply isolation link; replace with characterized ferrite only after supply-noise test.')
    passive(s,'C701','1uF','+3V3_RF_CLK','GND','C','GRM188R61A105KA61D','Capacitor_SMD:C_0603_1608Metric')
    for i in range(3):passive(s,f'C{702+i}','100nF','+3V3_RF_CLK','GND','C','GRM155R71C104KA88D')
    for i in range(4):passive(s,f'C{705+i}','100nF','+1V8_RF_IO','GND','C','GRM155R71C104KA88D')
    passive(s,'C709','100nF','RF_TCXO_OUT','RF_CLK_AC','C','GRM155R71C104KA88D')
    passive(s,'C710','100nF','RF_CLK_N_AC','GND','C','GRM155R71C104KA88D')
    for i,(n,pin) in enumerate([('RX','AM24'),('TX','E5')]):
        change('U2',pin,f'RF_{n}_REFCLK');passive(s,f'R{702+i}','33',f'RF_{n}_CLK_SRC',f'RF_{n}_REFCLK',mpn='RC0402FR-0733RL')
    change('U2','F18','LMS_RBIAS');passive(s,'R704','10k 0.1%','LMS_RBIAS','GND',mpn='RT0402BRD0710KL',notes='Required LMS external accurate reference resistor.')
    from revision003_rf import apply as apply_rf
    apply_rf(g,change,passive)
    # Source symbols contained many intentionally unused pins without NC marks.
    # Limit cleanup to named unused interfaces; do not blanket-suppress ERC.
    inv=g['INV']['mainboard']['comps']
    for pin,v in inv['U1']['pins'].items():
        name=v.get('name') or ''
        if name.startswith(('MGTPRXP','MGTPRXN')):change('U1',pin,'GND')
        elif name.startswith(('MGTPTXP','MGTPTXN')):change('U1',pin,None)
        elif name.startswith(('IO_','PS_MIO')) and not parts['U1']['nets'].get(pin):change('U1',pin,None)
    change('U1','F15',None) # UG933: RGMII VREF may float when RGMII is unused.
    for pin,v in inv['U2']['pins'].items():
        name=v.get('name') or ''
        if name.startswith(('tbb','rbb','adcin','tst')) and not parts['U2']['nets'].get(pin):change('U2',pin,None)
        if name.startswith(('rfg','pa1o','pa2o')) and name.endswith('_2') and not parts['U2']['nets'].get(pin):change('U2',pin,None)
    for pin in ['C27','D26']:change('U2',pin,None) # unused internal-MCU I2C; host uses SPI.
    for pin in ['A13','B12','B14','C11','AM4','AM8','AN3','AN5','AN7','AP6']:change('U2',pin,None)
    for ref in ['IC1','IC2']:
        for pin,v in inv[ref]['pins'].items():
            if (v.get('name') or '').startswith('NC'):change(ref,pin,None)
    for ref in ['U4','U5','U6','U7','U105']:change(ref,'5',None)
    for definition in [g['LIBS'][parts['U2']['lib_id']]]:
        for unit in children(definition,'symbol'):
            for pin in children(unit,'pin'):
                if child(pin,'number')[1] in ['AK12','AL13','AJ7','AJ9']:pin[1]=Atom('passive')
    # Replaced boot pulls and obsolete orphan PMIC pullup are redundant.
    for ref in ['R5','R6','R103']:remove(ref)
    change('J1','9','GND');change('U1','B13','SD_SWITCH')
    s=page('v003_service','POWER AND 1.8V SERVICE TEST POINTS')
    for i,net in enumerate(['GND','SYS_BAT','+3V3_TARGET','+1V8_AON','+1V5_DDR','+0V75_DDR_VTT','+2V5_RF_PRE','PWR_UART_TX','PWR_UART_RX','SOC_POR_N','PMIC_PGOOD','+1V0_CORE']):
        new(s,f'TP{1001+i}',net,'Connector:TestPoint',{'1':net},50,50,fp='TestPoint:TestPoint_Pad_D1.0mm',mpn='PCB_FEATURE',approval='TEST ACCESS',notes='Board copper feature, not a purchased component. PWR_UART is 1.8V; use a compatible adapter.')
    # Mechanical holes are real schematic + PCB items, excluded from purchases.
    s=page('v003_mechanical','MOUNTING HOLES AND ASSEMBLY DATUM')
    for i in range(6):
        new(s,f'H{i+1}','M3 NPTH 3.2mm','Mechanical:MountingHole',{},50+i*20,50,fp='MountingHole:MountingHole_3.2mm_M3',approval='MECHANICAL',mpn='PCB_FEATURE',notes='4.0 mm radius component/copper/via keepout; six M3 x 6 mm screws into captive nuts in case.')
    s['page'].append(g['text_']('Board origin (76,55) mm; size 204 x 128 mm.\nHole centers relative to origin: (6,6), (102,6), (198,6),\n(6,122), (102,122), (198,122). Keep screws clear of copper on all layers.',180,220))
    # Document the revised supply contract and remove now-obsolete blocker text.
    for s in sheets:
        for t in children(s['page'],'text'):
            t[1]=t[1].replace('Buck 3: 3.30 V target I/O and RF LDO inputs.','Buck 3: 2.50 V RF LDO input. U601 supplies 3.3 V target I/O.')
            if 'Pending release blockers: PS reference oscillator' in t[1]:t[1]='Rev 0.03 adds clocks, boot straps and DDR reference links.\nSee revision_003.md for remaining RF matching, DDR routing, power and release requirements.'
    # The added PMIC rail is a real converter output (symbol feedback pin is passive).
    s=next(s for s in sheets if s['suffix']=='power_rail_contract')
    inst=new(s,'#FLG010','PWR_FLAG','power:PWR_FLAG',{'1':'+2V5_RF_PRE'},55,220,approval='SUPPLY DECLARATION')
    child(inst,'in_bom')[1]=Atom('no');child(inst,'on_board')[1]=Atom('no');parts.pop('#FLG010')
    # Consolidate common passives into conventional assembly packages. Avoid
    # 01005/0201 where a 0402 part meets the electrical and placement needs.
    cap_choices={
      '100nF':('GRM155R71C104KA88D','0402_1005Metric'),
      '0.1uF':('GRM155R71C104KA88D','0402_1005Metric'),
      '10nF':('GRM155R71H103KA88D','0402_1005Metric'),
      '2.2nF':('GRM155R71H222KA01D','0402_1005Metric'),
      '1uF':('GRM188R61A105KA61D','0603_1608Metric'),
      '4.7uF':('GRM188R61A475KE15D','0603_1608Metric'),
      '10uF':('GRM21BR61A106KE19L','0805_2012Metric'),
      '22uF':('GRM21BR61A226ME51L','0805_2012Metric'),
      '47uF':('GRM31CR61A476KE15L','1206_3216Metric'),
      '100uF':('GRM32ER61A107ME20L','1210_3225Metric')}
    resistor_codes={'10k':'10KL','100k':'100KL','1k':'1KL','2.2k':'2K2L','4.7k':'4K7L','30.1k':'30K1L','5.23k':'5K23L','33':'33RL','330':'330RL','12k 1%':'12KL','200 1%':'200RL','240 1%':'240RL','620 1%':'620RL'}
    for ref,c in list(parts.items()):
        if c['mpn']!=c['value']:continue
        if ref.startswith('C') and c['value'] in cap_choices:
            mpn,size=cap_choices[c['value']]
            update(ref,mpn=mpn,fp='Capacitor_SMD:C_'+size,approval='ENGINEERING SELECTION',notes=(c.get('notes','')+' Selected nominal rating/package; verify effective capacitance, availability and regulator stability before procurement.').strip())
        if ref.startswith('R') and c['value'] in resistor_codes:
            update(ref,mpn='RC0402FR-07'+resistor_codes[c['value']],fp='Resistor_SMD:R_0402_1005Metric',approval='ENGINEERING SELECTION')
    # A flag declares an existing passive-derived rail; it does not create one.
    flag_nets={f'#FLG{i+1:03}':n for i,n in enumerate(['USB_VBUS_RAW','GND','CELL_POS','CELL_NEG','SYS_BAT','+1V5_DDR','+1V0_CORE','+1V8_SOC','+3V3_TARGET'])}
    flag_nets.pop('#FLG009');flag_nets['#FLG010']='+2V5_RF_PRE'
    s['page'][:]=[x for x in s['page'] if not (isinstance(x,list) and (x[0] in ['wire','global_label'] or (x[0]=='symbol' and prop(x,'Reference')=='#FLG009')))]
    for i,net in enumerate(['PS_DDR_VREF0','PS_DDR_VREF1','+1V8_PLL','FT_PHY_3V3','FT_PLL_3V3','+3V3_RF_CLK']):
        ref=f'#FLG{11+i:03}';flag_nets[ref]=net
        inst=new(s,ref,'PWR_FLAG','power:PWR_FLAG',{'1':net},50,50,approval='PASSIVE-DERIVED RAIL')
        child(inst,'in_bom')[1]=Atom('no');child(inst,'on_board')[1]=Atom('no');parts.pop(ref)
    s['page'][:]=[x for x in s['page'] if not (isinstance(x,list) and x[0] in ['wire','global_label'])]
    for i,inst in enumerate(children(s['page'],'symbol')):
        x,y=25.4+(i%5)*76.2,50.8+(i//5)*50.8;child(inst,'at')[:]=a('at',x,y,0)
        for p in children(inst,'property'):child(p,'at')[:]=a('at',x,y-5.08 if p[1]=='Value' else y,0)
        g['connect'](inst,g['LIBS']['power:PWR_FLAG'],{'1':flag_nets[prop(inst,'Reference')]},s['page'])
