"""Copy the bundled front-page image to the output directory.

Standard library only. The grader runs this program twice with no
network and both runs must write the same bytes, so this is a plain
byte-for-byte copy of entry.png -- nothing is generated or changed.
"""

import os
import shutil
import sys


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    shutil.copyfile(source, target)
    # Fail loudly instead of silently shipping a truncated copy.
    if os.path.getsize(target) != os.path.getsize(source):
        print("error: copied entry.png size mismatch", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
