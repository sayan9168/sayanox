# R02 integer-width in-body and multi-call sites (native32) — gate log (2026-12-28)

## Slice

Widened makes could be consumed as FP operands only at top level, one
call per line, and never inside a logic chain. Every other site of the
make kept the whole make on the 32-bit result kind, so e.g.

```
make big(n: num) -> num { give n * n }
make use(n: num) -> num {
  hold y = big(n) + 1
  show y
  give 0
}
show use(46341)   // printed -2.14748e+09 and 0; the C lanes print 2.14749e+09
```

This slice extends the call-site eligibility rule
(`dbl_call_uses_show_or_top_level_store`) instead of the emitter — the
FP evaluator already materializes call operands in bodies, and the
store/show/condition routes already consume double results there:

- `tools/native32.sa`: new `dbl_fp_arith_operand_all` — the FP-operand
  shape for one **or several** calls of the same make on a line (every
  call at bracket depth 0 joined by a top-level arithmetic/comparison
  operator; each operand pair is a fresh static slot, so several calls
  are as safe as one). New `dbl_cond_operand_ok` — a `when`/`while`
  condition split at depth-0 `&&`/`||`, requiring the operand shape in
  every term that calls the make. The eligibility scan accepts, in any
  scope: whole-call and FP-operand `show`; whole-call and FP-operand
  `hold`/assignment to a scalar slot (top-level destinations still
  verified with `dbl_top_level_scalar_slot`); FP-operand conditions
  (also chained); and whole-call or FP-operand `give` lines handing
  the result on. In-body FP-operand sites additionally require
  `fn_reaches(callee, containing body) == 0`: a pending operand pair
  is a static slot, and only a callee chain that re-enters the same
  body can re-evaluate the site and overwrite it. Whole-call sites
  copy the result pair out before anything else runs (whole-call
  `show` in a body was always accepted), so they need no guard.
- `selfhost/native32_tests/fp_int_width_body_calls.sa` (+ frozen
  `.want`): in-body `show`/`hold`/assignment/whole-call hold of
  `big(n) + 1`, an in-body logic-chain condition, guarded call-mixed
  and double-call (`big(n) + big(n)`) gives, top-level multi-call
  lines (same make twice, two different makes, stored), and a
  top-level logic-chain condition; wired through
  `xc_native_width_store` (C-lane oracle on i386, emulator output on
  AArch64/RV64IM; sizes 8892 / 22868 / 25256).
- `fp_int_width_scope.sa` grows the remaining pins: a recursive
  arithmetic give (`grow(1)` still wraps, `-2.14748e+09`) and a mutual
  pair whose callee chain reaches the host body (`host(2)` still
  wraps, `-2.14743e+09`); sizes 8500 / 22868 / 25256.

## Side effects (audited, accepted)

Existing fixtures that widened because a recursive whole-call hold
site is now accepted (result copied out first — no pending pair):

- `list_set` (`change`): i386 pin 8268 -> 8540; AArch64/RV64IM goldens
  regenerated; exempted from raw cross-ISA data compare in the
  list-write family (deterministic image, machine-code golden and
  shared output oracle still checked per target).
- `list_grow_local` (`collect`): i386 pin 8258 -> 8530; exempted from
  raw cross-ISA data compare in `xc_text_oracle` beside the other
  runtime-FP fixtures.
- `list_grow_extra` (`visit`): AArch64/RV64IM goldens regenerated
  (i386 size pin unchanged).

Outputs are unchanged everywhere (small values). Verified unchanged:
the budget gate (12 accepted / 22 refusals, chain pins intact),
`fp_call_width` (its forms were already accepted at top level), and
`test-sxisaexec` (recursion/`fn` fixtures: self- and mutually
recursive FP-operand sites are rejected by the `fn_reaches` guard, so
`fib`-style gives keep the integer kind).

## Still 32-bit in this slice

Recursive and mutually recursive FP-operand sites (the callee chain
reaches the containing body — including the make itself), calls
nested in another call's arguments or a parenthesised group,
`exit(...)`/`push(...)` contexts, logic chains in value position
(`show`/`hold` of a chain), calls in list elements, and mixed gives
reading a struct field. The refusal matrix stays 156 (no shape became
refused; sites that were legal-but-wrapped are now legal-and-double
only where every site of the make passes the guard).

## Verification (local, this slice)

`test-native32`, `test-native-arm64`, `test-native-riscv64`,
`test-sxisaexec`, `test-fn-budget` and `test-doc-claims` pass;
`./sx verify-entry` passes. Census after staging: 1,143 tracked
`.sa` files, 8,543,162 bytes.
