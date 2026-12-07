target: IBM/plex
kind: issue
title: Sans, Serif, Sans Condensed: U+02BB ʻ and U+02BC ʼ are wider than `o`, leaving gaps in Uzbek words
template/policy notes: IBM/plex has no CONTRIBUTING, no .github/ISSUE_TEMPLATE, no PR template, no code of conduct (community profile: all null); the IBM/.github org repo holds only SECURITY.md and profile; README and docs/release.md say nothing about contributions or AI. No AI-contribution policy, so the R.6 footer is used as is. Maintainers (BoldMonday) answer design reports within days and accepted #745, whose reporter said an AI assistant traced the bug. Draft: plain issue, own minimal example (a 9-line fontTools script against the release zip), every number from verify/plex-modifier-letter-width.md, no owner email, no private-repo mention, no link to our repos.
duplicates checked: gh search (issues+PRs, all states) for 02BB, 02BC, okina, ʻokina, Uzbek, O'zbek, modifier letter → only #575 and the unrelated #84; search API then rate-limited, so full dumps were grepped instead: all 700 issues+PRs (#1–#746, titles+bodies), all 2425 issue comments, all 22 discussions, for 02BB, 02BC, okina, ʻ, ʼ, uzbek, o'zbek, modifier letter/apostrophe, apostrophe, hawai, turned comma, glottal, spacing modifier, too wide, ukrain, karakalpak, tutuq, width, spacing, sidebearing, kerning. Only related thread: #575 "Modifier letter apostrophe is hard to see" (closed 2024-06-05 by its author, no commit). It asked for a more visible U+02BC; spacing came up in its comments ("lots of space") and got the answer that uni02BC is the caron component of ď ľ ť Ľ. Nothing about U+02BB, Uzbek or ʻokina anywhere. This draft is a new issue that cites #575 and answers the component argument with data; a comment on closed #575 is the alternative (main session's call).
verdict: publish — new data beyond #575: U+02BB (not covered there), the Uzbek/Hawaiian use as letters, all families and styles of the latest release, comparison with Noto Sans and Inter, and the composites' metrics not depending on the encoded glyphs. Handoff premises corrected: the 0.6 em width did not come with #575 (same in v1.0.0, 2018, and v6.4.1, May 2024); "no width complaints" is not quite right, because the spacing was raised in #575's comments.
---
In IBM Plex Sans and Serif, U+02BB MODIFIER LETTER TURNED COMMA and U+02BC MODIFIER LETTER APOSTROPHE have a 0.600 em advance in every style (U+02BC in Sans italics: 0.585–0.600); in Sans Condensed, 0.540 em. That is wider than `o` and, in Sans Regular, 2.2× the width of U+2018/U+2019. In Sans Regular the ink is 0.118 em (U+02BB) and 0.105 em (U+02BC) wide, with 0.482 and 0.495 em of side bearings.

Uzbek Latin uses both as letters inside words: U+02BB in oʻ and gʻ, U+02BC as the tutuq belgisi, as in Oʻzbekiston, gʻalaba, maʼlumot (CLDR `uz` exemplar characters, [uz.xml#L1112](https://github.com/unicode-org/cldr/blob/fdc73fdd08c33471835e8ad85ccd3158def7e05f/common/main/uz.xml#L1112)). U+02BB is also the Hawaiian ʻokina and the Tongan fakauʻa ([NamesList 18.0](https://www.unicode.org/Public/18.0.0/ucd/NamesList.txt)). Set in Plex, each of these words has a gap of about half an em where the letter is.

Width of a word in Plex Sans Regular, em (HarfBuzz 15.0.0, default features):

| Word | Without the letter | With U+02BB / U+02BC | With U+2018 / U+2019 |
|---|---|---|---|
| Oʻzbekiston | 5.033 | 5.633 (+0.600) | 5.296 (+0.263) |
| gʻalaba | 2.979 | 3.582 (+0.603) | 3.245 (+0.266) |
| maʼlumot | 4.031 | 4.631 (+0.600) | 4.304 (+0.273) |

Advance widths in Regular, em:

| Font | U+02BB | U+02BC | U+2018 | U+2019 | U+0027 | `o` | `0` |
|---|---|---|---|---|---|---|---|
| IBM Plex Sans, npm 2.0.0 (font 3.006) | 0.600 | 0.600 | 0.273 | 0.273 | 0.242 | 0.560 | 0.600 |
| IBM Plex Sans Condensed, npm 3.0.0 (font 3.001) | 0.540 | 0.540 | 0.248 | 0.248 | 0.220 | 0.504 | 0.540 |
| IBM Plex Serif, npm 2.0.0 (font 3.006) | 0.600 | 0.600 | 0.268 | 0.268 | 0.241 | 0.564 | 0.600 |
| Noto Sans 2.015 | 0.175 | 0.175 | 0.175 | 0.175 | 0.225 | 0.605 | 0.572 |
| Inter 4.1 | 0.268 | 0.261 | 0.261 | 0.261 | 0.300 | 0.600 | 0.631 |

Across all 16 styles of each Plex family (Thin to Bold, Text, italics): U+02BB is 0.600 (Condensed 0.540), U+02BC 0.585–0.600 (Condensed 0.540), U+2018/U+2019 0.205–0.300, `o` 0.461–0.582. In IBM Plex Sans Var (npm 1.0.0) both are 0.600 at every named instance (0.540 at wdth 85; U+02BC 0.585–0.600 in the italic), and in the Google Fonts build (3.201) both are 0.600 at every named instance. Plex Mono is 0.600 for all seven characters, as expected for a monospace. Plex Sans Regular and Italic had the same values in v1.0.0 of this repository (font 2.1) and in v6.4.1 (3.005).

#575 asked for a more visible U+02BC. The spacing came up in its comments, and the answer was that uni02BC is the component of ď ľ ť Ľ. This issue is only about the spacing. In the TTF build, the composites that use these glyphs (dcaron, lcaron, tcaron, Lcaron, uni0315 for uni02BC; uni0123, uni0123.alt01, uni0312 for uni02BB) have their own advances, and the uni02BB/uni02BC component never carries USE_MY_METRICS. Moving the outlines of the encoded glyphs would move those components, so the composites would need new offsets or an unencoded copy of the current glyphs.

Expected: U+02BB and U+02BC spaced like U+2018 and U+2019, as in Noto Sans and Inter.

Our workaround: when we set Uzbek in Plex, we replace U+02BB/U+02BC with U+2018/U+2019, which are not the characters CLDR lists for Uzbek.

To reproduce with `ibm-plex-sans.zip` from the [@ibm/plex-sans@1.3.6 release](https://github.com/IBM/plex/releases/tag/%40ibm/plex-sans%401.3.6):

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

```
$ python widths.py ibm-plex-sans/fonts/complete/otf/IBMPlexSans-{Regular,Italic,Bold}.otf
IBMPlexSans-Regular.otf Version 3.006 U+02BB=0.600 U+02BC=0.600 U+2018=0.273 U+2019=0.273 U+0027=0.242 U+006F=0.560 U+0030=0.600
IBMPlexSans-Italic.otf Version 3.006 U+02BB=0.600 U+02BC=0.593 U+2018=0.273 U+2019=0.273 U+0027=0.233 U+006F=0.550 U+0030=0.600
IBMPlexSans-Bold.otf Version 3.006 U+02BB=0.600 U+02BC=0.600 U+2018=0.300 U+2019=0.300 U+0027=0.268 U+006F=0.564 U+0030=0.600
```

fontTools 4.69.1, uharfbuzz 0.57.0 (HarfBuzz 15.0.0), macOS.

---
_Generated by [Claude Code](https://claude.ai/code)_
