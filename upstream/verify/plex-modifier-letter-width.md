# verify: IBM/plex — U+02BB / U+02BC advance width (item 1.2)

Date: 2026-12-07. Machine: macOS (Apple Silicon). Tools: fontTools 4.69.1 (+ brotli for woff2), uharfbuzz 0.57.0 = HarfBuzz 15.0.0, run via `uv run --with ... python -I`. `gh` as the owner's account (read-only calls only), npm 11 (`npm view` / `npm pack`, no install, no scripts run).

`$SCRATCH` = this session's scratchpad dir (`/private/tmp/…/scratchpad/plex`); all downloads live there, scripts in `$SCRATCH/scripts/`, downloads in separate subdirs.

## Verdict on the handoff premises

| Premise in HANDOFF 1.2 | Result now |
|---|---|
| [факт] #575 (2024) asked to make U+02BC more visible, closed as completed | True, but it was closed **by its author** (flashymittens) after the maintainer (BoldMonday) explained that uni02BC is the component of ď ľ ť Ľ. No commit, no linked PR (timeline below). Nothing changed. |
| [факт] No complaints about the width | **Partly wrong.** In #575's 2nd comment the author wrote that there is "lots of space" around U+02BC; the maintainer answered that such modifier letters are building blocks for accented glyphs. No separate issue about width, nothing about U+02BB / Uzbek / ʻokina anywhere in issues, PRs, comments, discussions. |
| Measurement table (0.600 / 0.600 / 0.273 / 0.273 / 0.242 / 0.560 / 0.600) on our Google Fonts subset 3.201 | Confirmed exactly, and identical in the latest IBM release (Regular). |
| [из репо] same width in full @ibm/plex-sans 2.0.0 (Plex 3.006) | Confirmed; npm 2.0.0 files are byte-identical to GitHub release `@ibm/plex-sans@1.3.6`. |
| [гипотеза] width = tabular figure, maybe overdone after #575 | **Refuted** for the "after #575" part: 0.600 is already in repo tag v1.0.0 (font Version 2.1, commit date 2018-02-21) and in v2.0.0, v4.0.0, v5.0.0, v6.0.0, v6.4.1 (2024-05-16, before #575 of 2024-06-05). Equal to `zero` in Sans, Condensed (0.540) and upright Serif; not in Serif italics (zero 0.550, U+02BB/02BC 0.600). |
| Plex Sans Condensed / Serif "different?" | Same problem: Condensed 0.540 (zero width), Serif 0.600, all 16 styles. Mono 0.600 for everything (monospace, expected). |
| Browser 10.7 px vs 4.8 px at 18 px (translate-uz.mjs:43-47) | Not re-measured in a browser (no screenshots). HarfBuzz shaping below gives the same picture: +0.600 em vs +0.263 em per word. The browser figure is not used in the draft. |

## Sources downloaded (into $SCRATCH)

```
# latest npm (dist-tags.latest on 2026-12-07)
cd $SCRATCH/npm && npm pack @ibm/plex-sans@2.0.0 @ibm/plex-sans-condensed@3.0.0 @ibm/plex-serif@2.0.0 @ibm/plex-mono@2.5.0 --silent
npm pack @ibm/plex-sans-variable@1.0.0 --silent
for f in *.tgz; do d=${f%.tgz}; mkdir -p $d && tar -xzf $f -C $d; done

# GitHub releases (latest Sans and Sans Var, both published 2026-11-18)
gh release download '@ibm/plex-sans@1.3.6' --repo IBM/plex --pattern 'ibm-plex-sans.zip'            # -> gh-release/sans-1.3.6
gh release download '@ibm/plex-sans-condensed@0.3.1' --repo IBM/plex --pattern 'ibm-plex-sans-variable.zip'  # tag is misnamed upstream; release name is @ibm/plex-sans-variable@0.3.1 -> gh-release/sansvar-0.3.1

# older Plex Sans (Regular + Italic OTF) at repo tags
for t in v6.4.1 v6.0.0 v5.0.0 v4.0.0 v2.0.0 v1.0.0; do for s in Regular Italic; do
  gh api -H 'Accept: application/vnd.github.raw' "repos/IBM/plex/contents/IBM-Plex-Sans/fonts/complete/otf/IBMPlexSans-$s.otf?ref=$t" > old/$t/IBMPlexSans-$s.otf; done; done
# tag dates: v6.4.1 2024-05-16, v6.0.0 2021-09-27, v5.0.0 2020-06-08, v4.0.0 2019-11-18, v2.0.0 2019-06-04 (tagger dates); v1.0.0 commit date 2018-02-21

# Google Fonts build of Plex Sans (Version 3.201), google/fonts@8409f033cd7dee08914990602f0df5f5e70e0c14
gh api -H 'Accept: application/vnd.github.raw' 'repos/google/fonts/contents/ofl/ibmplexsans/IBMPlexSans%5Bwdth,wght%5D.ttf' > gf/IBMPlexSans-VF.ttf

# comparison fonts
gh api -H 'Accept: application/vnd.github.raw' "repos/notofonts/notofonts.github.io/contents/fonts/NotoSans/unhinted/ttf/NotoSans-$s.ttf"  # s in Thin ThinItalic Regular Italic Bold BoldItalic
#   notofonts.github.io@28b15b4b43b7bed62b5cf6e6b0b5ff5846270535 (2024-11-21), = release NotoSans-v2.015 (the 117 MB release zip was not downloaded)
gh release download v4.1 --repo rsms/inter --pattern 'Inter-4.1.zip'   # 2024-11-16, Inter-*.ttf from extras/ttf (18 static styles)

# references
gh api -H 'Accept: application/vnd.github.raw' 'repos/unicode-org/cldr/contents/common/main/uz.xml' > refs/cldr-uz.xml   # cldr@fdc73fdd08c33471835e8ad85ccd3158def7e05f
curl -sS -o refs/NamesList.txt https://www.unicode.org/Public/UCD/latest/ucd/NamesList.txt                              # = 18.0.0; https://www.unicode.org/Public/18.0.0/ucd/NamesList.txt answers 200
```

Our own subsets (read only): `~/about-me-page/fonts/plex-sans-latin-400.woff2`, `~/about-me-page/fonts/plex-sans-latin-400-italic.woff2` (Google Fonts subset, Version 3.201).

## Scripts

### scripts/widths.py

```python
# Advance widths in em of the Uzbek modifier letters and their neighbours.
# usage: python widths.py FONT [FONT ...]   (needs fonttools + brotli for .woff2)
import sys, os
from fontTools.ttLib import TTFont

CPS = [0x02BB, 0x02BC, 0x2018, 0x2019, 0x0027, 0x006F, 0x0030]
print("file\tversion\tupm\t" + "\t".join("U+%04X" % c for c in CPS) + "\tglyphs")
for path in sys.argv[1:]:
    f = TTFont(path)
    upm = f["head"].unitsPerEm
    cmap = f.getBestCmap()
    hmtx = f["hmtx"]
    ver = f["name"].getDebugName(5) or "?"
    ws, gs = [], []
    for c in CPS:
        g = cmap.get(c)
        gs.append(g or "-")
        ws.append("%.3f" % (hmtx[g][0] / upm) if g else "-")
    print("\t".join([os.path.basename(path), ver.split(";")[0], str(upm)] + ws + [",".join(gs)]))
```

### scripts/ranges.py

```python
# min-max of advance (em) per code point over all fonts given
import sys
from fontTools.ttLib import TTFont
CPS = [0x02BB, 0x02BC, 0x2018, 0x2019, 0x0027, 0x006F, 0x0030]
vals = {c: [] for c in CPS}
for p in sys.argv[1:]:
    f = TTFont(p); cm = f.getBestCmap(); u = f["head"].unitsPerEm
    for c in CPS: vals[c].append(f["hmtx"][cm[c]][0] / u)
print("%d fonts: " % len(sys.argv[1:]) + "  ".join(
    "U+%04X %.3f%s" % (c, min(v), "" if min(v) == max(v) else "-%.3f" % max(v)) for c, v in vals.items()))
```

### scripts/var_widths.py

```python
# Advance widths across the axes of a variable font: instantiate at each named instance.
import sys, os
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
CPS = [0x02BB, 0x02BC, 0x2018, 0x2019, 0x0027, 0x006F, 0x0030]
for path in sys.argv[1:]:
    base = TTFont(path)
    axes = {a.axisTag: (a.minValue, a.defaultValue, a.maxValue) for a in base["fvar"].axes}
    print(os.path.basename(path), base["name"].getDebugName(5), "axes", axes)
    for inst in base["fvar"].instances:
        f = instantiateVariableFont(TTFont(path), dict(inst.coordinates))
        cmap, hmtx, upm = f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm
        print("  %-30s" % dict(inst.coordinates), " ".join("U+%04X=%.3f" % (c, hmtx[cmap[c]][0]/upm) for c in CPS))
```

### scripts/inspect.py

```python
# Ink bounds, side bearings, GDEF class and composite users of the modifier letters.
import sys
from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen
path = sys.argv[1]
f = TTFont(path)
upm = f["head"].unitsPerEm
gs = f.getGlyphSet()
cmap = f.getBestCmap()
gdef = f["GDEF"].table.GlyphClassDef.classDefs if "GDEF" in f and f["GDEF"].table.GlyphClassDef else {}
for cp in (0x02BB, 0x02BC, 0x2018, 0x2019, 0x0027, 0x006F):
    g = cmap[cp]
    bp = BoundsPen(gs); gs[g].draw(bp)
    xmin, ymin, xmax, ymax = bp.bounds
    adv = f["hmtx"][g][0]
    print("U+%04X %-12s adv %.3f ink %.3f lsb %.3f rsb %.3f gdef_class %s" % (
        cp, g, adv/upm, (xmax-xmin)/upm, xmin/upm, (adv-xmax)/upm, gdef.get(g)))
if "glyf" in f:
    users = {}
    for name in f.getGlyphOrder():
        gl = f["glyf"][name]
        if gl.isComposite():
            for c in gl.components:
                if c.glyphName in ("uni02BB", "uni02BC", "quoteright", "quoteleft", "commaaccentcomb", "caroncomb.alt"):
                    users.setdefault(c.glyphName, []).append(name)
    for k, v in users.items():
        print("composites using", k, ":", " ".join(v[:20]), "(%d)" % len(v))
```

### scripts/composites.py

```python
# Which composites reference uni02BB/uni02BC, their advances, and whether USE_MY_METRICS is set.
import sys
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import USE_MY_METRICS
f = TTFont(sys.argv[1])
for name in f.getGlyphOrder():
    g = f["glyf"][name]
    if g.isComposite() and any(c.glyphName in ("uni02BB", "uni02BC") for c in g.components):
        print(name, "adv", f["hmtx"][name][0],
              [(c.glyphName, c.x, c.y, "USE_MY_METRICS" if c.flags & USE_MY_METRICS else "") for c in g.components])
```

### scripts/shape.py

```python
# Shaped width (HarfBuzz, default features incl. kern) of Uzbek words, in em.
# usage: python shape.py FONT [FONT ...]
import sys, os
import uharfbuzz as hb
WORDS = [("Oʻzbekiston", "O‘zbekiston", "Ozbekiston"),
         ("gʻalaba", "g‘alaba", "galaba"),
         ("maʼlumot", "ma’lumot", "malumot")]
def width(font, upm, text):
    buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
    hb.shape(font, buf, {})
    return sum(p.x_advance for p in buf.glyph_positions) / upm
for path in sys.argv[1:]:
    blob = hb.Blob.from_file_path(path); face = hb.Face(blob); font = hb.Font(face)
    upm = face.upem
    cells = []
    for mod, quote, bare in WORDS:
        wm, wq, wb = (width(font, upm, t) for t in (mod, quote, bare))
        cells.append("%s %.3f | %.3f | %.3f (+%.3f vs +%.3f)" % (bare, wm, wq, wb, wm - wb, wq - wb))
    print(os.path.basename(path) + ":  " + ";  ".join(cells))
```

### scripts/issue_widths.py

```python
# pip install fonttools brotli; python widths.py path/to/*.otf
import sys
from fontTools.ttLib import TTFont
cps = [0x02BB, 0x02BC, 0x2018, 0x2019, 0x0027, 0x006F, 0x0030]
for path in sys.argv[1:]:
    f = TTFont(path)
    cmap, hmtx, upm = f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm
    print(path.split("/")[-1], f["name"].getDebugName(5),
          " ".join("U+%04X=%.3f" % (c, hmtx[cmap[c]][0] / upm) for c in cps))
```

### scripts/run_all.sh

```bash
#!/bin/bash
# Re-runs every measurement; prints each command and its output. Run from $SCRATCH.
run() { echo "\$ $*"; eval "$*" 2>&1 | grep -v -E '^(Warning|WARNING)'; echo; }
FT="uv run --quiet --with fonttools==4.69.1 --with brotli python -I"
HB="uv run --quiet --with uharfbuzz==0.57.0 python -I"
run "$FT -c 'import fontTools; print(\"fonttools\", fontTools.version)'"
run "$HB -c 'import uharfbuzz as hb; print(\"harfbuzz\", hb.version_string(), \"uharfbuzz\", hb.__version__)'"
run "npm view @ibm/plex-sans dist-tags.latest; npm view @ibm/plex-sans-condensed dist-tags.latest; npm view @ibm/plex-serif dist-tags.latest; npm view @ibm/plex-mono dist-tags.latest; npm view @ibm/plex-sans-variable dist-tags.latest"
run "shasum -a 256 gh-release/sans-1.3.6/ibm-plex-sans/fonts/complete/woff2/IBMPlexSans-{Regular,Italic,Bold}.woff2 npm/ibm-plex-sans-2.0.0/package/fonts/complete/woff2/IBMPlexSans-{Regular,Italic,Bold}.woff2 | cut -c1-16,65-"
run "shasum -a 256 npm/ibm-plex-sans-variable-1.0.0/package/fonts/complete/ttf/*.ttf gh-release/sansvar-0.3.1/ibm-plex-sans-variable/fonts/complete/ttf/*.ttf | cut -c1-16,65-"
for p in ibm-plex-sans-2.0.0 ibm-plex-sans-condensed-3.0.0 ibm-plex-serif-2.0.0 ibm-plex-mono-2.5.0; do
  run "$FT scripts/widths.py npm/$p/package/fonts/complete/woff2/*.woff2 | column -t -s \$'\t'"
  run "$FT scripts/ranges.py npm/$p/package/fonts/complete/woff2/*.woff2"
done
run "$FT scripts/widths.py gh-release/sans-1.3.6/ibm-plex-sans/fonts/complete/otf/*.otf | column -t -s \$'\t'"
run "$FT scripts/var_widths.py gh-release/sansvar-0.3.1/ibm-plex-sans-variable/fonts/complete/ttf/*.ttf"
run "$FT scripts/var_widths.py gf/IBMPlexSans-VF.ttf"
run "$FT scripts/widths.py ~/about-me-page/fonts/plex-sans-latin-400.woff2 ~/about-me-page/fonts/plex-sans-latin-400-italic.woff2 | column -t -s \$'\t'"
for t in v1.0.0 v2.0.0 v4.0.0 v5.0.0 v6.0.0 v6.4.1; do run "$FT scripts/widths.py old/$t/*.otf | column -t -s \$'\t'"; done
run "$FT scripts/inspect.py gh-release/sans-1.3.6/ibm-plex-sans/fonts/complete/ttf/IBMPlexSans-Regular.ttf"
run "$FT scripts/composites.py gh-release/sans-1.3.6/ibm-plex-sans/fonts/complete/ttf/IBMPlexSans-Regular.ttf"
run "$FT scripts/widths.py cmp/noto/*.ttf | column -t -s \$'\t'"
run "$FT scripts/ranges.py cmp/noto/*.ttf"
run "$FT scripts/inspect.py cmp/noto/NotoSans-Regular.ttf"
run "$FT scripts/widths.py cmp/inter-4.1/extras/ttf/Inter-*.ttf | column -t -s \$'\t'"
run "$FT scripts/ranges.py cmp/inter-4.1/extras/ttf/Inter-*.ttf"
run "$FT scripts/inspect.py cmp/inter-4.1/extras/ttf/Inter-Regular.ttf"
run "$HB scripts/shape.py gh-release/sans-1.3.6/ibm-plex-sans/fonts/complete/otf/IBMPlexSans-{Regular,Italic,Bold}.otf cmp/noto/NotoSans-Regular.ttf cmp/inter-4.1/extras/ttf/Inter-Regular.ttf"
run "(cd gh-release/sans-1.3.6 && $FT ../../scripts/issue_widths.py ibm-plex-sans/fonts/complete/otf/IBMPlexSans-{Regular,Italic,Bold}.otf)"
run "grep -n 'exemplarCharacters>' refs/cldr-uz.xml | head -1"
run "awk '/^02BB\t/,/^02BD\t/' refs/NamesList.txt | head -12; sed -n 2p refs/NamesList.txt"
```

`issue_widths.py` is the 9-line script quoted in the issue draft.

## Full measurement log (`cd $SCRATCH && bash scripts/run_all.sh`, 2026-12-07)

`shape.py` columns: word with U+02BB/U+02BC | with U+2018/U+2019 | without the letter, then the deltas. Note: uharfbuzz cannot read .woff2 directly (an earlier exploratory run on our woff2 subset printed a meaningless 0.5 em for every glyph), so shaping is done on OTF/TTF only.

```
$ uv run --quiet --with fonttools==4.69.1 --with brotli python -I -c 'import fontTools; print("fonttools", fontTools.version)'
fonttools 4.69.1

$ uv run --quiet --with uharfbuzz==0.57.0 python -I -c 'import uharfbuzz as hb; print("harfbuzz", hb.version_string(), "uharfbuzz", hb.__version__)'
harfbuzz 15.0.0 uharfbuzz 0.57.0

$ npm view @ibm/plex-sans dist-tags.latest; npm view @ibm/plex-sans-condensed dist-tags.latest; npm view @ibm/plex-serif dist-tags.latest; npm view @ibm/plex-mono dist-tags.latest; npm view @ibm/plex-sans-variable dist-tags.latest
2.0.0
3.0.0
2.0.0
2.5.0
1.0.0

$ shasum -a 256 gh-release/sans-1.3.6/ibm-plex-sans/fonts/complete/woff2/IBMPlexSans-{Regular,Italic,Bold}.woff2 npm/ibm-plex-sans-2.0.0/package/fonts/complete/woff2/IBMPlexSans-{Regular,Italic,Bold}.woff2 | cut -c1-16,65-
78efbe80177406a1  gh-release/sans-1.3.6/ibm-plex-sans/fonts/complete/woff2/IBMPlexSans-Regular.woff2
5eeffbe5e6de923c  gh-release/sans-1.3.6/ibm-plex-sans/fonts/complete/woff2/IBMPlexSans-Italic.woff2
0ee7512b5d3b040f  gh-release/sans-1.3.6/ibm-plex-sans/fonts/complete/woff2/IBMPlexSans-Bold.woff2
78efbe80177406a1  npm/ibm-plex-sans-2.0.0/package/fonts/complete/woff2/IBMPlexSans-Regular.woff2
5eeffbe5e6de923c  npm/ibm-plex-sans-2.0.0/package/fonts/complete/woff2/IBMPlexSans-Italic.woff2
0ee7512b5d3b040f  npm/ibm-plex-sans-2.0.0/package/fonts/complete/woff2/IBMPlexSans-Bold.woff2

$ shasum -a 256 npm/ibm-plex-sans-variable-1.0.0/package/fonts/complete/ttf/*.ttf gh-release/sansvar-0.3.1/ibm-plex-sans-variable/fonts/complete/ttf/*.ttf | cut -c1-16,65-
64532d1c847f7618  npm/ibm-plex-sans-variable-1.0.0/package/fonts/complete/ttf/IBM Plex Sans Var-Italic.ttf
9f48cc6cb70120b9  npm/ibm-plex-sans-variable-1.0.0/package/fonts/complete/ttf/IBM Plex Sans Var-Roman.ttf
64532d1c847f7618  gh-release/sansvar-0.3.1/ibm-plex-sans-variable/fonts/complete/ttf/IBM Plex Sans Var-Italic.ttf
9f48cc6cb70120b9  gh-release/sansvar-0.3.1/ibm-plex-sans-variable/fonts/complete/ttf/IBM Plex Sans Var-Roman.ttf

$ uv run --quiet --with fonttools==4.69.1 --with brotli python -I scripts/widths.py npm/ibm-plex-sans-2.0.0/package/fonts/complete/woff2/*.woff2 | column -t -s $'\t'
file                                version        upm   U+02BB  U+02BC  U+2018  U+2019  U+0027  U+006F  U+0030  glyphs
IBMPlexSans-Bold.woff2              Version 3.006  1000  0.600   0.600   0.300   0.300   0.268   0.564   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSans-BoldItalic.woff2        Version 3.006  1000  0.600   0.585   0.286   0.286   0.263   0.542   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSans-ExtraLight.woff2        Version 3.006  1000  0.600   0.600   0.248   0.248   0.225   0.544   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSans-ExtraLightItalic.woff2  Version 3.006  1000  0.600   0.600   0.248   0.248   0.223   0.538   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSans-Italic.woff2            Version 3.006  1000  0.600   0.593   0.273   0.273   0.233   0.550   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSans-Light.woff2             Version 3.006  1000  0.600   0.600   0.260   0.260   0.232   0.550   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSans-LightItalic.woff2       Version 3.006  1000  0.600   0.596   0.260   0.260   0.228   0.544   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSans-Medium.woff2            Version 3.006  1000  0.600   0.600   0.284   0.284   0.253   0.564   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSans-MediumItalic.woff2      Version 3.006  1000  0.600   0.591   0.279   0.279   0.246   0.548   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSans-Regular.woff2           Version 3.006  1000  0.600   0.600   0.273   0.273   0.242   0.560   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSans-SemiBold.woff2          Version 3.006  1000  0.600   0.600   0.292   0.292   0.260   0.563   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSans-SemiBoldItalic.woff2    Version 3.006  1000  0.600   0.588   0.282   0.282   0.254   0.545   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSans-Text.woff2              Version 3.006  1000  0.600   0.600   0.277   0.277   0.247   0.562   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSans-TextItalic.woff2        Version 3.006  1000  0.600   0.591   0.276   0.276   0.239   0.549   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSans-Thin.woff2              Version 3.006  1000  0.600   0.600   0.240   0.240   0.220   0.540   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSans-ThinItalic.woff2        Version 3.006  1000  0.600   0.600   0.240   0.240   0.220   0.534   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero

$ uv run --quiet --with fonttools==4.69.1 --with brotli python -I scripts/ranges.py npm/ibm-plex-sans-2.0.0/package/fonts/complete/woff2/*.woff2
16 fonts: U+02BB 0.600  U+02BC 0.585-0.600  U+2018 0.240-0.300  U+2019 0.240-0.300  U+0027 0.220-0.268  U+006F 0.534-0.564  U+0030 0.600

$ uv run --quiet --with fonttools==4.69.1 --with brotli python -I scripts/widths.py npm/ibm-plex-sans-condensed-3.0.0/package/fonts/complete/woff2/*.woff2 | column -t -s $'\t'
file                                         version        upm   U+02BB  U+02BC  U+2018  U+2019  U+0027  U+006F  U+0030  glyphs
IBMPlexSansCondensed-Bold.woff2              Version 3.001  1000  0.540   0.540   0.284   0.284   0.244   0.508   0.540   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSansCondensed-BoldItalic.woff2        Version 3.001  1000  0.540   0.540   0.283   0.283   0.245   0.493   0.540   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSansCondensed-ExtraLight.woff2        Version 3.001  1000  0.540   0.540   0.225   0.225   0.203   0.492   0.540   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSansCondensed-ExtraLightItalic.woff2  Version 3.001  1000  0.540   0.540   0.224   0.224   0.202   0.487   0.540   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSansCondensed-Italic.woff2            Version 3.001  1000  0.540   0.540   0.244   0.244   0.212   0.491   0.540   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSansCondensed-Light.woff2             Version 3.001  1000  0.540   0.540   0.236   0.236   0.211   0.498   0.540   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSansCondensed-LightItalic.woff2       Version 3.001  1000  0.540   0.540   0.234   0.234   0.205   0.487   0.540   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSansCondensed-Medium.woff2            Version 3.001  1000  0.540   0.540   0.263   0.263   0.230   0.506   0.540   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSansCondensed-MediumItalic.woff2      Version 3.001  1000  0.540   0.540   0.261   0.261   0.226   0.492   0.540   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSansCondensed-Regular.woff2           Version 3.001  1000  0.540   0.540   0.248   0.248   0.220   0.504   0.540   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSansCondensed-SemiBold.woff2          Version 3.001  1000  0.540   0.540   0.269   0.269   0.235   0.506   0.540   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSansCondensed-SemiBoldItalic.woff2    Version 3.001  1000  0.540   0.540   0.272   0.272   0.235   0.492   0.540   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSansCondensed-Text.woff2              Version 3.001  1000  0.540   0.540   0.254   0.254   0.225   0.504   0.540   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSansCondensed-TextItalic.woff2        Version 3.001  1000  0.540   0.540   0.250   0.250   0.218   0.491   0.540   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSansCondensed-Thin.woff2              Version 3.001  1000  0.540   0.540   0.218   0.218   0.198   0.488   0.540   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSansCondensed-ThinItalic.woff2        Version 3.001  1000  0.540   0.540   0.218   0.218   0.200   0.484   0.540   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero

$ uv run --quiet --with fonttools==4.69.1 --with brotli python -I scripts/ranges.py npm/ibm-plex-sans-condensed-3.0.0/package/fonts/complete/woff2/*.woff2
16 fonts: U+02BB 0.540  U+02BC 0.540  U+2018 0.218-0.284  U+2019 0.218-0.284  U+0027 0.198-0.245  U+006F 0.484-0.508  U+0030 0.540

$ uv run --quiet --with fonttools==4.69.1 --with brotli python -I scripts/widths.py npm/ibm-plex-serif-2.0.0/package/fonts/complete/woff2/*.woff2 | column -t -s $'\t'
file                                 version        upm   U+02BB  U+02BC  U+2018  U+2019  U+0027  U+006F  U+0030  glyphs
IBMPlexSerif-Bold.woff2              Version 3.006  1000  0.600   0.600   0.275   0.275   0.266   0.582   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSerif-BoldItalic.woff2        Version 3.006  1000  0.600   0.600   0.276   0.276   0.231   0.549   0.550   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSerif-ExtraLight.woff2        Version 3.006  1000  0.600   0.600   0.243   0.243   0.224   0.546   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSerif-ExtraLightItalic.woff2  Version 3.006  1000  0.600   0.600   0.215   0.240   0.201   0.469   0.550   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSerif-Italic.woff2            Version 3.006  1000  0.600   0.600   0.244   0.244   0.216   0.496   0.550   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSerif-Light.woff2             Version 3.006  1000  0.600   0.600   0.254   0.254   0.231   0.554   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSerif-LightItalic.woff2       Version 3.006  1000  0.600   0.600   0.228   0.228   0.208   0.482   0.550   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSerif-Medium.woff2            Version 3.006  1000  0.600   0.600   0.272   0.272   0.249   0.572   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSerif-MediumItalic.woff2      Version 3.006  1000  0.600   0.600   0.260   0.260   0.222   0.519   0.550   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSerif-Regular.woff2           Version 3.006  1000  0.600   0.600   0.268   0.268   0.241   0.564   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSerif-SemiBold.woff2          Version 3.006  1000  0.600   0.600   0.272   0.272   0.257   0.576   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSerif-SemiBoldItalic.woff2    Version 3.006  1000  0.600   0.600   0.266   0.266   0.232   0.532   0.550   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSerif-Text.woff2              Version 3.006  1000  0.600   0.600   0.267   0.267   0.244   0.568   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSerif-TextItalic.woff2        Version 3.006  1000  0.600   0.600   0.254   0.254   0.222   0.510   0.550   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSerif-Thin.woff2              Version 3.006  1000  0.600   0.600   0.236   0.236   0.220   0.540   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSerif-ThinItalic.woff2        Version 3.006  1000  0.600   0.600   0.205   0.238   0.196   0.461   0.550   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero

$ uv run --quiet --with fonttools==4.69.1 --with brotli python -I scripts/ranges.py npm/ibm-plex-serif-2.0.0/package/fonts/complete/woff2/*.woff2
16 fonts: U+02BB 0.600  U+02BC 0.600  U+2018 0.205-0.276  U+2019 0.228-0.276  U+0027 0.196-0.266  U+006F 0.461-0.582  U+0030 0.550-0.600

$ uv run --quiet --with fonttools==4.69.1 --with brotli python -I scripts/widths.py npm/ibm-plex-mono-2.5.0/package/fonts/complete/woff2/*.woff2 | column -t -s $'\t'
file                                version        upm   U+02BB  U+02BC  U+2018  U+2019  U+0027  U+006F  U+0030  glyphs
IBMPlexMono-Bold.woff2              Version 2.005  1000  0.600   0.600   0.600   0.600   0.600   0.600   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexMono-BoldItalic.woff2        Version 2.005  1000  0.600   0.600   0.600   0.600   0.600   0.600   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexMono-ExtraLight.woff2        Version 2.005  1000  0.600   0.600   0.600   0.600   0.600   0.600   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexMono-ExtraLightItalic.woff2  Version 2.005  1000  0.600   0.600   0.600   0.600   0.600   0.600   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexMono-Italic.woff2            Version 2.005  1000  0.600   0.600   0.600   0.600   0.600   0.600   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexMono-Light.woff2             Version 2.005  1000  0.600   0.600   0.600   0.600   0.600   0.600   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexMono-LightItalic.woff2       Version 2.005  1000  0.600   0.600   0.600   0.600   0.600   0.600   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexMono-Medium.woff2            Version 2.005  1000  0.600   0.600   0.600   0.600   0.600   0.600   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexMono-MediumItalic.woff2      Version 2.005  1000  0.600   0.600   0.600   0.600   0.600   0.600   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexMono-Regular.woff2           Version 2.005  1000  0.600   0.600   0.600   0.600   0.600   0.600   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexMono-SemiBold.woff2          Version 2.005  1000  0.600   0.600   0.600   0.600   0.600   0.600   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexMono-SemiBoldItalic.woff2    Version 2.005  1000  0.600   0.600   0.600   0.600   0.600   0.600   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexMono-Text.woff2              Version 2.005  1000  0.600   0.600   0.600   0.600   0.600   0.600   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexMono-TextItalic.woff2        Version 2.005  1000  0.600   0.600   0.600   0.600   0.600   0.600   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexMono-Thin.woff2              Version 2.005  1000  0.600   0.600   0.600   0.600   0.600   0.600   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexMono-ThinItalic.woff2        Version 2.005  1000  0.600   0.600   0.600   0.600   0.600   0.600   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero

$ uv run --quiet --with fonttools==4.69.1 --with brotli python -I scripts/ranges.py npm/ibm-plex-mono-2.5.0/package/fonts/complete/woff2/*.woff2
16 fonts: U+02BB 0.600  U+02BC 0.600  U+2018 0.600  U+2019 0.600  U+0027 0.600  U+006F 0.600  U+0030 0.600

$ uv run --quiet --with fonttools==4.69.1 --with brotli python -I scripts/widths.py gh-release/sans-1.3.6/ibm-plex-sans/fonts/complete/otf/*.otf | column -t -s $'\t'
file                              version        upm   U+02BB  U+02BC  U+2018  U+2019  U+0027  U+006F  U+0030  glyphs
IBMPlexSans-Bold.otf              Version 3.006  1000  0.600   0.600   0.300   0.300   0.268   0.564   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSans-BoldItalic.otf        Version 3.006  1000  0.600   0.585   0.286   0.286   0.263   0.542   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSans-ExtraLight.otf        Version 3.006  1000  0.600   0.600   0.248   0.248   0.225   0.544   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSans-ExtraLightItalic.otf  Version 3.006  1000  0.600   0.600   0.248   0.248   0.223   0.538   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSans-Italic.otf            Version 3.006  1000  0.600   0.593   0.273   0.273   0.233   0.550   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSans-Light.otf             Version 3.006  1000  0.600   0.600   0.260   0.260   0.232   0.550   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSans-LightItalic.otf       Version 3.006  1000  0.600   0.596   0.260   0.260   0.228   0.544   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSans-Medium.otf            Version 3.006  1000  0.600   0.600   0.284   0.284   0.253   0.564   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSans-MediumItalic.otf      Version 3.006  1000  0.600   0.591   0.279   0.279   0.246   0.548   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSans-Regular.otf           Version 3.006  1000  0.600   0.600   0.273   0.273   0.242   0.560   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSans-SemiBold.otf          Version 3.006  1000  0.600   0.600   0.292   0.292   0.260   0.563   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSans-SemiBoldItalic.otf    Version 3.006  1000  0.600   0.588   0.282   0.282   0.254   0.545   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSans-Text.otf              Version 3.006  1000  0.600   0.600   0.277   0.277   0.247   0.562   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSans-TextItalic.otf        Version 3.006  1000  0.600   0.591   0.276   0.276   0.239   0.549   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSans-Thin.otf              Version 3.006  1000  0.600   0.600   0.240   0.240   0.220   0.540   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSans-ThinItalic.otf        Version 3.006  1000  0.600   0.600   0.240   0.240   0.220   0.534   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero

$ uv run --quiet --with fonttools==4.69.1 --with brotli python -I scripts/var_widths.py gh-release/sansvar-0.3.1/ibm-plex-sans-variable/fonts/complete/ttf/*.ttf
IBM Plex Sans Var-Italic.ttf Version 3.000 axes {'wght': (100.0, 400.0, 700.0), 'wdth': (85.0, 100.0, 100.0)}
  {'wght': 100.0, 'wdth': 100.0} U+02BB=0.600 U+02BC=0.600 U+2018=0.240 U+2019=0.240 U+0027=0.220 U+006F=0.534 U+0030=0.600
  {'wght': 200.0, 'wdth': 100.0} U+02BB=0.600 U+02BC=0.598 U+2018=0.248 U+2019=0.248 U+0027=0.223 U+006F=0.538 U+0030=0.600
  {'wght': 300.0, 'wdth': 100.0} U+02BB=0.600 U+02BC=0.596 U+2018=0.260 U+2019=0.260 U+0027=0.228 U+006F=0.544 U+0030=0.600
  {'wght': 400.0, 'wdth': 100.0} U+02BB=0.600 U+02BC=0.593 U+2018=0.273 U+2019=0.273 U+0027=0.233 U+006F=0.550 U+0030=0.600
  {'wght': 450.0, 'wdth': 100.0} U+02BB=0.600 U+02BC=0.591 U+2018=0.275 U+2019=0.275 U+0027=0.239 U+006F=0.548 U+0030=0.600
  {'wght': 500.0, 'wdth': 100.0} U+02BB=0.600 U+02BC=0.590 U+2018=0.279 U+2019=0.279 U+0027=0.246 U+006F=0.547 U+0030=0.600
  {'wght': 600.0, 'wdth': 100.0} U+02BB=0.600 U+02BC=0.587 U+2018=0.282 U+2019=0.282 U+0027=0.254 U+006F=0.544 U+0030=0.600
  {'wght': 700.0, 'wdth': 100.0} U+02BB=0.600 U+02BC=0.585 U+2018=0.286 U+2019=0.286 U+0027=0.263 U+006F=0.542 U+0030=0.600
  {'wght': 100.0, 'wdth': 85.0}  U+02BB=0.540 U+02BC=0.540 U+2018=0.218 U+2019=0.218 U+0027=0.200 U+006F=0.484 U+0030=0.540
  {'wght': 200.0, 'wdth': 85.0}  U+02BB=0.540 U+02BC=0.540 U+2018=0.224 U+2019=0.224 U+0027=0.203 U+006F=0.486 U+0030=0.540
  {'wght': 300.0, 'wdth': 85.0}  U+02BB=0.540 U+02BC=0.540 U+2018=0.234 U+2019=0.234 U+0027=0.207 U+006F=0.488 U+0030=0.540
  {'wght': 400.0, 'wdth': 85.0}  U+02BB=0.540 U+02BC=0.540 U+2018=0.244 U+2019=0.244 U+0027=0.212 U+006F=0.491 U+0030=0.540
  {'wght': 450.0, 'wdth': 85.0}  U+02BB=0.540 U+02BC=0.540 U+2018=0.251 U+2019=0.251 U+0027=0.218 U+006F=0.491 U+0030=0.540
  {'wght': 500.0, 'wdth': 85.0}  U+02BB=0.540 U+02BC=0.540 U+2018=0.261 U+2019=0.261 U+0027=0.226 U+006F=0.492 U+0030=0.540
  {'wght': 600.0, 'wdth': 85.0}  U+02BB=0.540 U+02BC=0.540 U+2018=0.271 U+2019=0.271 U+0027=0.235 U+006F=0.492 U+0030=0.540
  {'wght': 700.0, 'wdth': 85.0}  U+02BB=0.540 U+02BC=0.540 U+2018=0.283 U+2019=0.283 U+0027=0.245 U+006F=0.493 U+0030=0.540
IBM Plex Sans Var-Roman.ttf Version 3.000 axes {'wght': (100.0, 400.0, 700.0), 'wdth': (85.0, 100.0, 100.0)}
  {'wght': 100.0, 'wdth': 100.0} U+02BB=0.600 U+02BC=0.600 U+2018=0.240 U+2019=0.240 U+0027=0.220 U+006F=0.540 U+0030=0.600
  {'wght': 200.0, 'wdth': 100.0} U+02BB=0.600 U+02BC=0.600 U+2018=0.248 U+2019=0.248 U+0027=0.225 U+006F=0.545 U+0030=0.600
  {'wght': 300.0, 'wdth': 100.0} U+02BB=0.600 U+02BC=0.600 U+2018=0.260 U+2019=0.260 U+0027=0.233 U+006F=0.552 U+0030=0.600
  {'wght': 400.0, 'wdth': 100.0} U+02BB=0.600 U+02BC=0.600 U+2018=0.273 U+2019=0.273 U+0027=0.242 U+006F=0.560 U+0030=0.600
  {'wght': 450.0, 'wdth': 100.0} U+02BB=0.600 U+02BC=0.600 U+2018=0.278 U+2019=0.278 U+0027=0.247 U+006F=0.561 U+0030=0.600
  {'wght': 500.0, 'wdth': 100.0} U+02BB=0.600 U+02BC=0.600 U+2018=0.285 U+2019=0.285 U+0027=0.253 U+006F=0.562 U+0030=0.600
  {'wght': 600.0, 'wdth': 100.0} U+02BB=0.600 U+02BC=0.600 U+2018=0.292 U+2019=0.292 U+0027=0.260 U+006F=0.563 U+0030=0.600
  {'wght': 700.0, 'wdth': 100.0} U+02BB=0.600 U+02BC=0.600 U+2018=0.300 U+2019=0.300 U+0027=0.268 U+006F=0.564 U+0030=0.600
  {'wght': 100.0, 'wdth': 85.0}  U+02BB=0.540 U+02BC=0.540 U+2018=0.218 U+2019=0.218 U+0027=0.198 U+006F=0.488 U+0030=0.540
  {'wght': 200.0, 'wdth': 85.0}  U+02BB=0.540 U+02BC=0.540 U+2018=0.225 U+2019=0.225 U+0027=0.203 U+006F=0.492 U+0030=0.540
  {'wght': 300.0, 'wdth': 85.0}  U+02BB=0.540 U+02BC=0.540 U+2018=0.236 U+2019=0.236 U+0027=0.211 U+006F=0.498 U+0030=0.540
  {'wght': 400.0, 'wdth': 85.0}  U+02BB=0.540 U+02BC=0.540 U+2018=0.248 U+2019=0.248 U+0027=0.220 U+006F=0.504 U+0030=0.540
  {'wght': 450.0, 'wdth': 85.0}  U+02BB=0.540 U+02BC=0.540 U+2018=0.255 U+2019=0.255 U+0027=0.225 U+006F=0.505 U+0030=0.540
  {'wght': 500.0, 'wdth': 85.0}  U+02BB=0.540 U+02BC=0.540 U+2018=0.263 U+2019=0.263 U+0027=0.230 U+006F=0.506 U+0030=0.540
  {'wght': 600.0, 'wdth': 85.0}  U+02BB=0.540 U+02BC=0.540 U+2018=0.273 U+2019=0.273 U+0027=0.237 U+006F=0.507 U+0030=0.540
  {'wght': 700.0, 'wdth': 85.0}  U+02BB=0.540 U+02BC=0.540 U+2018=0.284 U+2019=0.284 U+0027=0.244 U+006F=0.508 U+0030=0.540

$ uv run --quiet --with fonttools==4.69.1 --with brotli python -I scripts/var_widths.py gf/IBMPlexSans-VF.ttf
IBMPlexSans-VF.ttf Version 3.201 axes {'wght': (100.0, 400.0, 700.0), 'wdth': (75.0, 100.0, 100.0)}
  {'wght': 100.0, 'wdth': 100.0} U+02BB=0.600 U+02BC=0.600 U+2018=0.240 U+2019=0.240 U+0027=0.220 U+006F=0.540 U+0030=0.600
  {'wght': 200.0, 'wdth': 100.0} U+02BB=0.600 U+02BC=0.600 U+2018=0.248 U+2019=0.248 U+0027=0.225 U+006F=0.545 U+0030=0.600
  {'wght': 300.0, 'wdth': 100.0} U+02BB=0.600 U+02BC=0.600 U+2018=0.260 U+2019=0.260 U+0027=0.233 U+006F=0.552 U+0030=0.600
  {'wght': 400.0, 'wdth': 100.0} U+02BB=0.600 U+02BC=0.600 U+2018=0.273 U+2019=0.273 U+0027=0.242 U+006F=0.560 U+0030=0.600
  {'wght': 500.0, 'wdth': 100.0} U+02BB=0.600 U+02BC=0.600 U+2018=0.285 U+2019=0.285 U+0027=0.253 U+006F=0.562 U+0030=0.600
  {'wght': 600.0, 'wdth': 100.0} U+02BB=0.600 U+02BC=0.600 U+2018=0.292 U+2019=0.292 U+0027=0.260 U+006F=0.563 U+0030=0.600
  {'wght': 700.0, 'wdth': 100.0} U+02BB=0.600 U+02BC=0.600 U+2018=0.300 U+2019=0.300 U+0027=0.268 U+006F=0.564 U+0030=0.600

$ uv run --quiet --with fonttools==4.69.1 --with brotli python -I scripts/widths.py ~/about-me-page/fonts/plex-sans-latin-400.woff2 ~/about-me-page/fonts/plex-sans-latin-400-italic.woff2 | column -t -s $'\t'
file                              version        upm   U+02BB  U+02BC  U+2018  U+2019  U+0027  U+006F  U+0030  glyphs
plex-sans-latin-400.woff2         Version 3.201  1000  0.600   0.600   0.273   0.273   0.242   0.560   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
plex-sans-latin-400-italic.woff2  Version 3.201  1000  0.600   0.593   0.273   0.273   0.233   0.550   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero

$ uv run --quiet --with fonttools==4.69.1 --with brotli python -I scripts/widths.py old/v1.0.0/*.otf | column -t -s $'\t'
file                     version      upm   U+02BB  U+02BC  U+2018  U+2019  U+0027  U+006F  U+0030  glyphs
IBMPlexSans-Italic.otf   Version 2.1  1000  0.600   0.593   0.273   0.273   0.233   0.550   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSans-Regular.otf  Version 2.1  1000  0.600   0.600   0.273   0.273   0.242   0.560   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero

$ uv run --quiet --with fonttools==4.69.1 --with brotli python -I scripts/widths.py old/v2.0.0/*.otf | column -t -s $'\t'
file                     version      upm   U+02BB  U+02BC  U+2018  U+2019  U+0027  U+006F  U+0030  glyphs
IBMPlexSans-Italic.otf   Version 3.1  1000  0.600   0.593   0.273   0.273   0.233   0.550   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSans-Regular.otf  Version 3.1  1000  0.600   0.600   0.273   0.273   0.242   0.560   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero

$ uv run --quiet --with fonttools==4.69.1 --with brotli python -I scripts/widths.py old/v4.0.0/*.otf | column -t -s $'\t'
file                     version      upm   U+02BB  U+02BC  U+2018  U+2019  U+0027  U+006F  U+0030  glyphs
IBMPlexSans-Italic.otf   Version 3.1  1000  0.600   0.593   0.273   0.273   0.233   0.550   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSans-Regular.otf  Version 3.1  1000  0.600   0.600   0.273   0.273   0.242   0.560   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero

$ uv run --quiet --with fonttools==4.69.1 --with brotli python -I scripts/widths.py old/v5.0.0/*.otf | column -t -s $'\t'
file                     version      upm   U+02BB  U+02BC  U+2018  U+2019  U+0027  U+006F  U+0030  glyphs
IBMPlexSans-Italic.otf   Version 3.2  1000  0.600   0.593   0.273   0.273   0.233   0.550   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSans-Regular.otf  Version 3.2  1000  0.600   0.600   0.273   0.273   0.242   0.560   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero

$ uv run --quiet --with fonttools==4.69.1 --with brotli python -I scripts/widths.py old/v6.0.0/*.otf | column -t -s $'\t'
file                     version      upm   U+02BB  U+02BC  U+2018  U+2019  U+0027  U+006F  U+0030  glyphs
IBMPlexSans-Italic.otf   Version 3.3  1000  0.600   0.593   0.273   0.273   0.233   0.550   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSans-Regular.otf  Version 3.3  1000  0.600   0.600   0.273   0.273   0.242   0.560   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero

$ uv run --quiet --with fonttools==4.69.1 --with brotli python -I scripts/widths.py old/v6.4.1/*.otf | column -t -s $'\t'
file                     version        upm   U+02BB  U+02BC  U+2018  U+2019  U+0027  U+006F  U+0030  glyphs
IBMPlexSans-Italic.otf   Version 3.005  1000  0.600   0.593   0.273   0.273   0.233   0.550   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
IBMPlexSans-Regular.otf  Version 3.005  1000  0.600   0.600   0.273   0.273   0.242   0.560   0.600   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero

$ uv run --quiet --with fonttools==4.69.1 --with brotli python -I scripts/inspect.py gh-release/sans-1.3.6/ibm-plex-sans/fonts/complete/ttf/IBMPlexSans-Regular.ttf
U+02BB uni02BB      adv 0.600 ink 0.118 lsb 0.250 rsb 0.232 gdef_class None
U+02BC uni02BC      adv 0.600 ink 0.105 lsb 0.300 rsb 0.195 gdef_class None
U+2018 quoteleft    adv 0.273 ink 0.158 lsb 0.071 rsb 0.044 gdef_class None
U+2019 quoteright   adv 0.273 ink 0.158 lsb 0.044 rsb 0.071 gdef_class None
U+0027 quotesingle  adv 0.242 ink 0.072 lsb 0.085 rsb 0.085 gdef_class None
U+006F o            adv 0.560 ink 0.466 lsb 0.047 rsb 0.047 gdef_class 1
composites using quoteleft : quotedblleft quotedblleft (2)
composites using quoteright : quotedblright quotedblright napostrophe (3)
composites using uni02BC : dcaron lcaron tcaron Lcaron uni0315 (5)
composites using uni02BB : uni0123 uni0123.alt01 uni0312 (3)

$ uv run --quiet --with fonttools==4.69.1 --with brotli python -I scripts/composites.py gh-release/sans-1.3.6/ibm-plex-sans/fonts/complete/ttf/IBMPlexSans-Regular.ttf
dcaron adv 603 [('d', 0, 0, ''), ('uni02BC', 254, 0, '')]
uni0123 adv 531 [('g.alt02', 0, 0, 'USE_MY_METRICS'), ('uni02BB', -33, 0, '')]
uni0123.alt01 adv 580 [('g.alt01', 0, 0, 'USE_MY_METRICS'), ('uni02BB', -21, 0, '')]
lcaron adv 274 [('l', 0, 0, ''), ('uni02BC', -75, 0, '')]
tcaron adv 351 [('t', 0, 0, 'USE_MY_METRICS'), ('uni02BC', -36, 11, '')]
Lcaron adv 501 [('L', 0, 0, 'USE_MY_METRICS'), ('uni02BC', -44, 0, '')]
uni0312 adv 0 [('uni02BB', -299, 0, '')]
uni0315 adv 0 [('uni02BC', -299, 0, '')]

$ uv run --quiet --with fonttools==4.69.1 --with brotli python -I scripts/widths.py cmp/noto/*.ttf | column -t -s $'\t'
file                     version        upm   U+02BB  U+02BC  U+2018  U+2019  U+0027  U+006F  U+0030  glyphs
NotoSans-Bold.ttf        Version 2.015  1000  0.220   0.221   0.217   0.217   0.266   0.625   0.572   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
NotoSans-BoldItalic.ttf  Version 2.015  1000  0.215   0.217   0.217   0.217   0.255   0.585   0.551   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
NotoSans-Italic.ttf      Version 2.015  1000  0.174   0.174   0.174   0.174   0.220   0.563   0.551   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
NotoSans-Regular.ttf     Version 2.015  1000  0.175   0.175   0.175   0.175   0.225   0.605   0.572   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
NotoSans-Thin.ttf        Version 2.015  1000  0.127   0.127   0.127   0.127   0.172   0.575   0.570   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero
NotoSans-ThinItalic.ttf  Version 2.015  1000  0.131   0.131   0.121   0.121   0.172   0.565   0.550   uni02BB,uni02BC,quoteleft,quoteright,quotesingle,o,zero

$ uv run --quiet --with fonttools==4.69.1 --with brotli python -I scripts/ranges.py cmp/noto/*.ttf
6 fonts: U+02BB 0.127-0.220  U+02BC 0.127-0.221  U+2018 0.121-0.217  U+2019 0.121-0.217  U+0027 0.172-0.266  U+006F 0.563-0.625  U+0030 0.550-0.572

$ uv run --quiet --with fonttools==4.69.1 --with brotli python -I scripts/inspect.py cmp/noto/NotoSans-Regular.ttf
U+02BB uni02BB      adv 0.175 ink 0.151 lsb 0.012 rsb 0.012 gdef_class None
U+02BC uni02BC      adv 0.175 ink 0.151 lsb 0.012 rsb 0.012 gdef_class None
U+2018 quoteleft    adv 0.175 ink 0.151 lsb 0.012 rsb 0.012 gdef_class None
U+2019 quoteright   adv 0.175 ink 0.151 lsb 0.012 rsb 0.012 gdef_class None
U+0027 quotesingle  adv 0.225 ink 0.095 lsb 0.065 rsb 0.065 gdef_class None
U+006F o            adv 0.605 ink 0.496 lsb 0.055 rsb 0.054 gdef_class 1
composites using quoteright : napostrophe quotesinglbase uni02BC uni02B9 uni0313 uni0315 (6)
composites using quoteleft : uni02BB uni0312 (2)

$ uv run --quiet --with fonttools==4.69.1 --with brotli python -I scripts/widths.py cmp/inter-4.1/extras/ttf/Inter-*.ttf | column -t -s $'\t'
file                        version        upm   U+02BB  U+02BC  U+2018  U+2019  U+0027  U+006F  U+0030  glyphs
Inter-Black.ttf             Version 4.001  2048  0.315   0.353   0.353   0.353   0.372   0.625   0.711   uni02BB,quoteright,quoteleft,quoteright,quotesingle,o,zero
Inter-BlackItalic.ttf       Version 4.001  2048  0.315   0.395   0.395   0.395   0.372   0.625   0.711   uni02BB,quoteright,quoteleft,quoteright,quotesingle,o,zero
Inter-Bold.ttf              Version 4.001  2048  0.293   0.311   0.311   0.311   0.339   0.613   0.674   uni02BB,quoteright,quoteleft,quoteright,quotesingle,o,zero
Inter-BoldItalic.ttf        Version 4.001  2048  0.293   0.351   0.351   0.351   0.339   0.614   0.674   uni02BB,quoteright,quoteleft,quoteright,quotesingle,o,zero
Inter-ExtraBold.ttf         Version 4.001  2048  0.304   0.331   0.331   0.331   0.354   0.619   0.692   uni02BB,quoteright,quoteleft,quoteright,quotesingle,o,zero
Inter-ExtraBoldItalic.ttf   Version 4.001  2048  0.304   0.372   0.372   0.372   0.354   0.619   0.691   uni02BB,quoteright,quoteleft,quoteright,quotesingle,o,zero
Inter-ExtraLight.ttf        Version 4.001  2048  0.248   0.224   0.224   0.224   0.283   0.586   0.604   uni02BB,quoteright,quoteleft,quoteright,quotesingle,o,zero
Inter-ExtraLightItalic.ttf  Version 4.001  2048  0.248   0.266   0.266   0.266   0.283   0.586   0.604   uni02BB,quoteright,quoteleft,quoteright,quotesingle,o,zero
Inter-Italic.ttf            Version 4.001  2048  0.268   0.300   0.300   0.300   0.300   0.600   0.630   uni02BB,quoteright,quoteleft,quoteright,quotesingle,o,zero
Inter-Light.ttf             Version 4.001  2048  0.258   0.242   0.242   0.242   0.292   0.593   0.618   uni02BB,quoteright,quoteleft,quoteright,quotesingle,o,zero
Inter-LightItalic.ttf       Version 4.001  2048  0.258   0.283   0.283   0.283   0.292   0.593   0.617   uni02BB,quoteright,quoteleft,quoteright,quotesingle,o,zero
Inter-Medium.ttf            Version 4.001  2048  0.276   0.277   0.277   0.277   0.313   0.604   0.646   uni02BB,quoteright,quoteleft,quoteright,quotesingle,o,zero
Inter-MediumItalic.ttf      Version 4.001  2048  0.276   0.317   0.317   0.317   0.313   0.604   0.645   uni02BB,quoteright,quoteleft,quoteright,quotesingle,o,zero
Inter-Regular.ttf           Version 4.001  2048  0.268   0.261   0.261   0.261   0.300   0.600   0.631   uni02BB,quoteright,quoteleft,quoteright,quotesingle,o,zero
Inter-SemiBold.ttf          Version 4.001  2048  0.285   0.294   0.294   0.294   0.326   0.609   0.660   uni02BB,quoteright,quoteleft,quoteright,quotesingle,o,zero
Inter-SemiBoldItalic.ttf    Version 4.001  2048  0.285   0.334   0.334   0.334   0.326   0.609   0.659   uni02BB,quoteright,quoteleft,quoteright,quotesingle,o,zero
Inter-Thin.ttf              Version 4.001  2048  0.238   0.205   0.205   0.205   0.275   0.579   0.591   uni02BB,quoteright,quoteleft,quoteright,quotesingle,o,zero
Inter-ThinItalic.ttf        Version 4.001  2048  0.238   0.249   0.249   0.249   0.275   0.579   0.590   uni02BB,quoteright,quoteleft,quoteright,quotesingle,o,zero

$ uv run --quiet --with fonttools==4.69.1 --with brotli python -I scripts/ranges.py cmp/inter-4.1/extras/ttf/Inter-*.ttf
18 fonts: U+02BB 0.238-0.315  U+02BC 0.205-0.395  U+2018 0.205-0.395  U+2019 0.205-0.395  U+0027 0.275-0.372  U+006F 0.579-0.625  U+0030 0.590-0.711

$ uv run --quiet --with fonttools==4.69.1 --with brotli python -I scripts/inspect.py cmp/inter-4.1/extras/ttf/Inter-Regular.ttf
U+02BB uni02BB      adv 0.268 ink 0.146 lsb 0.062 rsb 0.061 gdef_class None
U+02BC quoteright   adv 0.261 ink 0.144 lsb 0.078 rsb 0.039 gdef_class None
U+2018 quoteleft    adv 0.261 ink 0.144 lsb 0.078 rsb 0.039 gdef_class None
U+2019 quoteright   adv 0.261 ink 0.144 lsb 0.078 rsb 0.039 gdef_class None
U+0027 quotesingle  adv 0.300 ink 0.095 lsb 0.103 rsb 0.103 gdef_class None
U+006F o            adv 0.600 ink 0.498 lsb 0.051 rsb 0.051 gdef_class 1
composites using quoteright : comma.tf semicolon.tf quotedblright quotedblright quotedblbase quotedblbase quotesinglbase comma semicolon uni037E (10)
composites using quoteleft : quotedblleft quotedblleft (2)

$ uv run --quiet --with uharfbuzz==0.57.0 python -I scripts/shape.py gh-release/sans-1.3.6/ibm-plex-sans/fonts/complete/otf/IBMPlexSans-{Regular,Italic,Bold}.otf cmp/noto/NotoSans-Regular.ttf cmp/inter-4.1/extras/ttf/Inter-Regular.ttf
IBMPlexSans-Regular.otf:  Ozbekiston 5.633 | 5.296 | 5.033 (+0.600 vs +0.263);  galaba 3.582 | 3.245 | 2.979 (+0.603 vs +0.266);  malumot 4.631 | 4.304 | 4.031 (+0.600 vs +0.273)
IBMPlexSans-Italic.otf:  Ozbekiston 5.477 | 5.115 | 4.877 (+0.600 vs +0.238);  galaba 3.693 | 3.346 | 3.093 (+0.600 vs +0.253);  malumot 4.563 | 4.223 | 3.970 (+0.593 vs +0.253)
IBMPlexSans-Bold.otf:  Ozbekiston 5.900 | 5.575 | 5.300 (+0.600 vs +0.275);  galaba 3.770 | 3.438 | 3.168 (+0.602 vs +0.270);  malumot 4.797 | 4.497 | 4.197 (+0.600 vs +0.300)
NotoSans-Regular.ttf:  Ozbekiston 5.460 | 5.460 | 5.285 (+0.175 vs +0.175);  galaba 3.346 | 3.306 | 3.171 (+0.175 vs +0.135);  malumot 4.448 | 4.438 | 4.273 (+0.175 vs +0.165)
Inter-Regular.ttf:  Ozbekiston 5.607 | 5.566 | 5.339 (+0.268 vs +0.227);  galaba 3.430 | 3.423 | 3.162 (+0.268 vs +0.261);  malumot 4.315 | 4.315 | 4.074 (+0.241 vs +0.241)

$ (cd gh-release/sans-1.3.6 && uv run --quiet --with fonttools==4.69.1 --with brotli python -I ../../scripts/issue_widths.py ibm-plex-sans/fonts/complete/otf/IBMPlexSans-{Regular,Italic,Bold}.otf)
IBMPlexSans-Regular.otf Version 3.006 U+02BB=0.600 U+02BC=0.600 U+2018=0.273 U+2019=0.273 U+0027=0.242 U+006F=0.560 U+0030=0.600
IBMPlexSans-Italic.otf Version 3.006 U+02BB=0.600 U+02BC=0.593 U+2018=0.273 U+2019=0.273 U+0027=0.233 U+006F=0.550 U+0030=0.600
IBMPlexSans-Bold.otf Version 3.006 U+02BB=0.600 U+02BC=0.600 U+2018=0.300 U+2019=0.300 U+0027=0.268 U+006F=0.564 U+0030=0.600

$ grep -n 'exemplarCharacters>' refs/cldr-uz.xml | head -1
1112:		<exemplarCharacters>[a b d e f g h i j k l m n o p q r s t u v x y z {oʻ} {gʻ} {sh} {ch} ʼ]</exemplarCharacters>

$ awk '/^02BB\t/,/^02BD\t/' refs/NamesList.txt | head -12; sed -n 2p refs/NamesList.txt
02BB	MODIFIER LETTER TURNED COMMA
	* typographical alternate for 02BD or 02BF
	* used in some Polynesian orthographies for glottal stop
	* Hawaiʻian: ʻokina
	* Tongan: fakauʻa
	x (combining turned comma above - 0312)
	x (nko low tone apostrophe - 07F5)
	x (left single quotation mark - 2018)
02BC	MODIFIER LETTER APOSTROPHE
	= apostrophe
	* glottal stop, glottalization, ejective
	* many languages use this as a letter of their alphabets
@@@	The Unicode Standard 18.0.0

```

## Derived numbers used in the draft

- Sans Regular: 0.600 / 0.273 = 2.198 → "about 2.2× U+2018/U+2019".
- Side bearings, Sans Regular TTF: uni02BB 0.250 + 0.232 = 0.482 em, ink 0.118; uni02BC 0.300 + 0.195 = 0.495 em, ink 0.105; quoteleft ink 0.158, bearings 0.071 + 0.044.
- "Wider than `o` in every style": Sans U+02BB 0.600 / U+02BC ≥ 0.585 vs `o` ≤ 0.564; Condensed 0.540 vs `o` ≤ 0.508; Serif 0.600 vs `o` ≤ 0.582.
- All three Plex families, all styles: U+2018/U+2019 range 0.205–0.300; `o` range 0.461–0.582 (min/max of the three ranges.py lines).
- Sans Var vs static Sans: U+02BB/U+02BC are identical (0.600; italic U+02BC 0.585–0.600; 0.540 at wdth 85), but quotes and `o` differ by up to 0.002 em at some instances (e.g. wght 500: U+2018 0.285 vs Medium 0.284, `o` 0.562 vs 0.564), so the draft claims only U+02BB/U+02BC for Var and the Google Fonts build.
- Old releases were measured for Regular and Italic only; the draft says so.
- Composites in the TTF build reference uni02BC (dcaron, lcaron, tcaron, Lcaron, uni0315) and uni02BB (uni0123, uni0123.alt01, uni0312); USE_MY_METRICS is never set on the uni02BB/uni02BC component, so the composites' advances come from their own hmtx entries. Components are placed by offset, so moving the outline of the encoded glyph (to tighten its side bearings) would move the caron/comma in the composites unless their offsets change.

## IBM/plex#575

```
gh issue view 575 --repo IBM/plex --json number,title,state,stateReason,createdAt,closedAt,author,comments
gh api 'repos/IBM/plex/issues/575/timeline?per_page=100' --jq '.[] | {event, actor: .actor.login, created_at, commit_id}'
```

- Title "Modifier letter apostrophe is hard to see", opened 2024-06-05 by flashymittens, state CLOSED, stateReason COMPLETED, closedAt 2024-06-05T13:18:59Z.
- Timeline: `closed` by flashymittens at 13:18:59, commit_id null; no cross-referenced PR or commit event.
- BoldMonday (2024-06-05): the glyph is used as the diacritic in dcaron, lcaron, tcaron, Lcaron; weight and proportions are correct for that purpose.
- flashymittens: L + U+02BC shows "lots of space"; BoldMonday: modifier letters "can be typed on their own and have their own spacing", but in many fonts serve as building blocks for accented glyphs. Author then cited the NamesList note that U+02BC is a letter in many alphabets and accepted "design choice".

## Duplicate search (all states, issues + PRs + comments + discussions)

1. `gh search issues --repo IBM/plex --include-prs "<q>"` for 02BB, 02BC, okina, ʻokina, Uzbek, uzbek, O'zbek, modifier letter — results: 02BC → #575 only; modifier letter → #575, #84 (2017, "Additional characters and diacritics", unrelated: asks for U+A789 etc.); others → none. The search API then hit its rate limit (shared with parallel sessions), so the rest was done on full dumps:
2. `gh api 'repos/IBM/plex/issues?state=all&per_page=100' --paginate` → 700 issues+PRs (#1–#746), titles+bodies grepped (case-insensitive) for: 02BB, 02BC, okina, ʻ, ʼ, uzbek, o['‘ʻ’]zbek, modifier letter, modifier apostrophe, apostrophe, hawai, turned comma, glottal, spacing modifier, too wide, ukrain, karakalpak, tutuq, width, spacing, sidebearing, side bearing, kerning. Relevant hits: #575 only. Incidental: #601 (release PR v1.1.0, lists 0x02BB 0x02BC as **added to Plex Sans JP**), #5 (2017, curly apostrophe in docs), #556 (Sans TC, U+02EA/U+02EB), #410/#641 (unrelated). "width"/"spacing"/"kerning" hits (78/17/5) checked by title: none about modifier letters or quotes.
3. `gh api 'repos/IBM/plex/issues/comments?per_page=100' --paginate` → 2425 comments, same patterns: hits only in #575 (and a false positive "0x031302BC" checksum in #402).
4. GraphQL `repository(owner:"IBM",name:"plex"){discussions(first:100){...}}` → 22 discussions, no hits.

Result: no open or closed issue about the advance width of U+02BB/U+02BC; #575 is the only related thread (closed, about visibility; spacing raised in its comments).

## Project rules / AI policy

```
gh api repos/IBM/plex/contents/ --jq '.[].name'          # no CONTRIBUTING*, no CODE_OF_CONDUCT
gh api repos/IBM/plex/contents/.github --jq '.[].name'   # only "workflows"
gh api repos/IBM/plex/contents/.github/ISSUE_TEMPLATE    # 404
gh api repos/IBM/plex/community/profile                 # contributing, issue_template, pull_request_template, code_of_conduct: null
gh api repos/IBM/.github/contents/ --jq '.[].name'      # SECURITY.md, profile (no org-wide CONTRIBUTING or templates)
gh api repos/IBM/plex/contents/README.md                 # 40 lines, no contribution or AI section
gh api repos/IBM/plex/contents/docs                      # release.md only (maintainer release steps)
```

No AI-contribution policy anywhere. Context: #745 (2026-12-01) says the reporter's AI assistant traced a GPOS bug; BoldMonday confirmed it the next day. Maintainers answer design reports within days (#723, #720, #745).

## Latest-release identification

- npm dist-tags.latest (2026-12-07): @ibm/plex-sans 2.0.0 (2026-11-18), @ibm/plex-sans-condensed 3.0.0 (2026-11-18), @ibm/plex-serif 2.0.0 (2026-02-02), @ibm/plex-mono 2.5.0 (2026-06-11), @ibm/plex-sans-variable 1.0.0 (2026-11-18). Master `packages/{plex-sans,plex-sans-condensed,plex-serif,plex-mono}/package.json` carry the same versions (2.0.0, 3.0.0, 2.0.0, 2.5.0).
- GitHub releases: `@ibm/plex-sans@1.3.6` (2026-11-18, "IBM PLEX SANS V3.6 - 2026-09-30", from PR #730) — woff2 byte-identical to npm 2.0.0; font nameID 5 "Version 3.006". `@ibm/plex-sans-variable@0.3.1` (tag misnamed `@ibm/plex-sans-condensed@0.3.1`) — TTFs byte-identical to npm @ibm/plex-sans-variable 1.0.0; nameID 5 "Version 3.000".
