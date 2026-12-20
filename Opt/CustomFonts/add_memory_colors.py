#!/usr/bin/env python3
"""Restore U+E011's black-and-white layers after exporting CustomJetBrains from FontForge."""

import argparse
from pathlib import Path

from fontTools.colorLib.builder import buildCOLR, buildCPAL
from fontTools.ttLib import TTFont


def add_memory_colors(font):
    font["COLR"] = buildCOLR(
        {"MemoryHead": [("MemoryHead.white", 0), ("MemoryHead", 1)]},
        version=0,
        glyphMap=font.getReverseGlyphMap(),
    )
    font["CPAL"] = buildCPAL([[(1.0, 1.0, 1.0, 1.0), (0.0, 0.0, 0.0, 1.0)]])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("font", type=Path, help="exported TrueType font to update")
    args = parser.parse_args()
    with TTFont(args.font, recalcBBoxes=False, recalcTimestamp=False) as font:
        add_memory_colors(font)
        font.save(args.font)


if __name__ == "__main__":
    main()
