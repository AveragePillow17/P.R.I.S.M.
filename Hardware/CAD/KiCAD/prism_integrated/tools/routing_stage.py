"""Prepare/import isolated control-routing stages with preserved nonselected copper.
Usage: routing_stage.py prepare|import CONFIG_JSON
"""
from pathlib import Path
import sys,json,hashlib,shutil
import pcbnew
from sexpr import parse,write,child,children,a,Atom
ROOT=Path(__file__).resolve().parents[1]
cfg=json.loads(Path(sys.argv[2]).read_text());OUT=ROOT/cfg['output'];OUT.mkdir(parents=True,exist_ok=True)
src=ROOT/cfg['input'];selected=set(cfg['nets']);mm=pcbnew.FromMM
def project_for(name):
    p=json.loads(src.with_suffix('.kicad_pro').read_text());p['meta']['filename']=name+'.kicad_pro'
    (OUT/(name+'.kicad_pro')).write_text(json.dumps(p,indent=2))
    shutil.copyfile(src.with_suffix('.kicad_dru'),OUT/(name+'.kicad_dru'))
    (OUT/'fp-lib-table').write_text((ROOT/'fp-lib-table').read_text().replace('${KIPRJMOD}/footprints/',str(ROOT/'footprints').replace('\\','/')+'/'))
if sys.argv[1]=='prepare':
    b=pcbnew.LoadBoard(str(src));removed=0
    ripup=set(cfg.get('ripup_nets',selected if cfg.get('ripup_selected',True) else []))
    assert ripup<=selected
    for t in list(b.GetTracks()):
        if t.GetNetname() in ripup:
            b.Remove(t);t.thisown=True;removed+=1
    b.BuildConnectivity();pcbnew.ZONE_FILLER(b).Fill(b.Zones());pcbnew.SaveBoard(str(OUT/'prepared.kicad_pcb'),b);project_for('prepared')
    pcbnew.ExportSpecctraDSN(b,str(OUT/'stage.dsn'))
    s=(OUT/'stage.dsn').read_text();d=parse(s[:s.index('(parser')]+s[s.index('(resolution'):]);network=child(d,'network')
    actual={str(n[1]) for n in children(network,'net')};assert selected<=actual,selected-actual
    for c in children(network,'class'):c[:]=[x for i,x in enumerate(c) if i<2 or isinstance(x,list) or str(x) not in selected]
    via_id='Via[0-5]_350:150_um' if 'Via[0-5]_350:150_um' in s else 'Via[0-5]_450:200_um'
    network.append([Atom('class'),Atom('CONTROL_REVIEW')]+[Atom(n) for n in sorted(selected)]+[[Atom('circuit'),[Atom('use_via'),via_id]],[Atom('rule'),a('width',100),a('clearance',120)]])
    for layer in children(child(d,'structure'),'layer'):child(layer,'type')[1]=Atom('power' if layer[1] in ('In1.Cu','In4.Cu') else 'signal')
    for t in child(d,'wiring')[1:]:
        if isinstance(t,list) and child(t,'type'):child(t,'type')[1]=Atom('protect')
    write(OUT/'stage.dsn',d)
    (OUT/'manifest.json').write_text(json.dumps({'source':str(src),'sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'nets':sorted(selected),'removed_selected_items_in_candidate':removed},indent=2))
    print('Prepared',len(selected),'nets; protected all other copper')
elif sys.argv[1]=='import':
    b=pcbnew.LoadBoard(str(OUT/'prepared.kicad_pcb'));imported=pcbnew.LoadBoard(str(OUT/'prepared.kicad_pcb'))
    assert pcbnew.ImportSpecctraSES(imported,str(OUT/'stage.ses'))
    for t in list(b.GetTracks()):
        if t.GetNetname() in selected:b.Remove(t);t.thisown=True
    added=0
    for t in imported.GetTracks():
        if t.GetNetname() not in selected:continue
        new=t.Duplicate();new.SetNetCode(b.FindNet(t.GetNetname()).GetNetCode())
        if not isinstance(new,pcbnew.PCB_VIA):
            assert new.GetLayer() not in (pcbnew.In1_Cu,pcbnew.In4_Cu)
            new.SetWidth(max(new.GetWidth(),mm(.1)))
        else:
            new.SetFillingMode(pcbnew.FILLING_MODE_FILLED);new.SetCappingMode(pcbnew.CAPPING_MODE_CAPPED)
        b.Add(new);added+=1
    b.BuildConnectivity();pcbnew.ZONE_FILLER(b).Fill(b.Zones());pcbnew.SaveBoard(str(OUT/'result.kicad_pcb'),b);project_for('result')
    fresh=pcbnew.LoadBoard(str(OUT/'result.kicad_pcb'));fresh.BuildConnectivity();fresh.GetConnectivity().RecalculateRatsnest()
    summary={'added_control_items':added,'uncapped_missing_connections':fresh.GetConnectivity().GetUnconnectedCount(False),'status':'CANDIDATE; requires independent KiCad DRC'}
    (OUT/'summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary))
else:raise ValueError('Unknown action')
