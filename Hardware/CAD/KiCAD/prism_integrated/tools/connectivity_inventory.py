"""Count connected pad islands without KiCad's DRC report truncation."""
from pathlib import Path
import json,sys,hashlib
import pcbnew

path=Path(sys.argv[1]).resolve()
b=pcbnew.LoadBoard(str(path));b.BuildConnectivity();c=b.GetConnectivity();c.RecalculateRatsnest()
rows=[]
for net in b.GetNetsByNetcode().values():
    if not net.GetNetCode():continue
    pads=[p for f in b.GetFootprints() for p in f.Pads() if p.GetNetCode()==net.GetNetCode()]
    seen=set();islands=[]
    for p in pads:
        key=p.m_Uuid.AsString()
        if key in seen:continue
        pending=[p];members=[]
        while pending:
            item=pending.pop();item_key=item.m_Uuid.AsString()
            if item_key in seen:continue
            seen.add(item_key)
            if isinstance(item,pcbnew.PAD):members.append(item)
            pending.extend(q for q in c.GetConnectedItems(item) if q.m_Uuid.AsString() not in seen)
        islands.append(sorted(set(q.GetParentFootprint().GetReference()+'.'+q.GetNumber() for q in members)))
    if len(islands)>1:rows.append({'net':net.GetNetname(),'missing':len(islands)-1,'islands':islands})
rows.sort(key=lambda r:(-r['missing'],r['net']))
data={'board':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'uncapped_missing_connections':c.GetUnconnectedCount(False),'pad_island_deficit':sum(r['missing'] for r in rows),'limitation':'Pad graph groups each zone UUID as one item, even when its filled copper has separate islands. Use uncapped_missing_connections as the acceptance count; use DRC to locate split-zone connections.','nets':rows}
out=Path(sys.argv[2]);out.write_text(json.dumps(data,indent=2))
print(json.dumps({**{k:v for k,v in data.items() if k!='nets'},'largest':[{k:v for k,v in r.items() if k!='islands'} for r in rows[:35]]},indent=2))
