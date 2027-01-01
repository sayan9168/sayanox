# R02 — recursive pending-operand soundness (2027-01-01)

Scope on `main` after PR #197 (`bf1c768d50d60825b4b9e0810b7457c8b1b8cede`
merge); gates run locally before this log was committed.

## Findings

* Wrong answers, not refusals: a recursive double give behind a pending
  operand (base `give 1.5`, step `give n * rec(n - 1)`) printed garbage
  (`2.14434e+09`) instead of the C lane's `9`. The scan correctly kept
  the make on the integer result shape (the pending-operand guard
  `dbl_reach_first_ok`), but emission still published a value: the bare
  decimal base give went through the integer emitter, which pushes a
  double as two words, so the base case returned half a pair and the
  integer recursion multiplied the bits upward. The FP evaluator path
  has the mirror hazard: pending operands live in static pair slots a
  re-entrant activation overwrites.
* Shapes that already worked stay working: call-first recursive gives
  (`give rec(n - 1) * n`), invariant-parameter pending operands
  (`give m * rec(n - 1, m)`), and literal-constant group prefixes
  (`give (1 + 2) * rec(n - 1)`) publish double and matched the C lane
  before and after the fix.

## Probes (observed)

* Native vs C lane (seed_min + cc) matrix: pending-name, pending-group
  and mutually recursive pending forms now refuse by name; call-first,
  invariant-parameter and literal-group forms still match (`9`,
  `23.4375`, `13.5`); a pending whole-call operand in a hold
  (`hold y = g(2) * rec(n - 1)`) refuses at emission -- sound in
  general, since a non-constant callee's pending pair would be
  overwritten by the nested activation.
* Sibling bare-double contexts probed clean before the fix:
  `hold x = 1.5`, call argument `f(1.5)`, `when 1.5`, `xs[1.5]` and
  `x = 1.5` all matched the C lane; only the bare double give in an
  integer-shaped make published half a pair.

## Changes

* `tools/native32.sa`: `emit_fp_arith` refuses an expression whose
  pending operand would be overwritten by a callee chain re-entering
  the emitting body (the same `dbl_reach_first_ok` predicate the scan
  uses for double gives), and the integer-shape give path refuses a
  bare double give (decimal literal or stored double) by name -- every
  give in one make must publish the same shape.
* Fixtures: new `fp_recursive_first` (i386 8576; arm64 22868,
  rv64 25256) pins the sound recursive shapes; new refusal
  `refuse/fp_recursive_pending_give`; refusal matrix 156 -> 157.

## Gates (local)

* `test-native32`, `test-native-arm64`, `test-native-riscv64` — PASS.
* `test-sxisaexec`, `test-fn-budget`, `test-doc-claims`, `verify-entry`
  — run with the docs/manifest refresh in this slice.
* Refusal matrix 157; census 1,265 `.sa` / 9,595,196 B with this slice
  staged.
