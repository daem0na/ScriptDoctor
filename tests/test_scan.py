import tempfile
import unittest
from pathlib import Path
from scriptdoctor.cli import scan

class ScanTests(unittest.TestCase):
    def test_invalid_files(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p/'bad.json').write_text('{')
            (p/'bad.py').write_text('def broken(')
            self.assertEqual(len(scan(p)), 2)
    def test_manifest(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p/'fxmanifest.lua').write_text("fx_version 'cerulean'\ngame 'gta5'\nclient_script 'missing.lua'")
            self.assertEqual(len(scan(p)), 1)
    def test_valid(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d)/'good.json').write_text('{}')
            self.assertEqual(scan(d), [])
