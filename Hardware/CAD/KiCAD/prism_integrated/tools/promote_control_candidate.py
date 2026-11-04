"""Promote only a DRC-clean candidate against its unchanged source checkpoint."""
from pathlib import Path
from datetime import datetime
import json,hashlib,shutil
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'routing'
manifest=json.loads((R/'control_manifest.json').read_text());drc=json.loads((R/'control_merged_drc.json').read_text())
assert not drc['violations'],'Geometric violations must be corrected before promotion'
assert hashlib.sha256((ROOT/'prism_integrated.kicad_pcb').read_bytes()).hexdigest()==manifest['baseline_sha256'],'Active board changed'
tag=datetime.now().strftime('%Y%m%d_%H%M%S');backup=ROOT/'backups'/('before_control_routes_'+tag);backup.mkdir()
for ext in ('kicad_pcb','kicad_pro','kicad_dru'):shutil.copyfile(ROOT/('prism_integrated.'+ext),backup/('prism_integrated.'+ext))
shutil.copyfile(R/'control_merged.kicad_pcb',ROOT/'prism_integrated.kicad_pcb')
p=json.loads((R/'control_merged.kicad_pro').read_text());p['meta']['filename']='prism_integrated.kicad_pro'
for pat in ['DM0','DM1','DM2','DM3','DDR_RESET_N']:
    if not any(x['pattern']==pat for x in p['net_settings']['netclass_patterns']):p['net_settings']['netclass_patterns'].append({'netclass':'DDR40_PRELIM','pattern':pat})
(ROOT/'prism_integrated.kicad_pro').write_text(json.dumps(p,indent=2))
summary=json.loads((R/'control_merged_summary.json').read_text());summary.update(status='INTEGRATED; zero geometric DRC findings; connectivity milestone still incomplete',backup=str(backup))
(ROOT/'verification/control_routing_progress.json').write_text(json.dumps(summary,indent=2))
print('Promoted candidate; backup:',backup)
