"""Preserve the working gameplay and reject reuse of an existing release number."""
from pathlib import Path
import hashlib,json,subprocess,unittest,shutil
ROOT=Path(__file__).resolve().parent
BACKUP=ROOT.parent/'backups/before_release_1_1'
WORKING=ROOT.parent/'backups/triage_2026-10-23_before_ui_fix'
VERSION=json.loads((ROOT/'VERSION.json').read_text())['version']
NODE=shutil.which('node') or str(Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe')
def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()
class ReleaseTests(unittest.TestCase):
    def build(self):
        return subprocess.run([str(NODE),str(ROOT/'build_pack.cjs')],capture_output=True,text=True)
    @unittest.skipUnless(VERSION=='1.1','The exact base comparison applies to release 1.1 only')
    def test_gameplay_source_matches_the_user_verified_base(self):
        current=(ROOT/'campaign_bridge.lua').read_text();previous=(WORKING/'campaign_bridge.lua').read_text()
        current=current[current.index('local ceb = {'):];previous=previous[previous.index('local ceb = {'):]
        previous=previous.replace('0.1.1-experimental',VERSION)
        current=current.replace('title:SetStateText((s.sp and T.sp_title or T.title) .. " - v" .. self.version, "")',
                                'title:SetStateText(s.sp and T.sp_title or T.title, "")')
        self.assertEqual(current,previous)
        for name in ['bridge_core.c','ceb_native_bridge.c','network.inc.lua','native_gameplay.inc.lua','lifecycle.inc.lua']:
            reference=WORKING if name=='network.inc.lua' else BACKUP
            self.assertEqual((ROOT/name).read_bytes(),(reference/name).read_bytes(),name)
    def test_same_version_cannot_package_different_content(self):
        script=ROOT/'campaign_bridge.lua';original=script.read_bytes()
        pack=ROOT/'dist/coop_event_battles.pack';before=digest(pack)
        try:
            script.write_bytes(original+b'\n-- simulated changed shipping content\n')
            result=self.build()
            self.assertNotEqual(result.returncode,0)
            self.assertIn('already assigned to different content',result.stderr)
            self.assertEqual(digest(pack),before)
        finally: script.write_bytes(original)
    def test_native_source_change_requires_recompilation(self):
        header=ROOT/'bridge_core.h';original=header.read_bytes()
        try:
            header.write_bytes(original+b'\n')
            result=self.build()
            self.assertNotEqual(result.returncode,0)
            self.assertIn('DLL is stale',result.stderr)
        finally: header.write_bytes(original)
if __name__=='__main__': unittest.main(verbosity=2)
