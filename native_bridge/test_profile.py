"""Check the complete native profile against disk bytes; never starts the game."""
from pathlib import Path
import hashlib
import json
import os
import re
import struct
import unittest

import pefile

ROOT = Path(__file__).resolve().parent
GAME = Path(os.environ.get('WH3_GAME_DIR', r'C:\Program Files (x86)\Steam\steamapps\common\Total War WARHAMMER III'))


class ProfileTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = (GAME / 'Warhammer3.exe').read_bytes()
        cls.pe = pefile.PE(data=cls.data, fast_load=True)
        cls.profile = json.loads((ROOT / 'native_profile.json').read_text())
        cls.adapter = (ROOT / 'ceb_native_bridge.c').read_text()

    def macro(self, name):
        match = re.search(r'^#define\s+' + re.escape(name) + r'\s+(0x[0-9a-fA-F]+)u\b', self.adapter, re.M)
        self.assertIsNotNone(match, name)
        return int(match[1], 16)

    def at(self, rva, size):
        offset = self.pe.get_offset_from_rva(rva)
        return self.data[offset:offset + size]

    def test_exact_executable_identity(self):
        self.assertEqual(hashlib.sha256(self.data).hexdigest(), self.profile['exe_sha256'])
        self.assertEqual(self.pe.OPTIONAL_HEADER.SizeOfImage, self.profile['image_size'])
        self.assertEqual(self.pe.FILE_HEADER.TimeDateStamp, self.profile['timestamp'])

    def test_all_eighteen_native_entry_signatures(self):
        self.assertEqual(len(self.profile['functions']), 18)
        for name, entry in self.profile['functions'].items():
            with self.subTest(function=name):
                self.assertEqual(self.at(int(entry['rva'], 16), 24).hex(), entry['signature'])

    def test_campaign_ui_store_resolves_to_guarded_global(self):
        rva = int(self.profile['functions']['campaign_ui_store']['rva'], 16)
        raw = self.at(rva, 7)
        self.assertEqual(raw[:3], b'\x48\x89\x0d', 'Expected mov [rip+disp32], rcx')
        destination = rva + 7 + struct.unpack_from('<i', raw, 3)[0]
        self.assertEqual(destination, self.macro('CEB_CAMPAIGN_UI_GLOBAL_RVA'))

    def test_results_listener_points_to_guarded_handler(self):
        table = self.macro('CEB_RESULTS_LISTENER_VTABLE_RVA')
        handler = self.macro('CEB_RESULTS_HANDLER_RVA')
        pointer = struct.unpack('<Q', self.at(table + 8, 8))[0]
        self.assertEqual(pointer, self.pe.OPTIONAL_HEADER.ImageBase + handler)
        self.assertTrue(any(s.Characteristics & 0x20000000 and
                            s.VirtualAddress <= handler < s.VirtualAddress + s.Misc_VirtualSize
                            for s in self.pe.sections), 'Handler must be executable code')


if __name__ == '__main__':
    unittest.main(verbosity=2)
