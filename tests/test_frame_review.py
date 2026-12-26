import csv
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from review_video_frames import parse, index_video


class FrameLedgerTests(unittest.TestCase):
    def test_continuous_logbook(self):
        text = (ROOT/"docs/design/VIDEO_LOGBOOK.md").read_text(encoding="utf-8")
        rows = re.findall(r"dO3zWPFiaNk&t=(\d+)s\) to (\d\d):(\d\d) \| (\d+) \|",text)
        self.assertEqual([int(r[0]) for r in rows],list(range(0,2604,30)))
        self.assertEqual([60*int(m)+int(s) for _,m,s,_ in rows],list(range(30,2604,30))+[2604])
        self.assertEqual(sum(int(r[3]) for r in rows),1074)

    def test_gap_rejected(self):
        with self.assertRaises(ValueError):
            list(parse(["frame:0 pts:33 pts_time:0.1","frame:2 pts:50 pts_time:0.16"]))

    @unittest.skipUnless(shutil.which("ffmpeg"),"Only needed for local video review")
    def test_every_frame_even_when_identical(self):
        with tempfile.TemporaryDirectory() as folder:
            video = Path(folder)/"test pattern.mkv"
            subprocess.run(["ffmpeg","-loglevel","error","-f","lavfi","-i",
                            "color=gray:size=96x64:duration=1:rate=12","-c:v","ffv1",str(video)],check=True)
            ledger = index_video(video,"timeline",Path(folder))
            with ledger.open(encoding="utf-8",newline="") as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual([int(r["frame"]) for r in rows],list(range(12)))
            self.assertTrue(all(r["review_status"]=="unreviewed" for r in rows))
            with self.assertRaises(FileExistsError):
                index_video(video,"timeline",Path(folder))
