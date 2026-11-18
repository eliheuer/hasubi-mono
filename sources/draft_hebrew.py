"""Prepare editable Hebrew studies from the pinned OFL donor UFOs."""
import argparse
from pathlib import Path
import shutil
import subprocess

from fontTools.pens.transformPen import TransformPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.svgPathPen import SVGPathPen
import ufoLib2

REV = "56bcca3f2c1e4cb19458954f0e2bb4635960df91"
OUT = Path("output/hebrew-pilot/ofl-study")


def study(upstream, weight):
    donor = ufoLib2.Font.open(upstream / f"sources/CascadiaCode-{weight}.ufo")
    by_code = {cp: g for g in donor for cp in g.unicodes if 0x5D0 <= cp <= 0x5EA}
    font = ufoLib2.Font()
    font.info.familyName = "Hasubi Hebrew Study"
    font.info.styleName = weight
    font.info.unitsPerEm = 1000
    font.info.copyright = donor.info.copyright
    font.info.openTypeNameLicense = (upstream / "LICENSE").read_text()
    for cp in range(0x5D0, 0x5EB):
        src = by_code[cp]
        assert src.width == 1200
        glyph = font.newGlyph(src.name)
        glyph.width, glyph.unicodes = 512, [cp]
        outline = DecomposingRecordingPen(donor)
        src.draw(outline)
        sx, sy = 512 / src.width, 552 / 1200
        outline.replay(TransformPen(glyph.getPen(), (sx, 0, 0, sy, 0, 0)))
        for a in src.anchors:
            glyph.appendAnchor(dict(name=a.name, x=a.x*sx, y=a.y*sy))
    font.save(OUT / f"HasubiHebrewStudy-{weight}.ufo", overwrite=True)
    return font


def proof(font):
    defs, uses = [], []
    for g in font:
        pen = SVGPathPen(font)
        g.draw(pen)
        defs.append(f'<path id="u{g.unicode}" d="{pen.getCommands()}"/>')
    def line(word, right, baseline, scale):
        for i, char in enumerate(word, 1):
            if char != " ":
                x = right - i*512*scale
                uses.append(f'<use href="#u{ord(char)}" transform="translate({x} {baseline}) scale({scale} {-scale})"/>')
    line("אבומש", 1040, 232, .33)
    line("אבא שוב מבוא שלום עולם", 1040, 360, .085)
    line("אבגדהוזחטיךכלםמןנסעףפץצקרשת", 1040, 432, .069)
    line("אבא שוב מבוא שלום עולם", 1040, 493, .034)
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="1130" height="548" viewBox="0 0 1130 548">'
           '<rect width="1130" height="548" fill="#faf9f5"/>'
           '<text x="55" y="27" font-family="sans-serif" font-size="20">Hasubi Hebrew study / Regular</text>'
           '<defs>'+''.join(defs)+'</defs><g fill="#191918">'+''.join(uses)+'</g></svg>')
    (OUT / "regular.svg").write_text(svg)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("upstream", type=Path)
    upstream = parser.parse_args().upstream.resolve()
    rev = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=upstream, text=True).strip()
    if rev != REV or subprocess.check_output(["git", "status", "--porcelain"], cwd=upstream):
        parser.error(f"Use an unmodified microsoft/cascadia-code checkout at {REV}")
    OUT.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(upstream / "LICENSE", OUT / "OFL.txt")
    (OUT / "CREDITS.txt").write_text(f"Hebrew by Liron Lavi Turkenich for Cascadia Code.\n"
        f"Copyright Microsoft Corporation. SIL OFL 1.1. See OFL.txt.\n"
        f"Source: https://github.com/microsoft/cascadia-code/tree/{REV}\n"
        "Study adaptation: widths and x coordinates fitted to 512 units; y scaled by 552/1200.\n")
    proof(study(upstream, "Regular"))
    study(upstream, "Bold")
