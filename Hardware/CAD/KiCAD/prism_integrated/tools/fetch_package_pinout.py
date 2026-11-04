"""Download the manufacturer's independent CLG485 pin map."""
from pathlib import Path
import urllib.request,json,hashlib
ROOT=Path(__file__).resolve().parents[1]
for url in ['https://www.xilinx.com/content/dam/xilinx/support/packagefiles/z7packages/xc7z015clg485pkg.txt',
            'https://www.xilinx.com/support/packagefiles/z7packages/xc7z015clg485pkg.txt']:
    try:
        data=urllib.request.urlopen(url,timeout=15).read()
        assert b'Device/Package xc7z015clg485' in data
        (ROOT/'datasheets/amd_xc7z015_clg485_package_pinout.txt').write_bytes(data)
        (ROOT/'datasheets/amd_xc7z015_clg485_package_pinout_source.json').write_text(json.dumps({'url':url,'sha256':hashlib.sha256(data).hexdigest(),'access_date':'2026-10-03'},indent=2))
        print('Independent manufacturer pinout downloaded:',len(data),'bytes')
        break
    except Exception as error:
        print(url,type(error).__name__,str(error))
