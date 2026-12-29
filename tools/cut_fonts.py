"""Cuts the two fonts for the small text down to one weight and the letters we could need: python cut_fonts.py <folder with the originals>. Needs fontTools.
The originals are at github.com/google/fonts, under ofl/, with all their weights in one file."""
import os, sys
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "fonts")
LETTERS = [*range(32, 127), *range(160, 384), 0x2013, 0x2014, 0x2018, 0x2019, 0x201C, 0x201D, 0x2026]
for name, source, axes in [("Nunito700", "Nunito", {"wght": 700}), ("Sono", "Sono", {"wght": 500, "MONO": 0})]:
    font = instancer.instantiateVariableFont(TTFont(os.path.join(sys.argv[1], source + ".ttf")), axes)
    o = subset.Options(layout_features=["kern", "mark", "ccmp"], hinting=False, name_IDs=["*"], notdef_outline=True)
    s = subset.Subsetter(o); s.populate(unicodes=LETTERS); s.subset(font); font.save(os.path.join(OUT, name + ".ttf"))
