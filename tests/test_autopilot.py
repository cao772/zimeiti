import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import zimeiti as z
import autopilot as a

class CycleTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.old=z.ROOT
        z.ROOT=Path(self.tmp.name)
    def tearDown(self):
        z.ROOT=self.old
        self.tmp.cleanup()
    def test_empty_feedback(self):
        self.assertEqual(a.feedback(),{})
    def test_demo_no_live_writes(self):
        with patch.object(z,"process",return_value=("demo",True)),patch.object(z,"publish") as pub,patch.object(z,"archive") as arch:
            r=a.run(z.DEFAULT|{"live_publish":True,"auto_publish_approved":True,"drive_remote":"dummy:"},True)
        self.assertEqual(r["generated"],["demo"])
        pub.assert_not_called()
        arch.assert_not_called()
    def test_collect_error_visible(self):
        with patch.object(z,"collect",side_effect=RuntimeError("private secret")):
            r=a.run(z.DEFAULT)
        self.assertEqual(r["errors"],[{"stage":"collect","error":"RuntimeError"}])
        self.assertNotIn("private secret",str(r))
