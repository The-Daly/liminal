"""Index every decoded frame of a locally provided review copy, without saving media."""
import argparse
import csv
from decimal import Decimal
from pathlib import Path
import re
import subprocess
from tempfile import NamedTemporaryFile

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {"timeline": "dO3zWPFiaNk", "footage3": "acdYs9tPLko"}
STATS = ("YLOW", "YAVG", "YHIGH", "SATAVG", "YDIF", "score")
HEADER = re.compile(r"frame:(\d+)\s+pts:(-?\d+)\s+pts_time:(\S+)")


def parse(lines):
    record = None
    index = 0
    previous = None
    for line in lines:
        if line.startswith("frame:"):
            match = HEADER.match(line)
            if not match or int(match[1]) != index:
                raise ValueError(f"Missing frame index or timestamp at {index}")
            timestamp = Decimal(match[3])
            if previous is not None and timestamp < previous:
                raise ValueError(f"Nonmonotone presentation time at {index}")
            if record is not None:
                yield record
            record = dict(frame=index, pts=match[2], seconds=match[3])
            previous = timestamp
            index += 1
        elif record is not None and line.startswith("lavfi."):
            field, _, value = line.strip().partition("=")
            name = field.split(".")[-1]
            if name in STATS:
                record[name] = float(value)
    if record is None:
        raise ValueError("No video frames decoded")
    yield record


def index_video(path, source, destination):
    if not path.is_file():
        raise FileNotFoundError(path)
    destination.mkdir(parents=True,exist_ok=True)
    out = destination / (SOURCES[source]+"-frames.csv")
    if out.exists():
        raise FileExistsError(f"Preserve previous review: {out}")
    # Do not convert VFR to a fixed frame rate. PTS and ties are kept verbatim;
    # the 8-bit conversion is for relative signal measurements, not HDR grading.
    command = ["ffmpeg","-nostdin","-loglevel","error","-xerror","-copyts",
               "-i",str(path.resolve()),"-map","0:v:0","-an","-sn","-dn",
               "-vf","format=yuv420p,signalstats,scdet,metadata=mode=print:file=-",
               "-fps_mode","passthrough","-f","null","-"]
    tmp = NamedTemporaryFile("w",encoding="utf-8",newline="",dir=destination,delete=False)
    try:
        with tmp, subprocess.Popen(command,stdout=subprocess.PIPE,text=True) as proc:
            writer = csv.DictWriter(tmp,fieldnames=("frame","pts","seconds","log_window_s",
                                    *STATS,"review_status","picture_notes","game_check"))
            writer.writeheader()
            for row in parse(proc.stdout):
                if not set(STATS).issubset(row):
                    raise ValueError(f"Incomplete signal statistics for frame {row['frame']}")
                if not row["frame"]:
                    origin = Decimal(row["seconds"])
                elapsed = Decimal(row["seconds"]) - origin
                row["log_window_s"] = int(elapsed//30)*30
                row["review_status"] = "unreviewed"
                writer.writerow(row)
            if proc.wait():
                raise RuntimeError("Decode failure. No partial index published.")
        Path(tmp.name).rename(out)
    finally:
        Path(tmp.name).unlink(missing_ok=True)
    return out


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source",choices=SOURCES)
    cli.add_argument("local_file",type=Path)
    args = cli.parse_args()
    print(index_video(args.local_file,args.source,ROOT/"Saved"/"VideoReview"))
