#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Copy the villa's photographs out of the WordPress media library and into this
repository, so the site stops depending on casalaceibacareyes.com once the
domain is pointed at GitHub Pages.

    python3 src/vendor_photos.py

Downloads every photo referenced in src/content.py into assets/img/villa/ and
reports what is missing. Run it, check the images are there, then set
PHOTO_BASE in src/content.py to "assets/img/villa/" and rebuild.

Runs in GitHub Actions too — see .github/workflows/vendor-photos.yml — because
GitHub's runners can reach the WordPress host even when a local machine cannot.
"""
import os
import re
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import content as C  # noqa: E402

OUT = os.path.join(ROOT, "assets", "img", "villa")
REMOTE = "https://casalaceibacareyes.com/storage/2025/09/compressed_"
UA = "Mozilla/5.0 (compatible; CasaLaCeibaSiteBuild/1.0)"

# Photographs that live somewhere other than the 2025 shoot folder — mostly the
# drone aerials, which are only in the older library.
SOURCES = {
    "DJI_0712": "https://casalaceibacareyes.com/storage/2022/12/DJI_0712.jpg",
    "DJI_0719": "https://casalaceibacareyes.com/storage/2022/12/DJI_0719.jpg",
    "DJI_0730": "https://casalaceibacareyes.com/storage/2022/12/DJI_0730.jpg",
    "DJI_0738": "https://casalaceibacareyes.com/storage/2022/12/DJI_0738.jpg",
    "DJI_0756": "https://casalaceibacareyes.com/storage/2022/12/DJI_0756.jpg",
    "DJI_0765": "https://casalaceibacareyes.com/storage/2022/12/DJI_0765.jpg",
    "DJI_0769": "https://casalaceibacareyes.com/storage/2022/12/DJI_0769.jpg",
    "DJI_0773": "https://casalaceibacareyes.com/storage/2022/12/DJI_0773.jpg",
    "TERRAZA-SUNSET":  "https://casalaceibacareyes.com/storage/2022/12/jpeg-optimizer-DSC_1592-scaled.jpg",
    "TERRAZA-DAYBEDS": "https://casalaceibacareyes.com/storage/2022/12/jpeg-optimizer-DSC_1596.jpg",
    "CORRIDOR-NIGHT":  "https://casalaceibacareyes.com/storage/2022/12/DSC_1670.jpg",
    "COAST-SUNSET":    "https://casalaceibacareyes.com/storage/2022/07/a-Primera-TOP-1-scaled.jpg",
}


def photo_names():
    """Every photo name used anywhere in the content file."""
    names = set()
    for s in C.SUITES:
        names.update(s["photos"])
    for b in C.HOUSE_BLOCKS:
        names.add(b["photo"])
    for b in C.BEACHES:
        names.add(b["photo"])
    for e in C.EXPERIENCES:
        names.add(e["photo"])
    for p in C.PAGES.values():
        names.add(p["hero"])
    # photos referenced straight from build.py (breaks, CTA bands, og images)
    build = open(os.path.join(HERE, "build.py"), encoding="utf-8").read()
    names.update(re.findall(r'C\.P\("([^"]+)"\)', build))
    return sorted(n for n in names if n)


def main():
    os.makedirs(OUT, exist_ok=True)
    names = photo_names()
    print("%d photographs referenced\n" % len(names))

    got, skipped, failed = 0, 0, []
    for n in names:
        dest = os.path.join(OUT, n + ".jpg")
        if os.path.exists(dest) and os.path.getsize(dest) > 1024:
            skipped += 1
            continue
        src = SOURCES.get(n, REMOTE + n + ".jpg")
        try:
            req = urllib.request.Request(src, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            if len(data) < 1024:
                raise ValueError("suspiciously small (%d bytes)" % len(data))
            with open(dest, "wb") as f:
                f.write(data)
            got += 1
            print("  ✓ %-42s %6.0f KB" % (n, len(data) / 1024))
            time.sleep(0.25)
        except Exception as e:                      # noqa: BLE001
            failed.append((n, str(e)))
            print("  ✗ %-42s %s" % (n, e))

    print("\ndownloaded %d · already present %d · failed %d" % (got, skipped, len(failed)))
    if failed:
        print("\nStill missing:")
        for n, e in failed:
            print("  %s — %s" % (n, e))
        return 1

    print("\nNext: set PHOTO_BASE in src/content.py to \"assets/img/villa/\"")
    print("then run python3 src/build.py and commit.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
