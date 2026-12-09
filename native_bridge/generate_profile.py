"""Generate a reviewable profile for the one analyzed executable; no game writes."""
import os
from pathlib import Path
import hashlib,json,sys
import pefile

root=Path(__file__).resolve().parent
target=Path(os.environ.get('WH3_GAME_DIR', r'C:\Program Files (x86)\Steam\steamapps\common\Total War WARHAMMER III'))/'Warhammer3.exe'
data=target.read_bytes()
# Patch 9.0.6 (Steam build 27229048). Direct native entries were matched
# against the saved 9.0.5 executable using normalized full-function instructions.
expected='1cc5f0d28af854586e1c66322954bab63b3ce08c3c3cf4121772cbe5a23c4b1e'
actual=hashlib.sha256(data).hexdigest()
if actual!=expected: raise SystemExit('Executable differs from analyzed version; profile not generated')
pe=pefile.PE(data=data,fast_load=True)
entries={
    'allocate':0x004d58f0,'release':0x0053f910,
    'destroy_cohort':0x02674f04,'construct_cohort':0x02667060,
    'append_cohort':0x02640c28,'prepare_character':0x026b4418,
    'observe_force':0x01c36b88,'initialize_cohort':0x02699754,
    'lookup_force':0x01c65fa0,'at_war':0x026b8dc0,
    'reinforcement_direction':0x02691068,
    'make_force_data':0x026681ac,'push_force_data':0x0263de70,'destroy_force_data':0x02674fcc,
    # Campaign UI entry points and the instruction storing campaign_ui+0x30.
    # The adapter separately guards the resolved global, listener vtable and handler.
    'open_battle_results':0x01cee480,'campaign_ui_store':0x01c2636e,
    # 1.1.7: 0x1428861d8(pending+0x178) rebuilds the per-client list of players who choose the results.
    'rebuild_choosers':0x028861d8,
    # 1.1.8: 0x141cee610(campaign_ui) opens popup_pre_battle when 0x1426e9474 holds.
    'open_pre_battle':0x01cee610,
}
manifest={'exe_sha256':actual,'image_size':pe.OPTIONAL_HEADER.SizeOfImage,
          'timestamp':pe.FILE_HEADER.TimeDateStamp,'functions':{}}
lines=['/* Generated from the exact analyzed Warhammer3.exe. Do not relax checks. */',
       '#ifndef CEB_NATIVE_PROFILE_H','#define CEB_NATIVE_PROFILE_H',
       f'#define CEB_EXPECTED_IMAGE_SIZE 0x{pe.OPTIONAL_HEADER.SizeOfImage:x}u',
       f'#define CEB_EXPECTED_TIMESTAMP 0x{pe.FILE_HEADER.TimeDateStamp:x}u',
       f'#define CEB_EXPECTED_SHA256 "{actual}"',
       'typedef struct { const char *name; unsigned long rva; unsigned char bytes[24]; } CebSignature;',
       'static const CebSignature ceb_signatures[] = {']
for name,rva in entries.items():
    off=pe.get_offset_from_rva(rva);sig=data[off:off+24]
    manifest['functions'][name]={'rva':hex(rva),'signature':sig.hex()}
    lines.append('    {"%s",0x%x,{%s}},'%(name,rva,','.join('0x%02x'%b for b in sig)))
lines+=['};','#endif','']
(root/'native_profile.h').write_text('\n'.join(lines),encoding='utf8')
(root/'native_profile.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf8')
print('Exact executable profile verified:',actual)
