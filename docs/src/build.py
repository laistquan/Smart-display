# -*- coding: utf-8 -*-
"""Build the user manual DOCX (pre-Word) from the content modules."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from docx_helpers import Manual, update_fields_on_open  # noqa: E402
from content_front import cover, front_matter  # noqa: E402
from content_ch1_7 import chapters_1_to_7  # noqa: E402
from content_ch8_13 import chapters_8_to_13  # noqa: E402
from content_appendix import appendices  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.abspath(os.path.join(HERE, "..", "assets"))
OUT_DIR = os.path.abspath(os.path.join(HERE, "..", "build"))
RAW = os.path.join(OUT_DIR, "manual-raw.docx")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    m = Manual(ASSETS)

    # Section 1: cover (no header / footer / page number)
    cover(m)

    # Section 2: front matter with roman page numbers
    m.new_section(fmt="lowerRoman", start=1, header=True, footer=True)
    front_matter(m)

    # Section 3: body with arabic page numbers restarting at 1
    m.new_section(fmt="decimal", start=1, header=True, footer=True)
    chapters_1_to_7(m)
    chapters_8_to_13(m)
    appendices(m)

    update_fields_on_open(m.doc)
    m.save(RAW)
    print("saved", RAW)


if __name__ == "__main__":
    main()
