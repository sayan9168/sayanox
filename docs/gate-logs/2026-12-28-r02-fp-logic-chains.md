# R02 FP terms in logic chains (native32) — gate log (2026-12-28)

## Slice

The register boundary said FP terms inside `&&`/`||` chains "remain
refused" on native32. Probing (value terms, comparisons over double
arithmetic, double list elements and struct fields, parameters, call
results, parenthesised groups, `when`/`while` forms, short-circuited
`d / 0.0` terms) found the support already present end to end on i386,
AArch64 and RV64IM: `emit_chain_term` routes FP terms through
`emit_fp_expression` (bare double values as `!= 0.0`), so chains keep
their short-circuit jumps and answer 0/1. This slice therefore pins the
behavior instead of changing the emitter:

- `selfhost/native32_tests/fp_logic.sa` (+ frozen `.want`, 22 lines):
  double value/comparison/arithmetic terms, list element, struct field,
  parameter and call-result terms, value-form chains, `when`/`while`
  forms, and short-circuited zero divisors. Wired into the logic family
  of `test-sxisaexec`: i386 size pin 9116, repeatable encode, cross-ISA
  data compare, reviewed AArch64/RV64IM goldens, and a native_aot oracle
  (kind 2, as for `logic_value`, because the seed profile has no
  value-position chain).
- Refusal matrix 154 -> 156: `refuse/fp_logic_string.sa` (string term in
  a chain) and `refuse/fp_logic_len_double.sa` (`len(<double>)` inside a
  chain), both refused by name on every target.

## Divergence found (left open)

`(a && b) + 1` — a parenthesised chain as an arithmetic operand —
compiles and computes correctly on native32 (prints 2), but the
native_aot frontend refuses it (`sxc_native: expected )`). Pre-existing
native-lane gap, out of scope here; the fixture deliberately excludes
the form.

## Evidence

- `./sx target test-sxisaexec` PASS (SXISAEXEC-PARITY-OK), including the
  new fixture on all three targets, its goldens, and the 156-entry
  refusal matrix.
- Manual cross-checks: identical output on i386 (native run), AArch64
  and RV64IM (sxisaexec), sxc_native and native_aot oracles.
- Docs: NATIVE32.md logic paragraph and R02 boundary corrected from
  "not part of the guarantee" / "remain refused" to the pinned support.
