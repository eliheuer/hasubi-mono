# Hasubi Mono

Hasubi Mono (حاسوبي مونو) is Eli Heuer’s condensed, horizontal-contrast monospace for terminals and text editors. The Arabic gives the family its stroke contrast. Latin follows it across the same narrow columns. Hebrew is part of the design brief. The 27 encoded Hebrew letters currently have empty outlines.

## Reading the drawings

Use the foreground layers of the Regular and Black UFOs named by `sources/Hasubi-Mono.designspace`. The measurements below describe those drawings at revision `44cb468`. They are examples for comparison. The designer confirms which drawings an agent may use as donors. Preserve the original Glyphs file and the older export under `sources/master_ufo/` for historical comparison.

| Construction to inspect | Regular | Black | What to look for |
| --- | --- | --- | --- |
| Straight stem and terminal, `alef-ar` | x 220–292, y 0–736 | x 192–320, y 0–704 | The stem stays centered at x 256. Each end has a long flat and short diagonal corner cuts, 8 units on each axis. The heavier stem also ends lower. |
| Uprights and inside corners, `H` | Outer edges at 80 and 432. Left stem reaches 153. | Outer edges at 48 and 464. Left stem reaches 208. | Weight grows into the bearings and into the counter. Inspect the short diagonals where the crossbar meets each stem. |
| Round cap, `O` | x 72–440, y −16–752 | Same bounds and contour coordinates | Straight sides connect the shoulders. At the vertical centerline the top stroke is 80 units deep. The side stroke on the straight is 73. The current Black drawing repeats Regular here. |
| Lowercase round, `o` | x 80–432, y −16–560 | x 48–464, y −16–560 | The two weights share their vertical overshoot while Black uses more of the cell horizontally. Compare `non` and `mom` at terminal size. |

### Drawing into the cell

1. **Place the ink.** Start with the existing advance. Most spacing letters use the 512-unit cell in a 1000-unit em. Inspect both ink edges and the white interval between repeated letters. A narrow centered upright leaves generous bearings. An Arabic bowl can extend beyond its cell. Preserve those different rhythms and the existing exceptional advances.
2. **Build the stroke and its counter together.** Start with a flat horizontal, a stem and the white opening they enclose. Check their relative thickness on the closest approved construction. On a round, inspect the length of the straight side, where the shoulder turns, and the inner curve separately. A small corner cut visible on a straight terminal tells you about that terminal only. Preserve optical offsets such as the x=153 stem edge of Regular H.
3. **Draw each weight in relation to its neighbor.** Compare the same part at both endpoints. Keep corresponding contour starts, winding, point types, component order and transforms compatible. An offset or an automatic stroke expansion cannot account for a change in height or bearing. In the designspace, weights 400, 500, 600, 700, 800 and 900 map to 72, 82, 92, 102, 112 and 128. Proof weight 650 early. The repaired `x` and right bracket are examples of how two good endpoint silhouettes can interpolate badly when contour starts differ.

### Arabic forms and dots

Read the body without the dots first. For example, `beh-ar` and `teh-ar` use the same `behDotless-ar` bowl, with distinct dot components. Their medial forms have their own contextual body. For a related letter, check the source recipe and the placement of the dots in each master. In Regular, the isolated beh’s top anchor is at (256, 384). In Black it is at (310, 312). Centering every mark in the advance would erase that distinction.

Proof `ب ببب ت تتت` to see isolated, initial, medial and final shapes at the same size. Then read `حاسوبي مونو` for the rhythm of long uprights, bowls and gaps. The deliberate break in a join comes from the metal-type reference in the historical specimen. Compare the break with adjacent Hasubi joins at the same weight. Check that the expected contextual form actually appears. GAPS is a proposed axis. The current font encodes these gaps in the drawings.

### Latin letters and accents

Use the flat cap height of 736 and x-height of 544 as alignment references. Compare the overshoot of O and o with the flats before adjusting a curve. For an accent, inspect the mark outline, the base anchor and the composite offset separately. `Aacute` uses `A` and `acutecomb.case`. Proof `ÁĂÂÄÀĀÅÃ` from `sources/test-strings.txt`, then compare precomposed Á with A + U+0301. Set `x́x` to check which cell receives the combining mark. A good-looking precomposed glyph alone cannot establish that the same mark attaches during shaping.

## Source colors

The original Glyphs file uses two distinct greens (indices 4 and 5), red (0) and unmarked glyphs. Preserve both green values in the UFOs. Both are protected along with their component donors. Their original distinction has no documented review meaning. The designer identifies which protected glyphs are suitable drawing references before an agent uses them.

```toml
[spacing]
terminal_cell = 512

[colors.green]
rgba = [[0.04, 0.57, 0.04, 1], [0.67, 0.95, 0.38, 1], [0, 1, 0, 1], [0.09, 0.72, 0.44, 1]]
policy = "Frozen. Confirm donor eligibility with the designer."
[colors.red]
rgba = [[0.85, 0.26, 0.06, 1], [1, 0, 0, 1], [1, 0.29, 0.24, 1]]
policy = "Needs work. Edit only on assignment."
[colors.purple]
rgba = [[0.54, 0.44, 0.88, 1], [0.5, 0, 1, 1]]
policy = "Agent draft awaiting designer review."
[colors.yellow]
rgba = [[1, 1, 0, 1], [1, 0.86, 0.2, 1]]
policy = "Close. Refine the existing construction."
[colors.orange]
rgba = [[1, 0.5, 0, 1], [1, 0.6, 0.06, 1]]
policy = "Revise the named construction."
```

## Quality review

The full Fontspector report retains inherited findings from the Glyphs build, including off-grid coordinates, intentional join gaps, missing ink, mark placement and exceptional widths. The Hasubi baseline gate checks new failures in each font and check. A passing migration gate does not establish release readiness.

## Hebrew pilot

Hebrew is required for the first release. The current 27 encoded base and final letters are empty. Hebrew roof height, stroke proportions and terminal treatment still need a designer-reviewed precedent. The Latin cap and lowercase heights provide two comparison lines, and alef-ar provides a measured upright in the same cell.

Start in Regular with א ב ו מ ש. Vav tests a single upright and its head in a wide field of white. Bet tests a roof, a side and the projecting foot. Alef tests how its diagonal and two arms stay distinct. Mem and shin test whether several strokes leave enough internal white in one cell. Set אבא, שוב and מבוא at terminal size, beside `non`, figures and Arabic. Compare the roof line, baseline, apparent darkness and openings. Record the designer’s chosen dimensions and the approved example glyphs here after review.

Use the approved Regular pilot to construct Black, and compare both with 650 before extending the alphabet. Review the five finals at word endings and test שלום alongside code and punctuation. Follow [the drafting workflow](AGENTS.md) for scoped assignments, donor protection, purple drafts and independent visual review.

The current Hebrew starting study adapts the editable Cascadia Code Hebrew by Liron Lavi Turkenich. The study uses both upright Regular and Bold donor UFOs. All 27 letters retain the donor contours, bearings and anchor relationships under a common transform per axis. The trial fit maps the 1200-unit cell to 512 and the Regular alef height to 552. Compare the curved shoulder of mem, the inside branches of shin and the projecting foot of bet at terminal size. Hasubi Black still needs a weight decision after the designer reviews Regular.

Rebuild the study with `.venv/bin/python sources/draft_hebrew.py PATH_TO_CASCADIA_CHECKOUT`. The script verifies the pinned revision and writes editable study UFOs, a proof, upstream license and attribution under `output/hebrew-pilot/ofl-study/`. Carry the upstream copyright and OFL notice forward when integrating any derived outlines. [Donor source and credits](https://github.com/microsoft/cascadia-code/tree/56bcca3f2c1e4cb19458954f0e2bb4635960df91)
