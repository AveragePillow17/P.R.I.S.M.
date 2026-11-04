"""Download original manufacturer documentation; record URL and SHA-256."""
import urllib.request
import hashlib
import json
from pathlib import Path
from pypdf import PdfReader
ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'datasheets'
DEST.mkdir(exist_ok=True)
SOURCES={
 'ftdi_ft2232h_dual_usb_uart_jtag_datasheet.pdf':'https://www.ftdichip.cn/Support/Documents/DataSheets/ICs/DS_FT2232H.pdf',
 'samesky_uj32_21_c_h_g_hmt_lt_p24_tr_usb_c_datasheet.pdf':'https://www.sameskydevices.com/product/resource/uj32-21-c-h-g-hmt-lt-p24-tr.pdf',
 'ti_tusb320lai_cc_controller_datasheet.pdf':'https://www.ti.com/lit/ds/symlink/tusb320lai.pdf',
 'diodes_ap2112_ldo_datasheet.pdf':'https://www.diodes.com/assets/Datasheets/AP2112.pdf',
 'ti_tpd2eusb30_usb_esd_datasheet.pdf':'https://www.ti.com/lit/ds/symlink/tpd2eusb30.pdf',
 'aos_ao3400a_mosfet_datasheet.pdf':'https://www.aosmd.com/sites/default/files/res/datasheets/AO3400A.pdf',
 'ti_sn74lvc125a_buffer_datasheet.pdf':'https://www.ti.com/lit/ds/symlink/sn74lvc125a.pdf',
 'ti_tps22965_load_switch_datasheet.pdf':'https://www.ti.com/lit/ds/symlink/tps22965.pdf',
 'ti_lp8756x_configuration_guide_snvu590a.pdf':'https://www.ti.com/lit/ug/snvu590a/snvu590a.pdf',
 'ti_sn74lvc2g125_buffer_datasheet.pdf':'https://www.ti.com/lit/ds/symlink/sn74lvc2g125.pdf',
 'amd_zynq7000_package_pinout_ug865.pdf':'https://docs.amd.com/api/khub/documents/kOAtMqkVamwUDaIfCXO91A/content',
 'microchip_93lc46b_eeprom_datasheet.pdf':'https://ww1.microchip.com/downloads/en/DeviceDoc/20001749K.pdf',
 'abracon_abm8_crystal_datasheet.pdf':'https://abracon.com/Resonators/abm8.pdf',
 'diodes_mmbt3904_transistor_datasheet.pdf':'https://www.diodes.com/datasheet/download/MMBT3904.pdf',
 'coilcraft_xal40xx_power_inductor_datasheet.pdf':'https://www.coilcraft.com/getmedia/6adcb47d-8b55-416c-976e-1e22e0d2848c/xal4000.pdf',
 'coilcraft_xfl4020_power_inductor_datasheet.pdf':'https://www.coilcraft.com/getmedia/50632d43-da1b-4cdb-8ab4-3029cab51df3/xfl4020.pdf',
 'amd_7series_gtp_transceiver_guide_ug482.pdf':'https://docs.amd.com/api/khub/documents/Xk_zMbXsJj92suJ4_0Akkg/content',
 'ti_tps746_q1_ldo_regulator_datasheet.pdf':'https://www.ti.com/lit/ds/symlink/tps746-q1.pdf',
 'murata_grm155r60j474ke19_capacitor_datasheet.pdf':'https://www.farnell.com/datasheets/2048299.pdf',
 'murata_grm188r60g106me47_capacitor_datasheet.pdf':'https://www.mouser.com/datasheet/3/76/1/GRM188R60G106ME47-01ZA.pdf',
 'jst_ph_battery_connector_datasheet.pdf':'https://www.jst-mfg.com/product/pdf/eng/ePH.pdf',
 'ti_tps63806_buck_boost_candidate_datasheet.pdf':'https://www.ti.com/lit/ds/symlink/tps63806.pdf',
 'murata_ferrite_bead_part_number_list.pdf':'https://www.murata.com/-/media/webrenewal/tool/library/common-pdf/static-model/component-list-fb-s-2504.ashx?cvid=20250523010505000000&la=en-us',
}
manifest=[]
for name,url in SOURCES.items():
    path=DEST/name
    try:
        if not path.exists():
            data=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=40).read()
            if not data.startswith(b'%PDF'):
                raise ValueError('Not a PDF')
            path.write_bytes(data)
        reader=PdfReader(path)
        text_path=ROOT/'verification/datasheet_text'/f'{path.stem}.txt'
        if not text_path.exists():
            text_path.write_text('\n'.join(f'\n--- PDF page {i+1} ---\n'+(p.extract_text() or '') for i,p in enumerate(reader.pages)),encoding='utf-8')
        manifest.append({'file':name,'url':url,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'pages':len(reader.pages),'access_date':'2026-10-03'})
        print(name,len(reader.pages),'pages')
    except Exception as e:
        manifest.append({'file':name,'url':url,'error':str(e)})
        print(name,str(e))
(DEST/'prism_integrated_datasheet_manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
