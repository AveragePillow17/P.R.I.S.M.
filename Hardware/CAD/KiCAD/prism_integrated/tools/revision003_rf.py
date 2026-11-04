"""SISO RF access and configurable matching sites; values require VNA tuning.

The transformer bandwidth is NOT a claim that this complete front end has
achieved the product's 30 MHz to 3.8 GHz specification.
"""
def apply(g, change, passive):
    from build_rf_review_libraries import build as build_rf_libraries
    build_rf_libraries()
    page,block,new=g['new_page'],g['block_symbol'],g['new_part']
    s=page('v003_rf_frontend','CHANNEL A RF PORTS - MATCHING QUALIFICATION REQUIRED')
    block('TCM1_63AX',[(str(n),name,'passive') for n,name in [(1,'NC'),(2,'PRI_GND'),(3,'PRI_DOT'),(4,'SEC'),(5,'NC'),(6,'SEC_DOT')]],'RF_Mini-Circuits:Mini-Circuits_DB1627','https://www.minicircuits.com/pdfs/TCM1-63AX+.pdf')
    ports=[('TX_LOW','B8','A7'),('TX_HIGH','A9','B10'),('RX_LOW','AN11','AM12'),('RX_HIGH','AK14','AJ15'),('RX_WIDE','AN9','AP10')]
    for i,(name,p,n) in enumerate(ports):
        base=901+10*i
        for pin,pol in [(p,'P'),(n,'N')]:change('U2',pin,f'{name}_{pol}')
        new(s,f'T{901+i}','TCM1-63AX+','prism_integrated:TCM1_63AX',{'2':'GND','3':f'{name}_SE','4':f'{name}_BAL_N','6':f'{name}_BAL_P'},50,50,mpn='TCM1-63AX+',approval='RF TUNING REQUIRED',notes='Manufacturer nominal 1:1 impedance ratio, 10-6000 MHz. Device port impedance and layout require measured matching; do not infer full-board bandwidth from balun rating.')
        new(s,f'J{901+i}','U.FL-R-SMT-1(10)','Connector:Conn_Coaxial',{'1':f'{name}_50R','2':'GND'},50,50,fp='Connector_Coaxial:U.FL_Hirose_U.FL-R-SMT-1_Vertical',mpn='U.FL-R-SMT-1(10)',approval='ENGINEERING SELECTION',notes='Use a short 50 ohm U.FL to SMA bulkhead harness rated >=6 GHz. Separate ports avoid an unqualified broadband RF switch.')
        # The USB v1.4 r7 LOW-TX reference uses 100 nF, not 100 pF.
        # At 30 MHz three ideal 100 pF series blocks alone cost about 5.48 dB
        # between matched 50-ohm ports and an ideal 1:1 transformer.
        dc_value,dc_mpn=('100nF','GRM155R71C104KA88D') if name=='TX_LOW' else ('100pF','GRM1555C1H101GA01D')
        for j,pol in enumerate(['P','N']):
            passive(s,f'C{base+j}',dc_value,f'{name}_{pol}',f'{name}_BAL_{pol}','C',dc_mpn,notes='LOW-TX uses reference-derived 100nF; other ports retain initial C0G tuning values. Full parasitic model and measured port matching remain required.')
        passive(s,f'C{base+2}',dc_value,f'{name}_SE',f'{name}_50R','C',dc_mpn,notes='Initial DC block. LOW-TX value follows LimeSDR USB plug v1.4 schematic r7; socket v1.4 BOM is older and differs. No full-band qualification claimed.')
        passive(s,f'C{base+3}','1pF DNP',f'{name}_BAL_P',f'{name}_BAL_N','C','GRM1555C1H1R0BA01D',dnp=True,notes='Differential matching site; populate from measured impedance, not by assumption.')
        passive(s,f'C{base+4}','1pF DNP',f'{name}_50R','GND','C','GRM1555C1H1R0BA01D',dnp=True,notes='Single-ended shunt matching site.')
        if name.startswith('TX'):
            # Keep the reference 47nH/8.2nH RF tuning components. LOW-TX
            # additionally needs independent broadband bias feeds per leg.
            # The reference's 100uH MLF2012 part is only rated 2mA for L-change;
            # do not silently substitute it into an unqualified PA bias path.
            value,mpn=('47nH','0402HP-47NXJLU') if name=='TX_LOW' else ('8.2nH','0402HP-8N2XJLU')
            for j,pol in enumerate(['P','N']):
                feed=f'{name}_BIAS_{pol}' if name=='TX_LOW' else '+1V8_RF_ANA'
                passive(s,f'L{base+j}',value,feed,f'{name}_{pol}','L',mpn,'Inductor_SMD:L_0402_1005Metric',notes='RF tuning component; LOW-TX has a separate wideband feed in each leg. Characterize the complete cascade for resonance and matching before TX release.')
                if name=='TX_LOW':
                    new(s,f'L{907+j}','3.5uH WIDEBAND','Device:L',{'1':'+1V8_RF_ANA','2':feed},50,50,fp='prism_integrated:Coilcraft_4310LC',mpn='4310LC-352KEC',approval='RF TUNING REQUIRED',notes='Prototype bias redesign, not reference-equivalent: Coilcraft wideband 10MHz-6GHz family, 49mohm max DCR, 2.3A for 20C rise. Per-leg current maximum is not published in the reviewed LMS datasheet. Full cascade/S-parameter and conducted TX validation pending. Maximum height 3.554mm.')
            passive(s,f'C{base+5}','100nF','+1V8_RF_ANA','GND','C','GRM155R71C104KA88D')
        new(s,f'D{901+i}','TPD1E0B04DPYR','Device:D_TVS',{'1':f'{name}_50R','2':'GND'},50,50,fp='Package_SON:Texas_DPY0002A_0.6x1mm_P0.65mm',mpn='TPD1E0B04DPYR',approval='ENGINEERING SELECTION',notes='Bidirectional antenna ESD device: DPY 0.15pF typical/0.18pF maximum, +/-3.6V working range. Place directly at U.FL launch with very short ground return; include pad/harness parasitics in matching. Does not certify assembled-product ESD immunity or RF overload tolerance. TI SLVSDG9C June2025.')
    for pin in ['AK12','AL13','AJ7','AJ9']:change('U2',pin,'GND')
    for i,net in enumerate(['LMS_TXEN','LMS_RXEN','LMS_RESET_N']):
        # Existing control-net spellings are discovered from the actual parts.
        aliases={'LMS_TXEN':'TXEN','LMS_RXEN':'RXEN','LMS_RESET_N':'LM_RST'}
        actual=aliases[net]
        if actual not in set(g['PARTS']['U2']['nets'].values()):
            continue
        passive(s,f'R{951+i}','10k',actual,'GND',mpn='RC0402FR-0710KL',notes='Safe power-up control state until software deliberately enables the transceiver.')
    s['page'].append(g['text_']('SISO channel A populated; five separate SMA harness ports.\n30 MHz-3.8 GHz / 20 MHz is a design target, not a verified RF specification.\nMatching values are initial tuning sites. No external PA or certified emission filter.\nTX requires an appropriate external band filter and conducted-load testing.',220,260))
