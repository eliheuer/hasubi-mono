"""Render the fgtools proof with Hasubi's Arabic mark and joining tables."""
import runpy
from argparse import ArgumentParser
import unicodedata
from itertools import chain
from pathlib import Path

from fgtools import media, project
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.transformPen import TransformPen


def draw_marks(sheet, job):
    """Set the mark columns one layout unit inside each two-module cell."""
    marks = [
        ("Fatha", "َ"), ("Damma", "ُ"), ("Kasra", "ِ"), ("Sukun", "ْ"),
        ("Shadda", "ّ"), ("Fathatan", "ً"), ("Dammatan", "ٌ"), ("Kasratan", "ٍ"),
        ("Shadda a", "َّ"), ("Shadda i", "ِّ"),
    ]
    marks = [(name, mark) for name, mark in marks if job.type.covers(mark)]
    bases = [letter for letter in "ابحسصطعفكلمه" if job.type.covers(letter)]
    if not bases or not marks:
        return "the font has no Arabic marks or bases"

    rows = (sheet.rows - 2) // 2
    columns = sheet.cols // 2
    inset = sheet.grid["unit"] / sheet.grid["module"]
    for weight in sorted({job.type.low, job.type.high}):
        for first_mark in range(0, len(marks), columns):
            for first_base in range(0, len(bases), rows):
                page_bases = bases[first_base:first_base + rows]
                sheet.page()
                sheet.header(job.family, "Arabic marks", f"Wght {weight:g}", sheet.size(64), job.stamp)
                for col, (name, mark) in enumerate(marks[first_mark:first_mark + columns]):
                    sheet.label(name, 2 * col + inset, 1, drop=0)
                    for row, base in enumerate(page_bases):
                        sheet.text(base + mark, 2 * col + inset, 2.5 + 2 * row, 64, weight)
                for row in range(len(page_bases) + 1):
                    sheet.rule(2 + 2 * row)


def glyph_path(font, item):
    """Replace one shaped text item with the same ink drawn from the font file."""
    _, origin, baseline, size, weight, color, _, text = item
    font.font.set_variations({"wght": weight})
    buffer = font.hb.Buffer()
    buffer.add_str(text)
    buffer.guess_segment_properties()
    font.hb.shape(font.font, buffer)
    pen = RecordingPen()
    scale = size / font.upm
    for info, pos in zip(buffer.glyph_infos, buffer.glyph_positions):
        transform = (scale, 0, 0, -scale,
                     origin + scale * pos.x_offset, baseline - scale * pos.y_offset)
        font.font.draw_glyph_with_pen(info.codepoint, TransformPen(pen, transform))
        origin += pos.x_advance * scale
        baseline -= pos.y_advance * scale
    verbs = {"moveTo": "M", "lineTo": "L", "qCurveTo": "Q", "curveTo": "C", "closePath": "Z"}
    commands = [(verbs[verb], *chain.from_iterable(points)) for verb, points in pen.value]
    return "path", 0, color, commands


def draw(sheet, job):
    if sheet.name == "hasubi-marks":
        return draw_marks(sheet, job)
    # Use fgtools' exact joining strings and cell geometry. Its PDF renderer can
    # select a system font for a cluster containing an unencoded join control.
    table = runpy.run_path(str(media.DEFAULTS / "proofs" / "arabic-joining.py"))
    skipped = table["draw"](sheet, job)
    for page in sheet.pages:
        for index, item in enumerate(page["items"]):
            if item[0] == "text" and any(unicodedata.bidirectional(c) == "AL" for c in item[-1]):
                page["items"][index] = glyph_path(job.type, item)
    return skipped


def add_review_grid(sheet):
    (x, y), (cols, rows), step = (sheet.grid[key] for key in ("origin", "live", "module"))
    right, bottom = x + cols * step, y + rows * step
    red = (220, 45, 45)
    lines = [("line", x + col * step, y, x + col * step, bottom, 1, red)
             for col in range(cols + 1)]
    lines.extend(("line", x, y + row * step, right, y + row * step, 1, red)
                 for row in range(rows + 1))
    for page in sheet.pages:
        page["items"].extend(lines)


def review_book(layout, brand, job, pages, overrides, edition):
    colors = media.brand_colors(brand)
    canvas = media.canvases()["page"]
    units = media.project_layout(layout)
    sheets = []
    for page in pages:
        name = overrides.get(page, page)
        script = media.DEFAULTS / "proofs" / f"{name}.py"
        table = {"script": script} if script.is_file() else brand["format"][name]
        sheet, reason = media.compose(table, job, canvas, units, colors, name)
        if sheet is None:
            print(f"{page}: {reason}")
            continue
        if sheet.faults:
            raise SystemExit("\n".join(sheet.faults))
        sheets.append(sheet)
    if not sheets:
        raise SystemExit("No requested pages could be rendered.")
    directory = layout.root / "output" / "proof"
    directory.mkdir(parents=True, exist_ok=True)
    for suffix in ("", "-grid"):
        if suffix:
            for sheet in sheets:
                add_review_grid(sheet)
        output = directory / f"{edition}-proof{suffix}.pdf"
        result = media.run_plotter(layout, sheets, output)
        if result.returncode or not output.is_file():
            raise SystemExit(f"DesignBot failed for {output.name}: {result.stdout}{result.stderr}")
        print(f"{output.relative_to(layout.root)}  {sum(len(sheet.pages) for sheet in sheets)} pages")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--suite", action="store_true")
    parser.add_argument("pages", nargs="*")
    args = parser.parse_args()
    layout = project.load()
    brand = media.load_brand(layout)
    font, facts = media.font_type(layout)
    job = media.make_job(layout, brand, font, facts)
    # book() loads a built-in page by name, or a project format by its script.
    overrides = {"arabic-marks": "hasubi-marks", "arabic-joining": "hasubi-joining"}
    for name in overrides.values():
        brand["format"][name] = {"script": Path(__file__)}
    selected = media.pages(media.PROOF, args.pages)
    if args.suite:
        # The compact edition samples text, spacing and weight. The full edition
        # also includes character inventory, interpolation and the Arabic tables.
        compact = ["release", "sizes", "reading", "spacing", "weights"]
        for edition, pages in (("print", selected if args.pages else compact), ("full", selected)):
            review_book(layout, brand, job, pages, overrides, edition)
        return
    pages = [overrides.get(page, page) for page in selected]
    media.book(layout, brand, job, media.project_layout(layout), media.brand_colors(brand),
               pages, "proof", "output/proof/proof.pdf")


if __name__ == "__main__":
    main()
