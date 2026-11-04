"""Synchronize all pads to the exported schematic and build placement candidate."""
from pathlib import Path
from copy import deepcopy
import sys,json,uuid,math,xml.etree.ElementTree as ET
from sexpr import Atom,a,read,write,child,children,prop,walk

ROOT=Path(__file__).resolve().parents[1]
CAD=ROOT.parent
KICAD=Path('C:/Program Files/KiCad/10.0/share/kicad')
DATA=json.loads((ROOT/'verification/prism_integrated_design_data.json').read_text())
PARTS=DATA['parts']
NET=ET.parse(ROOT/'verification/prism_integrated_netlist.xml').getroot()
PIN_NET={(n.get('ref'),n.get('pin')):net.get('name') for net in NET.findall('nets/net') for n in net.findall('node')}
PIN_FN={(n.get('ref'),n.get('pin')):n.get('pinfunction','') for net in NET.findall('nets/net') for n in net.findall('node')}
SCHEM_FIELDS={}
for info in DATA['sheets']:
    for s in children(read(ROOT/info['file']),'symbol'):
        ref=prop(s,'Reference')
        if ref in PARTS and ref not in SCHEM_FIELDS:
            SCHEM_FIELDS[ref]={p[1]:p[2] for p in children(s,'property')}
SOURCE={b:read(CAD/f'prism_{b}'/f'prism_{b}.kicad_pcb') for b in ('mainboard','powerboard')}
SOURCE_FP={b:{prop(f,'Reference'):f for f in children(SOURCE[b],'footprint') if prop(f,'Reference') not in ('','REF**')} for b in SOURCE}
FP_LIB={}
PCB=deepcopy(SOURCE['mainboard'])
PCB[:]=[n for n in PCB if not (isinstance(n,list) and n[0] in ('footprint','gr_rect','zone','segment','via','gr_text','title_block'))]
PCB.append([Atom('title_block'),[Atom('title'),'PRISM INTEGRATED - PLACEMENT REVIEW'],[Atom('date'),'2026-10-03'],[Atom('rev'),'v0.02 REVIEW'],[Atom('company'),'Stark Interests'],[Atom('comment'),Atom('1'),'PROPOSED COMPONENTS - NOT ROUTED OR RELEASED']])

def setprop(node,key,value):
    p=next((p for p in children(node,'property') if p[1]==key),None)
    if p: p[2]=str(value)

def reset_uuids(node,seed):
    count=0
    for n in walk(node):
        if n and n[0]=='uuid':
            n[1]=str(uuid.uuid5(uuid.UUID(DATA['root_uuid']),seed+'/'+str(count)));count+=1

def library_fp(fp,lib_id):
    f=deepcopy(fp);f[1]=lib_id.split(':')[1]
    # Board-embedded footprints lack a library-file format version. Without it,
    # KiCad parses current through-hole pad settings as an older syntax.
    if not child(f,'version'): f.insert(2,a('version',20260206))
    if not child(f,'generator'): f.insert(3,[Atom('generator'),'pcbnew'])
    old_at=child(f,'at');old_angle=float(old_at[3]) if old_at and len(old_at)>3 else 0
    for n in walk(f):
        if n and n[0] in ('pad','fp_text','property'):
            at=child(n,'at')
            if at:
                angle=float(at[3]) if len(at)>3 else 0
                if len(at)>3: at[3]=Atom(str(angle-old_angle))
                elif n[0]=='pad': at.append(Atom(str(angle-old_angle)))
    f[:]=[n for n in f if not (isinstance(n,list) and n[0] in ('at','uuid','path','sheetname','sheetfile'))]
    attr=child(f,'attr')
    if attr: attr[:]=[x for x in attr if x not in ('dnp','exclude_from_bom','exclude_from_pos_files')]
    for n in walk(f):
        if n and n[0]=='pad':
            n[:]=[x for x in n if not (isinstance(x,list) and x[0] in ('net','pinfunction','pintype'))]
            if n[1]=='V': n[1]='27' if 'RNF' in lib_id else '25'
    for model in children(f,'model'):
        if model[1].startswith(('C:','D:','E:')): f.remove(model)
        else: model[1]=model[1].replace('KICAD9_','KICAD10_')
    if 'RNF0026C' in lib_id:
        # The vendor import drew four L-shaped sense lands as anonymous copper.
        # Preserve their geometry as numbered custom pads so DRC knows the net.
        sense={p[1]:p for p in children(f,'pad') if p[1] in ('1','8','14','21')}
        for poly in list(children(f,'fp_poly')):
            if child(poly,'layer')[1]!='F.Cu': continue
            pts=children(child(poly,'pts'),'xy')
            if len(pts)<4:
                child(poly,'layer')[1]='F.SilkS'
                continue
            cx=sum(float(p[1]) for p in pts)/len(pts);cy=sum(float(p[2]) for p in pts)/len(pts)
            number=min(sense,key=lambda n:(float(child(sense[n],'at')[1])-cx)**2+(float(child(sense[n],'at')[2])-cy)**2)
            primitive=[Atom('gr_poly'),[Atom('pts')]+[a('xy',round(float(p[1])-cx,6),round(float(p[2])-cy,6)) for p in pts],a('width',0),a('fill','yes')]
            f.remove(poly)
            f.append([Atom('pad'),number,Atom('smd'),Atom('custom'),a('at',round(cx,6),round(cy,6),0),a('size',.1,.1),[Atom('layers'),'F.Cu','F.Mask'],[Atom('options'),a('clearance','outline'),a('anchor','rect')],[Atom('primitives'),primitive]])
    FP_LIB[lib_id]=f
    return f

def resolve_fp(ref,c):
    wanted=c['fp']
    namespace,name=wanted.split(':',1)
    # Use official stock footprints for deliberate package changes.
    stock=KICAD/'footprints'/f'{namespace}.pretty'/f'{name}.kicad_mod'
    if name=='L_Coilcraft_XFL4020-XXX':
        local='prism_integrated:L_Coilcraft_XFL4020-XXX';c['fp']=local
        if local not in FP_LIB:
            f=read(KICAD/'footprints/Inductor_SMD.pretty/L_Coilcraft_XAL4020-XXX.kicad_mod')
            for pad in children(f,'pad'):
                if pad[1] in ('1','2'):
                    child(pad,'at')[:]=a('at',-1.185 if pad[1]=='1' else 1.185,0,0)
                    child(pad,'size')[:]=a('size',.98,3.4)
            # Coilcraft XFL4020, Doc 745-3: 2.37 mm pad center spacing,
            # 0.98 x 3.4 mm lands, 4.0 +/- 0.3 mm body.
            library_fp(f,local)
        return deepcopy(FP_LIB[local])
    if stock.exists():
        if wanted not in FP_LIB: library_fp(read(stock),wanted)
        return deepcopy(FP_LIB[wanted])
    local=ROOT/'footprints'/f'{namespace}.pretty'/f'{name}.kicad_mod'
    if local.exists():
        if wanted not in FP_LIB: library_fp(read(local),wanted)
        return deepcopy(FP_LIB[wanted])
    board=c.get('source_board');src_ref=c.get('source_reference')
    if board and src_ref in SOURCE_FP[board]:
        fp=SOURCE_FP[board][src_ref]
        old_name=fp[1].split(':')[-1]
        if old_name==name:
            # Vendor library entries in the recovered projects were incomplete.
            # Put every non-stock footprint in one portable local library.
            local='prism_integrated:'+name
            c['fp']=local
            if local not in FP_LIB: library_fp(fp,local)
            return deepcopy(FP_LIB[local])
    for source in SOURCE_FP.values():
        for fp in source.values():
            if fp[1].split(':')[-1]==name:
                local='prism_integrated:'+name;c['fp']=local
                if local not in FP_LIB: library_fp(fp,local)
                return deepcopy(FP_LIB[local])
    raise RuntimeError(f'Missing footprint: {ref} {wanted}')

# The board grows to include a separate power section. Its outline is provisional
# pending enclosure dimensions. Source high-speed placement remains recognizable.
POSITIONS={
 'U8':(198,168,0), 'J201':(251,178.3,0), 'U201':(247,157,0), 'U202':(229,172,0),
 'U203':(187,132,0), 'U204':(190,139,0), 'U208':(187,146,0), 'U205':(259,173,0),
 'U206':(250,174,0),'U207':(241,172,0),'U209':(260,157,0),'U210':(218,111,0),
 'Y201':(235,157,0),'FB201':(242,147,0),'FB202':(247,147,0),
 'J101':(220,125,0),'J102':(220,119,0),'Q301':(187,120,0),
 'Q201':(191,128,0),'Q202':(195,128,0),'Q203':(226,96,0),'Q204':(236,170,0),
}
# Place decouplers and termination near their associated package, rather than in
# an arbitrary strip. Positions remain candidates until routing is approved.
for i,r in enumerate(['C214','C215','C216','C217','C218','C219','C220','C221']):
    POSITIONS[r]=(240+(i%4)*4,149+(i//4)*16,0)
for i,r in enumerate(['C204','C205']): POSITIONS[r]=(233+i*4,161,0)
for r,pos in {'C206':(249,168,0),'C207':(264,155,0),'C208':(227,170,0),'C209':(227,174,0),'C210':(240,144,0),'C211':(242,144,0),'C212':(247,144,0),'C213':(249,144,0),'C201':(263,172,0),'C202':(243,169,0),'C203':(251,171,0),'C222':(186,129,0),'C223':(190,136,0),'C224':(186,143,0),'C225':(216,103,0),'C226':(216,111,0),'C301':(137,92,0),'C302':(226,109,0)}.items(): POSITIONS[r]=pos
for i,r in enumerate(['R210','R211','R212','R213']): POSITIONS[r]=(183,132+i*3,90)
for r,pos in {'R201':(258,171,90),'R202':(259,169,0),'R203':(262,169,0),'R204':(233,169,0),'R205':(240,168,0),'R206':(252,160,0),'R207':(263,161,0),'R208':(266,158,90),'R209':(266,154,90),'R214':(199,132,0),'R215':(191,124,0),'R216':(196,124,0),'R217':(191,131,0),'R218':(195,131,0),'R219':(226,92,0),'R220':(230,95,90),'R221':(223,93,90),'R301':(179,108,90),'R302':(179,112,90),'R303':(179,116,90),'R304':(179,120,90),'R305':(188,116,0),'R306':(188,123,0),'R307':(193,120,0),'R308':(160,113,0),'R309':(160,129,0)}.items(): POSITIONS[r]=pos
for i,r in enumerate(['R222','R223','R224','R225','R226','R227']): POSITIONS[r]=(230+(i%3)*4,103+(i//3)*5,0)
rf_at=child(SOURCE_FP['mainboard']['U2'],'at')
for i,r in enumerate(sorted((r for r in PARTS if r.startswith('C') and r[1:].isdigit() and int(r[1:])>=401),key=lambda r:int(r[1:]))):
    POSITIONS[r]=(float(rf_at[1])-18+(i%8)*4.5,float(rf_at[2])-18+(i//8)*11,0)

pin_errors=[]
placements=[]
for index,(ref,c) in enumerate(PARTS.items()):
    fp=resolve_fp(ref,c);fp[1]=c['fp']
    setprop(fp,'Reference',ref);setprop(fp,'Value',c['value'])
    for key,value in SCHEM_FIELDS[ref].items():
        if key in ('Reference','Value','Footprint'): continue
        existing=next((p for p in children(fp,'property') if p[1]==key),None)
        if existing: existing[2]=value
        else:
            fp.append([Atom('property'),key,value,a('at',0,0,0),[Atom('layer'),'F.Fab'],a('hide','yes'),[Atom('effects'),[Atom('font'),a('size',1,1),a('thickness',.15)]]])
    for p in children(fp,'property'):
        if p[1] not in SCHEM_FIELDS[ref] and p[1] not in ('Reference','Value','Footprint'): p[2]=''
    board=c.get('source_board');src_ref=c.get('source_reference')
    if ref in POSITIONS: pos=POSITIONS[ref]
    elif board and src_ref in SOURCE_FP[board]:
        old=child(SOURCE_FP[board][src_ref],'at');pos=list(map(float,old[1:]));pos=(pos+[0])[:3] if len(pos)==2 else pos
        if board=='powerboard': pos=(pos[0]+80,pos[1],pos[2])
    else: pos=(235+(index%8)*4,130+(index//8%4)*4,0)
    # KiCad board pad angles are absolute; the parent placement must precede
    # geometry so the parser does not rotate parsed pads a second time.
    for n in walk(fp):
        if n and n[0] in ('pad','fp_text','property'):
            at=child(n,'at')
            if at:
                angle=float(at[3]) if len(at)>3 else 0
                if len(at)>3: at[3]=Atom(str(angle+pos[2]))
                elif n[0]=='pad': at.append(Atom(str(angle+pos[2])))
    # Footprint keepout polygons in board files use board coordinates.
    # Stock library polygons are local; transform them just like pads.
    angle=math.radians(pos[2])
    for zone in children(fp,'zone'):
        for poly in children(zone,'polygon'):
            for point in children(child(poly,'pts'),'xy'):
                x,y=float(point[1]),float(point[2])
                point[1]=Atom(str(round(pos[0]+x*math.cos(angle)+y*math.sin(angle),6)))
                point[2]=Atom(str(round(pos[1]-x*math.sin(angle)+y*math.cos(angle),6)))
    fp.insert(3,a('at',*pos))
    fp.append([Atom('path'),f'/{DATA["root_uuid"]}/{c["sheet_uuid"]}/{c["uuid"]}'])
    fp.append([Atom('sheetname'),next(s['title'] for s in DATA['sheets'] if s['uuid']==c['sheet_uuid'])])
    fp.append([Atom('sheetfile'),c['sheet_file']])
    for pad in children(fp,'pad'):
        if pad[1]=='V': pad[1]='27' if 'RNF' in c['fp'] else '25'
        pad[:]=[x for x in pad if not (isinstance(x,list) and x[0] in ('net','pinfunction','pintype'))]
        net=PIN_NET.get((ref,pad[1]))
        if net:
            pad.append([Atom('net'),net])
            if PIN_FN.get((ref,pad[1])): pad.append([Atom('pinfunction'),PIN_FN[(ref,pad[1])]])
        elif pad[1] and pad[1] not in c['nets']:
            # The absence of a no-connect pad in expected nets is not a mismatch;
            # KiCad still exports it in PIN_NET. Unnumbered mounting pads are fine.
            pin_errors.append((ref,pad[1]))
    reset_uuids(fp,'pcb/'+ref)
    if not child(fp,'uuid'): fp.append([Atom('uuid'),str(uuid.uuid5(uuid.UUID(DATA['root_uuid']),'pcb/'+ref))])
    PCB.append(fp)
    placements.append({'reference':ref,'value':c['value'],'x_mm':pos[0],'y_mm':pos[1],'rotation_deg':pos[2],'footprint':c['fp']})

PCB.append([Atom('gr_rect'),a('start',76,55),a('end',280,183),[Atom('stroke'),a('width',.05),a('type','default')],[Atom('fill'),Atom('no')],[Atom('layer'),'Edge.Cuts'],[Atom('uuid'),str(uuid.uuid4())]])
PCB.append([Atom('gr_text'),'PRISM v0.03 - ENGINEERING PROTOTYPE',a('at',210,59),[Atom('layer'),'F.SilkS'],[Atom('effects'),[Atom('font'),a('size',1.0,1.0),a('thickness',.15)]],[Atom('uuid'),str(uuid.uuid4())]])
PCB.append([Atom('gr_text'),'NOT FOR FABRICATION - ROUTING AND POWER VALIDATION PENDING',a('at',178,65),[Atom('layer'),'Dwgs.User'],[Atom('effects'),[Atom('font'),a('size',1.4,1.4),a('thickness',.15)]],[Atom('uuid'),str(uuid.uuid4())]])
write(ROOT/'prism_integrated.kicad_pcb',PCB)

table=[Atom('fp_lib_table'),a('version',7)]
for namespace in sorted({k.split(':')[0] for k in FP_LIB}):
    folder=ROOT/'footprints'/f'{namespace}.pretty';folder.mkdir(parents=True,exist_ok=True)
    table.append([Atom('lib'),[Atom('name'),namespace],[Atom('type'),'KiCad'],[Atom('uri'),'${KIPRJMOD}/footprints/'+namespace+'.pretty'],[Atom('options'),''],[Atom('descr'),'Project-local footprints']])
    for k,f in FP_LIB.items():
        if k.split(':')[0]==namespace: write(folder/(k.split(':')[1]+'.kicad_mod'),f)
write(ROOT/'fp-lib-table',table)

# Footprint IDs in schematic and PCB must agree after normalization.
for info in DATA['sheets']:
    path=ROOT/info['file'];sch=read(path)
    for s in children(sch,'symbol'):
        ref=prop(s,'Reference')
        if ref in PARTS: setprop(s,'Footprint',PARTS[ref]['fp'])
    write(path,sch)
(ROOT/'verification/prism_integrated_design_data.json').write_text(json.dumps(DATA,indent=2))
(ROOT/'verification/prism_integrated_placements.json').write_text(json.dumps(placements,indent=2))
print('Placed',len(placements),'footprints; copied',len(FP_LIB),'local footprint definitions')
print('Unmatched numbered footprint pads:',pin_errors)
