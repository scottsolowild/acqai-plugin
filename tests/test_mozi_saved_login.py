"""The saved login opens for the member's own account, and no other.

This file is shared byte for byte with the acqai plugin repo's tests/, so
it imports only the transport pair.
"""
from __future__ import annotations

import json
import os
import stat
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import mozi_browser  # noqa: E402

COOKIES = {"cookies": [{"name": "session", "value": "tok"}], "origins": []}


class SavedLogin(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.state = Path(tmp.name) / "state" / "storage-state.json"
        patch = mock.patch.object(mozi_browser, "STATE_FILE", self.state)
        patch.start()
        self.addCleanup(patch.stop)

    def save(self, **kwargs):
        mozi_browser._save_storage_state(mock.Mock(**{
            "storage_state.return_value": COOKIES, **kwargs}))

    @unittest.skipIf(os.name == "nt", "Windows keeps no owner-only mode")
    def test_only_the_owner_can_read_it(self):
        self.state.parent.mkdir()
        self.state.write_text("{}")
        self.state.chmod(0o644)
        self.save()
        self.assertEqual(stat.S_IMODE(self.state.stat().st_mode), 0o600)
        self.assertEqual(json.loads(self.state.read_text()), COOKIES)

    def test_a_save_that_fails_keeps_the_login_already_there(self):
        self.save()
        self.save(**{"storage_state.side_effect": RuntimeError("closed")})
        self.assertEqual(json.loads(self.state.read_text()), COOKIES)
        self.assertEqual([p.name for p in self.state.parent.iterdir()],
                         ["storage-state.json"])


if __name__ == "__main__":
    unittest.main()
