import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import zimeiti as z

class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.old=z.ROOT
        z.ROOT=Path(self.tmp.name)
    def tearDown(self):
        z.ROOT=self.old
        self.tmp.cleanup()
    def fixture(self, demo=False):
        topic=dict(z.DEMO)
        if not demo: topic["source"]="github"
        def fake_render(p,d,c):
            (p/"video.mp4").write_bytes(b"video")
            (p/"cover.jpg").write_bytes(b"cover")
        with patch.object(z,"render",fake_render):
            i,new=z.process(topic,z.DEFAULT,True)
        self.assertTrue(new)
        return i,topic
    def test_dedup(self):
        i,t=self.fixture()
        self.assertEqual(z.process(t,z.DEFAULT,True),(i,False))
        self.assertEqual(z.status()[0]["state"],"review")
    def test_demo_not_approvable(self):
        i,_=self.fixture(True)
        with self.assertRaises(ValueError): z.approve(i)
    def test_live_disabled(self):
        i,_=self.fixture()
        with self.assertRaises(ValueError): z.publish(i,z.DEFAULT)
    def test_digest_change(self):
        i,_=self.fixture()
        z.approve(i)
        (z.jobpath(i)/"video.mp4").write_bytes(b"changed")
        with self.assertRaises(ValueError):
            z.publish(i,z.DEFAULT|{"live_publish":True,"publisher_command":["fake"]})
    def test_unknown_not_replayed(self):
        i,_=self.fixture()
        z.approve(i)
        c=z.DEFAULT|{"live_publish":True,"publisher_command":["fake"]}
        with patch.object(z.subprocess,"run",side_effect=TimeoutError()):
            with self.assertRaises(RuntimeError): z.publish(i,c)
        self.assertEqual(z.status()[0]["state"],"unknown")
        with self.assertRaises(ValueError): z.publish(i,c)
    def test_receipt(self):
        i,_=self.fixture()
        z.approve(i)
        c=z.DEFAULT|{"live_publish":True,"publisher_command":["fake"]}
        with patch.object(z.subprocess,"run") as mock:
            mock.return_value.stdout=json.dumps({"status":"submitted","platform_id":"test-only"})
            z.publish(i,c)
        self.assertEqual(z.status()[0]["state"],"submitted")
    def test_invalid_id(self):
        with self.assertRaises(ValueError): z.jobpath("../secret")

if __name__=="__main__": unittest.main()
