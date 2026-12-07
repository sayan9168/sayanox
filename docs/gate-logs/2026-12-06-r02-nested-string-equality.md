# 2026-12-06 — parenthesised string comparisons (R02, native32)

## Scope

A parenthesised whole string `==` or `!=` comparison is an integer expression
operand, using the existing `string_eq` lowering to yield 0 or 1. Examples:
`(a == b) + 1`, `2 * (a != b)`, comparison results as numeric function
arguments, integer list/string indices and a numeric struct-field assignment.
Parentheses and surrounding integer operator precedence are preserved. Existing
short-circuit lowering remains responsible for `&&` and `||`.

This is not all of R02: unparenthesised larger comparison expressions may
still be refused, and a floating-point expression such as `(a == b) + 1.5`
is refused rather than lowered. Mixed string/number equality and adding a
numeric comparison result to a string remain errors. Runtime double support on
AArch64/RV64IM, wide arithmetic, runtime APIs, aggregates and GC remain open.

## Evidence

* `string_compare_nested.sa` exercises integer operators, nested groups,
  string concatenation, numeric calls, function bodies, list/string indexing,
  struct fields, conditions and short-circuiting with a side-effecting
  function that must not run. `string_compare_nested_body.sa` tests the
  comparison routine when the only comparison is in a function body.
  Both `.want` files match independent `native_aot` execution.
* The first fixture built deterministically twice per target, produced an
  8373-byte i386 image, had equal data segments across targets, and matched its
  oracle on i386 and under the AArch64/RV64IM emulator. The body-only fixture
  also built deterministically, matched its oracle on all three and had equal
  data segments (8284-byte i386 image).
* Three negative fixtures (`string_compare_nested_mixed`,
  `string_compare_nested_string_add` and `string_compare_nested_fp`) were
  refused by name on all three targets. They are registered in the refusal
  matrix (130 → 133); all 133 refusal fixtures were checked on each target.
  Both new positive fixtures are registered with `xc_aot_oracle` in the ISA gate.
* 915 pre-existing `(fixture, target)` pairs were compiled with the prior and
  current compiler, comparing exit status, stdout, diagnostics and ELF bytes:
  zero differences. This was a compile sweep, not execution of all images.
* The three complete ISA gates were subsequently rerun locally with the fixed
  list alias increment; see [its gate log](2026-12-06-r02-fixed-list-alias.md).
  These local checks are not a full guarded CI run.
