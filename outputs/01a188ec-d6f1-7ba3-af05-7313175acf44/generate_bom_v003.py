"""Rebuild PRISM v003 BOM from design-data placements and schematic properties.

The BOM is an engineering review aid, not a released purchasing instruction.
No prices, stock, or supplier approvals are inferred.
"""
import collections
import csv
import hashlib
import json
from pathlib import Path
import re
import sys

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1] / 'Hardware/CAD/KiCAD/prism_integrated'
sys.path.insert(0, str(ROOT / 'tools'))
import sexpr

def refkey(ref):
    m = re.fullmatch(r'([A-Za-z]+)(\d+)', ref)
    return (m[1], int(m[2])) if m else (ref, 0)

def compress_refs(refs):
    groups = []
    for ref in sorted(refs, key=refkey):
        prefix, num = refkey(ref)
        if groups and groups[-1][0] == prefix and groups[-1][2] + 1 == num:
            groups[-1][2] = num
        else:
            groups.append([prefix, num, num])
    return ', '.join(f'{p}{a}' if a == b else f'{p}{a}-{p}{b}' for p,a,b in groups)

def write_csv(path, rows, fields):
    with path.open('w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

src = ROOT / 'verification/prism_integrated_design_data.json'
raw = src.read_bytes()
design = json.loads(raw)
properties = {}
for page in design['sheets']:
    for symbol in sexpr.children(sexpr.read(ROOT / page['file']), 'symbol'):
        ref = sexpr.prop(symbol, 'Reference')
        if ref in design['parts']:
            target = properties.setdefault(ref, {})
            for prop in sexpr.children(symbol, 'property'):
                if len(prop) > 2 and prop[2]:
                    target[prop[1]] = str(prop[2])

rows = []
for ref, p in sorted(design['parts'].items(), key=lambda item: refkey(item[0])):
    raw_mpn = p.get('mpn', '').strip()
    feature = raw_mpn == 'PCB_FEATURE'
    dnp = bool(p.get('dnp'))
    unresolved = not raw_mpn or raw_mpn == 'STM32 SWD 1.8V' or bool(re.match(r'^\d+(?:\.\d+)?\s*(?:[pnumkKM]?F|k\s|\s?1%|\s?0\.1%)', raw_mpn))
    status = 'PCB FEATURE' if feature else ('MPN UNRESOLVED' if unresolved else 'MPN SPECIFIED')
    ds = properties.get(ref, {}).get('Datasheet', '').strip()
    if ds == '~':
        ds = ''
    rows.append(dict(Reference=ref, Quantity=1, Populate=not (feature or dnp), PurchaseQuantity=0 if feature or dnp else 1,
        Value=p['value'], SelectedMPN='' if feature or unresolved else raw_mpn, SourceMPNField=raw_mpn,
        PartSelection=status, Assembly='PCB FEATURE' if feature else ('DNP' if dnp else 'FIT'),
        Footprint=p['fp'], Symbol=p['lib_id'], EngineeringStatus=p.get('approval',''),
        Schematic=p.get('sheet_file',''), Datasheet=ds, Notes=p.get('notes',''),
        ProcurementReview='Not a purchased part' if feature else 'Supplier, ordering suffix, lifecycle and availability not verified'))

groups = collections.defaultdict(list)
for row in rows:
    # Group identical parts by physical footprint and assembly choice; value-only
    # candidates remain separated by required value and cannot collapse as blank MPNs.
    key = (row['SelectedMPN'] or row['SourceMPNField'], row['Footprint'], row['Assembly'])
    groups[key].append(row)

purchase = []
for members in groups.values():
    first = members[0]
    unique = lambda key: ' | '.join(dict.fromkeys(str(r[key]) for r in members if r[key]))
    purchase.append(dict(References=compress_refs([m['Reference'] for m in members]),
        PlacementQuantity=len(members), PurchaseQuantity=sum(m['PurchaseQuantity'] for m in members),
        Value=unique('Value'), SelectedMPN=first['SelectedMPN'], SourceMPNField=first['SourceMPNField'],
        PartSelection=first['PartSelection'], Assembly=first['Assembly'], Footprint=first['Footprint'],
        EngineeringStatus=unique('EngineeringStatus'), Datasheet=unique('Datasheet'), Notes=unique('Notes'),
        ProcurementReview=first['ProcurementReview']))

purchase.sort(key=lambda p: ({'MPN UNRESOLVED':0,'MPN SPECIFIED':1,'PCB FEATURE':2}[p['PartSelection']],
                              p['Assembly'] == 'DNP', p['SelectedMPN'] or p['SourceMPNField'], p['Footprint']))

# Custom harnesses and printed items are specified assemblies, not fabricated MPNs.
assembly = []
def add(item,qty,selection,status,notes,source=''):
    assembly.append(dict(Item=item,Quantity=qty,SelectedPartOrSpecification=selection,
                         SelectionStatus=status,Notes=notes,Source=source))
add('Battery pack',1,'Factory-assembled matched 1S4P pack; four Molicel INR-18650-M35A cells','PACK SKU PENDING',
    'One pack purchase includes four matched cells. No loose-cell mixing. Pack maker must confirm welded assembly, insulation, polarity, protection integration, current rating and final envelope before purchase.',
    'https://www.molicel.com/product/inr-18650-m35a/')
add('Battery temperature sensor',1,'Semitec 103AT-2','PART SELECTED',
    '10 kohm at 25 C; remote sensor thermally coupled to pack, electrically insulated. Harness counted separately.',
    'https://www.semitec-global.com/uploads/2022/01/P12-13-AT-Thermistor.pdf')
add('Touch display module',1,'Waveshare 3.5inch Capacitive Touch LCD; ST7796S + FT6336U','MODULE SELECTED',
    '480 x 320; 3.3 V SPI display and I2C touch. Buy this module variant; verify current drawing and mechanical revision against enclosure before ordering.',
    'https://www.waveshare.com/wiki/3.5inch_Capacitive_Touch_LCD')
add('RF bulkhead cable assemblies',5,'50 ohm U.FL to SMA female bulkhead; >=6 GHz; 100-150 mm','EXACT SKU PENDING',
    'Specify 50 ohm throughout, bulkhead nuts/washers included, verified U.FL mating interface and bend clearance. Five separate RF paths; no antenna or PA included.')
add('Display harness',1,'15-pin JST GH to selected Waveshare module','CUSTOM HARNESS',
    'Mate PCB J801. GH housing/contact order codes, display-end termination, wire gauge, pinout and final length require assembly drawing. Do not assume straight-through cable.')
add('Temperature-sensor harness',1,'2-pin JST GH to Semitec sensor','CUSTOM HARNESS',
    'Mate PCB J103. Housing, contacts, wire and strain relief included in harness quote; avoid duplicate purchase of the sensor.')
add('Battery harness',1,'2-pin JST VH, polarized battery-pack leads','CUSTOM HARNESS',
    'Mate PCB J101. Confirm VH contact wire range, current rating, polarity, strain relief and pack-maker termination; housing and contacts included in harness quote.')
add('PCB mounting screws',6,'M3 x 6 mm machine screw','STANDARD / SKU PENDING','Match head clearance in case; pair with captive M3 nuts.')
add('PCB mounting nuts',6,'M3 hex nut, DIN 934','STANDARD / SKU PENDING','Captive pockets; verify printed coupon and supplied nut dimensions.')
add('Lid screws',6,'M2 x 8 mm self-tapping screw','STANDARD / SKU PENDING','Confirm pilot diameter and engagement on print coupon; avoid splitting bosses.')
add('Battery-tray screws',4,'M2 x 5 mm self-tapping screw','STANDARD / SKU PENDING','Use specified length; longer screws can intrude into the pack bay.')
add('Display-clamp screws',4,'M2 x 6 mm self-tapping screw','STANDARD / SKU PENDING','Clamp PCB edges with compliant gasket; do not compress active glass.')
add('Battery retention straps',2,'12 mm wide nylon straps','EXACT SKU PENDING','Nonconductive retention; final strap length depends on assembled pack envelope.')
add('Battery electrical insulation',1,'Fishpaper insulation set for pack/cradle','MATERIAL SKU PENDING','Cut to verified pack envelope; protect terminals, welded interconnect and contact with fasteners.')
add('Display gasket',1,'Compliant electrical-insulating display gasket set','MATERIAL SKU PENDING','Select thickness after fit coupon; do not put concentrated force on display glass.')
for item, notes in [('Enclosure base','Print and verify PCB standoffs, captive nuts and RF bulkheads.'),
                    ('Enclosure lid','Print and verify screen aperture, vents and screw engagement.'),
                    ('Battery cradle','Verify actual assembled pack envelope, insulation, straps and lead exit.'),
                    ('Display clamp - left','Check against selected display PCB; use compliant gasket.'),
                    ('Display clamp - right','Check against selected display PCB; use compliant gasket.'),
                    ('Mechanical fit coupon','Print first to verify hole and fastener fit; it is a test piece, not an installed part.')]:
    add(item,1,'Project 3D-print geometry','PRINTED PART',notes)

write_csv(ROOT/'prism_integrated_bom_v003.csv', rows, list(rows[0]))
write_csv(ROOT/'prism_integrated_purchase_bom_v003.csv', purchase, list(purchase[0]))
write_csv(OUT/'prism_portable_assembly_bom_v003.csv', assembly, list(assembly[0]))
unresolved = [p for p in purchase if p['PartSelection'] == 'MPN UNRESOLVED']
metadata = dict(revision='003', source_sha256=hashlib.sha256(raw).hexdigest(),
    placements=len(rows), fitted_quantity=sum(r['PurchaseQuantity'] for r in rows),
    dnp_quantity=sum(r['Assembly']=='DNP' for r in rows), pcb_feature_quantity=sum(r['Assembly']=='PCB FEATURE' for r in rows),
    grouped_rows=len(purchase), active_purchase_groups=sum(p['PurchaseQuantity']>0 for p in purchase),
    unresolved_groups=len(unresolved), unresolved_quantity=sum(p['PurchaseQuantity'] for p in unresolved),
    assembly_groups=len(assembly), unresolved=[{k:p[k] for k in ['References','Value','Footprint','PurchaseQuantity']} for p in unresolved])
assert metadata['placements'] == metadata['fitted_quantity'] + metadata['dnp_quantity'] + metadata['pcb_feature_quantity']
assert sum(p['PlacementQuantity'] for p in purchase) == len(rows)
assert len({r['Reference'] for r in rows}) == len(rows)
bundle = dict(metadata=metadata, placements=rows, purchase=purchase, portable_assembly=assembly)
(OUT/'bom_v003_data.json').write_text(json.dumps(bundle,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
(OUT/'bom_v003_validation.json').write_text(json.dumps(metadata,indent=2)+'\n',encoding='utf-8')
print(json.dumps(metadata,indent=2))
