#!/usr/bin/env python3
"""WP3 · Run every WP3 step in order (works with the Run button of VS Code too).

    python3 attacks/run_wp3.py

If the WP1 extract or the WP2 releases are missing, it builds them first.
"""

from __future__ import annotations

import os
import runpy
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

STEPS = [
    "attacks/external_register.py",
    "attacks/linkage.py",
    "attacks/homogeneity.py",
    "attacks/differencing.py",
    "attacks/output_rule.py",
    "attacks/release_register.py",
    "attacks/risk_table.py",
]


def run(script, argv=()):
    path = os.path.join(ROOT, script)
    print("\n" + "=" * 78 + "\n  " + script + "\n" + "=" * 78)
    old = sys.argv
    sys.argv = [path, *argv]
    try:
        runpy.run_path(path, run_name="__main__")
    finally:
        sys.argv = old


def main():
    t0 = time.time()
    os.chdir(ROOT)
    if not os.path.exists(os.path.join(ROOT, "outputs", "extract_minimised.csv")):
        run("analysis/build_extract.py")
    if not os.path.exists(os.path.join(ROOT, "release", "logs", "R-k10.json")):
        run("release/build_releases.py")
    if not os.path.exists(os.path.join(ROOT, "outputs", "utility_table.csv")):
        run("analysis/utility.py")
    for s in STEPS:
        run(s)
    print("\n  WP3 done in %.1f s. Tables in outputs/wp3_*.md" % (time.time() - t0))


if __name__ == "__main__":
    main()
