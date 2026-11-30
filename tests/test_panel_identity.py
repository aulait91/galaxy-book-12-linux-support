# SPDX-License-Identifier: GPL-2.0-only
"""Exercise the panel allowlist with synthetic EDIDs. No device is opened."""

import hashlib
import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch


source = Path(__file__).resolve().parents[1] / "modules" / "brightness" / "panel.py"
spec = importlib.util.spec_from_file_location("panel", source)
panel = importlib.util.module_from_spec(spec)
spec.loader.exec_module(panel)


def checksum(edid):
    edid[127] = -sum(edid[:127]) % 256
    return bytes(edid)


class PanelIdentityTest(unittest.TestCase):
    def setUp(self):
        self.edid = bytearray(128)
        self.edid[:8] = bytes.fromhex("00ffffffffffff00")
        self.edid[8:12] = panel.PANEL_ID
        self.edid[19] = 4
        self.edid[54:58] = bytes.fromhex("000000ff")
        self.model = hashlib.sha256(self.edid).hexdigest()

    def test_same_model_with_different_unit_fields(self):
        self.edid[12:18] = b"ABCDEF"
        self.edid[59:72] = b"SERIAL PLACEH"
        with patch.object(panel, "PANEL_FINGERPRINT", self.model):
            self.assertTrue(panel.matches_panel(checksum(self.edid)))

    def test_unknown_model_revision_rejected(self):
        self.edid[19] = 3
        with patch.object(panel, "PANEL_FINGERPRINT", self.model):
            self.assertFalse(panel.matches_panel(checksum(self.edid)))

    def test_unknown_panel_id_rejected(self):
        self.edid[8] ^= 1
        with patch.object(panel, "PANEL_FINGERPRINT", hashlib.sha256(self.edid).hexdigest()):
            self.assertFalse(panel.matches_panel(checksum(self.edid)))

    def test_bad_checksum_and_extensions_rejected(self):
        with patch.object(panel, "PANEL_FINGERPRINT", self.model):
            self.assertFalse(panel.matches_panel(self.edid))
            self.edid[126] = 1
            self.assertFalse(panel.matches_panel(checksum(self.edid)))
            self.assertFalse(panel.matches_panel(checksum(self.edid) + bytes(128)))


if __name__ == "__main__":
    unittest.main()
