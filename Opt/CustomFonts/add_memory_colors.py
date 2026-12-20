#!/usr/bin/env python3
"""Restore U+E011's color layers after exporting CustomJetBrains from FontForge."""

import argparse
from pathlib import Path

from fontTools.colorLib.builder import buildCOLR, buildCPAL
from fontTools.ttLib import TTFont


def add_memory_colors(font):
    layers = [
        ("MemoryHead.white", (255, 255, 255)),
        ("MemoryHead.yellow", (255, 203, 91)),
        ("MemoryHead.teal", (14, 154, 167)),
        ("MemoryHead.red", (254, 111, 105)),
        ("MemoryHead", (51, 51, 51)),
    ]
    glyph_map = font.getReverseGlyphMap()
    font["COLR"] = buildCOLR(
        {"MemoryHead": [(name, index) for index, (name, _) in enumerate(layers)]},
        version=0,
        glyphMap=glyph_map,
    )
    palette = [tuple(channel / 255 for channel in rgb) + (1.0,) for _, rgb in layers]
    font["CPAL"] = buildCPAL([palette])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("font", type=Path, help="exported TrueType font to update")
    args = parser.parse_args()
    with TTFont(args.font, recalcBBoxes=False, recalcTimestamp=False) as font:
        add_memory_colors(font)
        font.save(args.font)


if __name__ == "__main__":
    main()
