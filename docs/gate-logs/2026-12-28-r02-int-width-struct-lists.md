# R02 — literal-prefix recursive sites and struct-field lists (2026-12-28)

Scope on `main` after PR #181 (`1b23bc1c9561a4b63a625d1ba2c373f808cf9b7c`);
gates run locally before this log was committed.

## Findings

* A reaching call behind number literals only is as safe as the
  first-operand site: operands materialize left to right into static
  pair slots, so a re-entrant (recursive) evaluation of the same text
  rewrites a literal operand's slot with the identical literal bits.
  The pending values the outer activation resumes with are unchanged.
  A name, string, or another call before the reaching call
  materializes a value the nested evaluation can overwrite, so those
  prefixes keep the integer kind.
* A struct's direct list field widens exactly like a named double
  literal: the scan marks `name.field` double when an element carries
  a double trigger (decimal, guarded run-time arithmetic, widened
  call), positionally or by name, and the initializer stores 8-byte
  elements through the pair path at top level and in a frame. Frame
  pairs descend exactly like a named double literal's (each element's
  absolute pair spills into the frame), so frame accounting scales by
  the element size. `text_has_dbl_name` had to learn the dotted
  `p.xs[i]` read so a mixed give over a widened field publishes double
  instead of tripping the integer-context refusal. A nested struct's
  list field keeps one-word elements; cross-scope field reads still
  refuse exactly as before.

## Probes (observed)

* `2 * rec(40)` recursive = `1.09951e+12`; mutual literal-prefix
  gives = `1.09951e+12`; name-prefix (`hold k = 46341; give k *
  rec(n - 1)`) still `0`.
* Decimal struct list `P { [1.5, 2.5] }` reads back `1.5`/`2.5`;
  call-element field widens the whole field (`4`,
  `2.14749e+09`); in-body field with a trailing local keeps frame
  neighbours intact (`21`); integer struct lists unchanged.

## Changes

* `tools/native32.sa`: `dbl_reach_first_ok` gains the literal-prefix
  (`cleanlit`) acceptance; new scan `dbl_scan_structlist` marks
  `name.field` double in the containing scope; `emit_struct_value`
  stores pair elements for a marked field (top-level literal baking,
  in-body FP-walk/call/convert routes, frame word accounting by
  element size); `text_has_dbl_name` recognizes dotted double-list
  reads. The 60-word frame refusal still applies to a wide field.
* Fixtures: `fp_int_width_struct_list` added (i386 8712; arm64 22868,
  rv64 25256; C-lane oracle -- the seed_min frontend refuses
  arithmetic over a struct-field read, so elements are shown one by
  one); literal-prefix recursive pin in `fp_int_width_index_calls`
  (i386 9079); name-prefix recursive pins and a nested-field pin in
  `fp_int_width_scope` (i386 8516). Ripple: `struct_list_field`
  8268 -> 8572 (AArch64/RV64IM goldens regenerated), output unchanged.

## Gates (local)

* `test-native32`, `test-native-arm64`, `test-native-riscv64`,
  `test-sxisaexec`, `test-fn-budget`, `test-doc-claims`,
  `verify-entry` — PASS (same pass as PR #181).
* Refusal matrix stays 156; census 1,192 `.sa` / 9,219,363 B (rebased onto current main thrice).
