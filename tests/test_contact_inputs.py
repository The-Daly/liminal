import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import drop_contact


class ContactInputsTest(unittest.TestCase):
    def test_import_requires_checked_atlas_and_matching_sources(self):
        item = "weapon_ld_ak103"
        with tempfile.TemporaryDirectory() as folder, patch.object(drop_contact, "KEYS", (item,)):
            saved = Path(folder)
            (saved / "FieldGuns").mkdir()
            (saved / "Models").mkdir()
            body, mag = drop_contact.sources(saved, item)
            body.write_bytes(b"body")
            mag.write_bytes(b"mag")
            atlas = saved / "T_LD_DropContact.png"
            atlas.write_bytes(b"atlas")
            with self.assertRaisesRegex(RuntimeError, "--check"):
                drop_contact.verify_contacts(saved)
            stamp = saved / "DropContact.checked.json"
            stamp.write_text(json.dumps(drop_contact.contact_inputs(saved)))
            drop_contact.verify_contacts(saved)
            replacement = saved / "Models" / mag.name
            replacement.write_bytes(b"updated magazine")
            with self.assertRaisesRegex(RuntimeError, "--check"):
                drop_contact.verify_contacts(saved)
            replacement.write_bytes(mag.read_bytes())
            drop_contact.verify_contacts(saved)
            atlas.write_bytes(b"different atlas")
            with self.assertRaisesRegex(RuntimeError, "--check"):
                drop_contact.verify_contacts(saved)
