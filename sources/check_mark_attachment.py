"""Verify zero-displacement Latin attachments reported by the pinned fgtools check."""

import io
import re
import unicodedata

from fgtools import shaped_font
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont


def latin_mark_anchors(font, base, mark):
    gpos = font["GPOS"].table
    latin = next((r.Script for r in gpos.ScriptList.ScriptRecord if r.ScriptTag == "latn"), None)
    if not latin or not latin.DefaultLangSys:
        return
    for feature_index in latin.DefaultLangSys.FeatureIndex:
        feature = gpos.FeatureList.FeatureRecord[feature_index]
        if feature.FeatureTag != "mark":
            continue
        for lookup_index in feature.Feature.LookupListIndex:
            lookup = gpos.LookupList.Lookup[lookup_index]
            # Only unconditional MarkBasePos records are understood by this verifier.
            if lookup.LookupFlag or lookup.LookupType not in (4, 9):
                continue
            for sub in lookup.SubTable:
                sub = getattr(sub, "ExtSubTable", sub)
                if not hasattr(sub, "BaseCoverage") or base not in sub.BaseCoverage.glyphs:
                    continue
                if mark not in sub.MarkCoverage.glyphs:
                    continue
                mark_record = sub.MarkArray.MarkRecord[sub.MarkCoverage.glyphs.index(mark)]
                base_record = sub.BaseArray.BaseRecord[sub.BaseCoverage.glyphs.index(base)]
                base_anchor = base_record.BaseAnchor[mark_record.Class]
                if base_anchor:
                    yield lookup_index, base_anchor, mark_record.MarkAnchor


def zero_attachment(instance, fixed, text):
    on = instance.shape(text)
    off = instance.shape(text, {"mark": False})
    if len(on) != 2 or len(off) != 2 or any(box is None for _, box, _ in on):
        return None
    (base, _, base_pos), (mark, _, mark_pos) = on
    if not base_pos.x_advance or mark_pos.x_advance or any(
        (p.x_offset, p.y_offset) != (0, 0) for rows in (on, off) for _, _, p in rows
    ):
        return None
    for lookup, base_anchor, mark_anchor in latin_mark_anchors(fixed, base, mark):
        if (base_anchor.XCoordinate - base_pos.x_advance, base_anchor.YCoordinate) != (mark_anchor.XCoordinate, mark_anchor.YCoordinate):
            continue
        # A coincident anchor is only evidence if shaping actually uses it.
        # Move it one unit in an in-memory probe and observe the mark follow.
        stream = io.BytesIO()
        base_anchor.XCoordinate += 1
        try:
            fixed.save(stream)
        finally:
            base_anchor.XCoordinate -= 1
        probe = shaped_font.Instance("anchor probe", fixed, stream.getvalue())
        offset = probe.shape(text)[1][2]
        disabled = probe.shape(text, {"mark": False})[1][2]
        if (offset.x_offset, offset.y_offset, disabled.x_offset, disabled.y_offset) == (1, 0, 0, 0):
            return {"lookup": lookup, "base_anchor": [base_anchor.XCoordinate, base_anchor.YCoordinate],
                    "mark_anchor": [mark_anchor.XCoordinate, mark_anchor.YCoordinate]}
    return None


def verify_findings(path, check, weights):
    """Fail closed on new formats, truncated reports, or an unproven attachment."""
    subresults = check["subresults"]
    if len(subresults) != 1 or subresults[0]["code"] != "not-attached":
        return None
    heading, *items = subresults[0]["message"].splitlines()
    if not items or heading != f"{len(items)} marks that do not attach:":
        return None
    pattern = r"- " + re.escape(path.name) + r"(?: at ([0-9]+(?:\.[0-9]+)?))?: U\+([0-9A-F]+) on U\+([0-9A-F]+)"
    pairs = set()
    reported_weights = set()
    for item in items:
        match = re.fullmatch(pattern, item)
        if not match:
            return None
        weight, mark_code, base_code = match.groups()
        if weight:
            reported_weights.add(float(weight))
        mark, base = chr(int(mark_code, 16)), chr(int(base_code, 16))
        if not unicodedata.name(base, "").startswith("LATIN ") or unicodedata.category(mark) != "Mn":
            return None
        pairs.add(base + mark)
    evidence = []
    with TTFont(path) as font:
        if "GPOS" not in font:
            return None
        data = path.read_bytes()
        if reported_weights and "fvar" not in font:
            return None
        locations = sorted(set(weights) | reported_weights) if "fvar" in font else [None]
        for weight in locations:
            fixed = instantiateVariableFont(font, {"wght": weight}) if weight is not None else font
            instance = shaped_font.Instance(path.name, font, data, weight)
            for text in sorted(pairs):
                result = zero_attachment(instance, fixed, text)
                if result is None:
                    return None
                evidence.append({"weight": weight if weight is not None else font["OS/2"].usWeightClass,
                                 "base": f"U+{ord(text[0]):04X}",
                                 "mark": f"U+{ord(text[1]):04X}", **result})
    return evidence
