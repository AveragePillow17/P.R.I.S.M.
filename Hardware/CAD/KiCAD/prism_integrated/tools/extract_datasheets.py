from pathlib import Path
from pypdf import PdfReader
ROOT=Path(__file__).resolve().parents[1]
HW=ROOT.parents[2]
DEST=ROOT/'verification/datasheet_text'
DEST.mkdir(exist_ok=True)
for folder in (HW/'Datasheets/Mainboard',HW/'Datasheets/PowerDevices',HW/'Datasheets/LMS7002M',HW/'Datasheets/Zynq7000'):
    for path in folder.glob('*.pdf'):
        reader=PdfReader(path)
        text='\n'.join(f'\n--- PDF page {i+1} ---\n'+(p.extract_text() or '') for i,p in enumerate(reader.pages))
        (DEST/(path.stem+'.txt')).write_text(text,encoding='utf-8')
for path in (HW/'Datasheets').glob('*stm32*.pdf'):
    reader=PdfReader(path)
    (DEST/(path.stem+'.txt')).write_text('\n'.join(f'\n--- PDF page {i+1} ---\n'+(p.extract_text() or '') for i,p in enumerate(reader.pages)),encoding='utf-8')
print('Extracted',len(list(DEST.glob('*.txt'))),'datasheets')
