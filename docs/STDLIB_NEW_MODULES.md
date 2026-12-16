# stdlib additions — R07 Stages 1 and 2

## Stage 1 — December 2026 utility modules

The four December additions are now **maintained modules**, not example-only
files. Their broken example contracts were repaired before promotion, and the
configuration half of `sxlog.sa` was extracted as `stdlib/sxcfg.sa` so users of
the logger do not inherit the CSV/INI dependency graph.

| Module | Maintained contract | Example | Independent acceptance |
| --- | --- | --- | --- |
| `stdlib/sxlog.sa` | Explicit persistent `SxLogger` / `SxLogEvent`; levels 0–4; reversible single-line byte escaping; 16,384-byte message / 65,544-byte record caps; saturating counters | [`sxlog_demo.sa`](../examples/sxlog_demo.sa) | [`stdlib_sxlog_test.sa`](../selfhost/stdlib_sxlog_test.sa) + `.want`, four backends |
| `stdlib/sxcfg.sa` | Strict flat `key=value` table; no sections or inline comments; duplicate/malformed refusal; present-empty vs absent lookup; 16,384 source bytes, 256 entries, 128-byte keys, 4,096-byte values, 65,536 packed bytes | [`sxcfg_demo.sa`](../examples/sxcfg_demo.sa) | [`stdlib_sxcfg_test.sa`](../selfhost/stdlib_sxcfg_test.sa) + `.want`, four backends |
| `stdlib/sxretry.sa` | Integer-only caller-driven linear/exponential delays and plans; 1–50 attempts, ordinals 0–49, exact-integer millisecond saturation, `-1` / `[0]` refusal; no sleeper or callback scheduler | [`sxretry_demo.sa`](../examples/sxretry_demo.sa) | [`stdlib_sxretry_test.sa`](../selfhost/stdlib_sxretry_test.sa) + `.want`, four backends |
| `stdlib/sxcli.sa` | User-argument indexing excluding argv0; exact flags, separate and `=value` options, missing/empty distinction, option-aware positionals, `--`, numeric diagnostics and bounded usage helpers | [`sxcli_demo.sa`](../examples/sxcli_demo.sa) | [`stdlib_sxcli_unit_test.sa`](../selfhost/stdlib_sxcli_unit_test.sa) and [`stdlib_sxcli_test.sa`](../selfhost/stdlib_sxcli_test.sa) + `.want`, four backends / 14 real-argv vectors |
| `stdlib/sxbn.sa` | Bengali greeting and exact-integer cardinal words for 0–99 from pinned Unicode CLDR `%spellout-cardinal`; non-integer/out-of-range refusal | [`sxbn_demo.sa`](../examples/sxbn_demo.sa) | [`stdlib_sxbn_test.sa`](../selfhost/stdlib_sxbn_test.sa) + `.want`, all 100 CLDR entries, four backends |

## Repairs relative to the example-only snapshot

* **`sxlog`:** `hold SXLOG_LEVEL = ...` inside a typed function shadowed rather
  than updated the global, and `seed-min` rejects that mutation pattern. The
  maintained API therefore carries logger state explicitly. CR/LF, backslash,
  TAB, C0 and DEL are escaped so an untrusted message cannot forge records.
* **`sxcfg`:** Sayanox lists contain numbers, not strings; the old parser's
  `push(out, line)` was not a portable representation. The maintained facade
  uses validated `csv_table` frames and INI's O(N log N) duplicate detector.
  A frame-cursor rewrite keeps the 256-entry and forged-table suite at linear
  / linearithmic cost instead of repeatedly validating through `ct_cell`.
* **`sxretry`:** linear delay is implemented, the old 100-vs-50 cap disagreement
  is resolved at 50, and fractions, negative ordinals, inverted bounds and
  values outside the exact IEEE-double integer window refuse explicitly.
  `sxretry_linear(n)` remains only as a compatibility alias for attempt
  clamping; new code should call `sxretry_linear_ms`.
* **`sxcli`:** runtime `arg_count()` includes the executable and `arg(0)` is its
  path on all four backends. The old `has_args()` was consequently always true.
  User index 0 now maps to `arg(1)`. Use `--key=-1` for a dash-leading value;
  attached `-ovalue` is intentionally not syntax (`-o=value` and `-o value`
  are). Option specs are comma-separated exact keys, at most 64 entries /
  1,024 bytes; at most 4,096 user arguments of 16,384 bytes each are accepted.
* **`sxbn`:** mechanical “tens + digit” compounds were replaced with the actual
  CLDR cardinals (for example পঁচিশ, বিয়াল্লিশ, নিরানব্বই), including য় and
  standard 16–18 / 20 / 70–90 forms. Source pin: Unicode CLDR
  `common/rbnf/bn.xml` commit
  `3d45043d9cb2a93992c9970b38285bf6800a6e0c`; see `LICENSE-UNICODE`.

## Oracle and gate

Expected files were generated independently of Sayanox: a Python byte/state
model for logging, a separate flat parser/writer for configuration, exact
Python integers for retry, a Python argv model for CLI, and direct extraction
of the pinned CLDR XML for Bengali. The fixtures also check malformed and
boundary inputs, persistence, forged states/tables, counter/integer saturation,
16 KiB / 65 KiB limits, 4,097 arguments and a 16,385-byte argument.

Run the focused gate after building the Sayanox target tool:

```sh
./sx tool sxbuild
./tools/sxbuild target test-stdlib-r07
```

`ep_r07_stage1()` is also called unconditionally by `test-stdlib-next`, so the
normal `./sx ci` aggregate cannot bypass it. Every fixture is compiled and
executed on `seed-min`, `gen2`, `native_aot` and `sxc_native`, with byte-for-byte
oracle and cross-backend comparisons.

## Stage 2 — Unicode boundaries, bidi and DUCET collation

Four Unicode 17.0.0 modules are now maintained alongside the existing UTF-8,
width, grapheme, word, identifier, normalization and casing layers. Each names
`u8_*` directly to preserve the bootstrap loader's no-diamond rule, so import
`stdlib/utf8.sa` first; none delegates segmentation or collation to a host
library.

| Module | Default standard and scope | Explicit boundary |
| --- | --- | --- |
| `stdlib/usentence.sa` (`usb_*`) | UAX #29 rev 47 SB1–SB11/SB998; scalar and UTF-8 boundaries, counts and slicing | No CLDR abbreviations or locale tailoring |
| `stdlib/uline.sa` (`ulb_*`) | UAX #14 rev 55 LB1–LB31; LB/GC/EAW/emoji-driven LB1 resolution, scalar and UTF-8 boundaries and slicing | No dictionary/locale tailoring, hyphenation, rich-text runs or shaping |
| `stdlib/ubidi.sa` (`ubd_*`) | UAX #9 rev 51 BD1–BD16/P1–P3/X1–X10/W1–W7/N0–N2/I1–I2/L1–L2; brackets, mirroring, paragraphs, lines and visual order | No HL2–HL6 overrides, locale tailoring or L3 font shaping |
| `stdlib/uca.sa` (`uca_*`) | UTS #10 rev 53 DUCET; NFD, contractions, implicit weights, strengths 1–5, Non-ignorable/Shifted flat numeric keys | Untailored only: no CLDR/locale rules, NFKC, backwards accents, case-first, Blanked or Shift-Trimmed |

All four accept at most 4,096 input scalars. Scalar-list APIs preserve U+0000;
string APIs require well-formed NUL-free UTF-8. UCA additionally accepts the
entire numeric `0..0x10FFFF` domain (including surrogate code points required
by the official numeric conformance rows), caps NFD at 16,384 scalars and CEs
at 73,728, and returns `[]` / `-2` for invalid public operations as documented
in [STDLIB](STDLIB.md).

The official payloads are pinned byte-for-byte in
[`stdlib_r07_unicode_provenance.tsv`](../selfhost/stdlib_r07_unicode_provenance.tsv):
local and upstream paths, `unicode-org/unicodetools` commit
`ecd26be2e82be37609090942c14e518e57e905d8`, Git blob IDs, byte sizes and
SHA256 digests. `LICENSE-UNICODE` covers them. Acceptance replays all 512
sentence rows, all 19,338 line-break rows, all 91,707 `BidiCharacterTest` rows
plus 770,241 `BidiTest` invocations, and all 208,070 NON_IGNORABLE plus
229,860 SHIFTED UCA rows with zero conformance failures. Raw-table/UCD and
differential depth fixtures plus compact four-backend companions are detailed
with live expectation counts in [STDLIB](STDLIB.md).

The modules coexist in one compilation unit:

```sayanox
use "stdlib/utf8.sa"
use "stdlib/usentence.sa"
use "stdlib/uline.sa"
use "stdlib/ubidi.sa"
use "stdlib/uca.sa"

hold sentences = usb_breaks("Hi. There.")  // [0, 4, 10]
hold lines = ulb_breaks("a b")             // [0, 2, 3]
hold bidi = ubd_resolve("abc", 0)           // base level 0
show uca_compare("é", "é", 0, 5)      // canonical-equivalent: 0
show uca_compare("a-b", "ab", 1, 3)         // shifted at tertiary: 0
```

Run the focused gates after building the driver:

```sh
./sx tool sxbuild
./tools/sxbuild target test-stdlib-r07-unicode-compact
./tools/sxbuild target test-stdlib-r07-unicode
```

`ep_r07_stage2()` is also called unconditionally by `test-stdlib-next`.
Compact fixtures run on all four backends; official and depth corpora run on
`seed-min`, `gen2` and `sxc_native`, intentionally excluding bounded
`native_aot` for those large generated sources and run-time corpora.
