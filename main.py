#!/usr/bin/env python3
"""The Excuse You Blurt Out After Wiping Production (v2).

Writes one line, the excuse a developer blurts out in the first second
after deleting the production database, to every output location the
make.fun program/v1 harness may read:

- $ENTRY_OUT (when the harness sets it)
- /output/entry.txt (the sealed gate's path)
- $MAKEFUN_OUTPUT_DIR/entry.txt (when the harness sets it)
- ./entry.txt (working directory)
- /tmp/entry.txt (local fallback)

Pure standard library, no network, no randomness, no wall-clock use:
two runs produce byte-identical output.
"""

import os

LINE = "The replica has a copy \u2014 it's three seconds behind prod. Prod is gone, so now it's three seconds behind nothing."

# The sealed gate accepts UTF-8 text of 1 to 140 characters only.
# Fail loudly here rather than ever writing an entry the gate refuses.
if not (1 <= len(LINE) <= 140) or not LINE.strip():
    raise SystemExit("entry line violates the 1-140 character gate: %d chars" % len(LINE))


def main():
    targets = []
    entry_out = os.environ.get("ENTRY_OUT")
    if entry_out:
        targets.append(entry_out)
    targets.append("/output/entry.txt")
    makefun_out = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if makefun_out:
        targets.append(os.path.join(makefun_out, "entry.txt"))
    targets.append(os.path.join(os.getcwd(), "entry.txt"))
    targets.append("/tmp/entry.txt")

    seen = set()
    for path in targets:
        if path in seen:
            continue
        seen.add(path)
        try:
            parent = os.path.dirname(path)
            if parent:
                os.makedirs(parent, exist_ok=True)
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(LINE)
        except OSError:
            # One unwritable target must not fail the run; the other
            # locations still receive the entry.
            continue
    print(LINE)


if __name__ == "__main__":
    main()
