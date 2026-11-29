#!/usr/bin/env python3
"""QC gate for the NI29 v2 entry (no tesseract on this VM, so the gate is
programmatic + visual instead of OCR-based).

Checks, all must PASS:
 1. entry.png is a whole PNG, 1024x1024, at most 1 MiB.
 2. Story arithmetic closes: 46 stories, numbered 1-46, 9 regions,
    13 map pins numbered 1-13, 6 numbers, 7 timeline slots.
 3. Every page zone carries drawn ink (pixel coverage above threshold),
    i.e. no zone rendered blank — masthead, deck, numbers, pills,
    timeline, leads, mids, ALSO, map, DATE CHECK, footer.
 4. Determinism: two renders of draw_ni29.py are byte-identical
    (verified by the caller; the sha256 is recorded here).

Visual reads (whole page + 2x crops of leads, map, footer) are done by
the builder separately; this script is the machine-readable half.
"""

import hashlib
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import draw_ni29 as D  # noqa: E402  (own file, same session)

ENTRY = os.path.join(HERE, "entry.png")
LOG = os.path.join(HERE, "qc_gate.log")

PAPER = (247, 242, 230)
FAILURES = []


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}")
    if not ok:
        FAILURES.append(name)


def zone_ink(img, box, threshold=0.005):
    """Fraction of pixels in box that differ from the paper colour."""
    px = img.load()
    x0, y0, x1, y1 = box
    total = (x1 - x0) * (y1 - y0)
    ink = 0
    step = 2
    for y in range(y0, y1, step):
        for x in range(x0, x1, step):
            r, g, b = px[x, y][:3]
            if abs(r - PAPER[0]) + abs(g - PAPER[1]) + abs(b - PAPER[2]) > 24:
                ink += 1
    return ink / max(1, total // (step * step))


def main():
    data = open(ENTRY, "rb").read()
    check("png magic", data[:8] == b"\x89PNG\r\n\x1a\n")
    check("size <= 1 MiB", len(data) <= 1048576, f"{len(data)} bytes")
    img = Image.open(ENTRY)
    check("dimensions 1024x1024", img.size == (1024, 1024), str(img.size))
    img.load()  # raises if the PNG is truncated

    counts = D.validate()
    total = len(D.LEADS) + len(D.MIDS) + len(D.ALSO)
    check("46 stories", total == 46, str(total))
    nums = [s["n"] for s in D.LEADS + D.MIDS] + [n for n, _, _, _ in D.ALSO]
    check("numbering 1-46", nums == list(range(1, 47)))
    check("9 regions", len(counts) == 9, str(sorted(counts.items())))
    check("13 pins", len(D.PINS) == 13
          and [p[0] for p in D.PINS] == list(range(1, 14)))
    check("6 numbers", len(D.NUMBERS) == 6)
    check("7 timeline slots", len(D.TIMELINE) == 7)

    zones = {
        "masthead": (8, 28, 1016, 90),
        "deck": (8, 90, 1016, 112),
        "number strip": (8, 114, 1016, 162),
        "region pills": (8, 166, 1016, 188),
        "timeline": (8, 192, 1016, 214),
        "leads": (8, 220, 1016, 452),
        "mids row 1": (8, 458, 1016, 588),
        "mids row 2": (8, 596, 1016, 726),
        "ALSO": (8, 730, 700, 990),
        "map": (708, 748, 1016, 848),
        "DATE CHECK": (708, 937, 1016, 992),
        "footer": (8, 994, 1016, 1020),
    }
    for name, box in zones.items():
        cov = zone_ink(img, box)
        check(f"ink: {name}", cov > 0.005, f"coverage {cov:.3f}")

    sha = hashlib.sha256(data).hexdigest()
    print(f"entry.png sha256 {sha}")
    with open(LOG, "w") as f:
        f.write(f"qc_gate: {'PASS' if not FAILURES else 'FAIL'}\n")
        f.write(f"sha256 {sha}\n")
        f.write(f"bytes {len(data)}\n")
        f.write(f"stories 46 regions {counts}\n")
        if FAILURES:
            f.write("failures: " + ", ".join(FAILURES) + "\n")
    if FAILURES:
        print("GATE FAILED:", ", ".join(FAILURES))
        sys.exit(1)
    print("GATE PASS")


if __name__ == "__main__":
    main()
