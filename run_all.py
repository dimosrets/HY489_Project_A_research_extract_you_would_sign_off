#!/usr/bin/env python3
"""Reproduce every number of the project, from a fresh clone, in one command.

    python run_all.py

Works with the Run button of VS Code too. Runs, in order:

  WP1  analysis/build_extract.py     minimised extract from the Lab 1 cohort
       request/score_request.py      Five Safes score of the request
       analysis/yardstick.py         the researchers' answer on the original
  WP2  release/build_releases.py     the candidate releases, logs, risk tables
  WP1  analysis/utility.py           how far each release moves the answer
  WP3  attacks/run_wp3.py            register, attacks, output rule, release
                                     register, risk and utility table
  R3   regulatory/r3_classify.py     MDR Rule 11 / AI Act Art. 6 with the Week 12 trees
  R2   regulatory/r2_label.py        Art. 77 description and Art. 78 label, Week 11 catalogue

Every step runs as its own Python process, exactly as if typed by hand, and
the script stops at the first step that fails.
"""

from __future__ import annotations

import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))

STEPS = [
    ("WP1", "analysis/build_extract.py"),
    ("WP1", "request/score_request.py"),
    ("WP1", "analysis/yardstick.py"),
    ("WP2", "release/build_releases.py"),
    ("WP1", "analysis/utility.py"),
    ("WP3", "attacks/run_wp3.py"),
    ("R3", "regulatory/r3_classify.py"),
    ("R2", "regulatory/r2_label.py"),
]


def main():
    t0 = time.time()
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    for wp, script in STEPS:
        print("\n" + "#" * 78 + "\n#  %s · %s\n" % (wp, script) + "#" * 78, flush=True)
        done = subprocess.run([sys.executable, os.path.join(ROOT, script)], cwd=ROOT, env=env)
        if done.returncode != 0:
            sys.exit("\n  STOPPED: %s failed (exit code %d)." % (script, done.returncode))
    print("\n  All steps done in %.1f s. Every table is in outputs/." % (time.time() - t0))


if __name__ == "__main__":
    main()
