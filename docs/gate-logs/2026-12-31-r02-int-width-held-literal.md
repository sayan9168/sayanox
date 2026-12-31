# R02 — held-literal recursive prefixes (2026-12-31)

Scope on `main` after PR #192 (`4871bcf4677e217b75c4e94a65949fa9ab07c86b`);
gates run locally before this log was committed.

## Findings

* Probes first closed two supposed gaps: pushing or assigning a bare
  double name into a plain list already widens it, and cross-scope
  reads (a top-level list or struct field referenced from a make
  body) refuse in the C lane too -- bodies are lexically isolated in
  both frontends, so that is a shared boundary, not a native32 gap.
* The remaining prefix divergence: `hold k = 2; give k * rec(n - 1)`
  computed the C lane's 2^40 while native32 wrapped to 0. A literal
  binding materializes identical bits in every activation, so the
  prefix is exactly as safe as a literal operand -- provided the
  variable is bound once at body top level and never assigned.

## Probes (observed)

* Direct held-literal = `1.09951e+12`; mutual held-literal =
  `1.09951e+12`; decimal held-literal `1.5` depth 10 = `115.33` --
  all matching the C lane.
* Reassigned after the literal hold (`k = 3`) stays integer (the
  scan's assignment check fires); a computed hold (`hold k = n + 1`
  with a double-marked k) refuses as before.

## Changes

* `tools/native32.sa`: new predicate `dbl_held_literal` (single
  top-level numeric-literal hold, no other assignment in the body,
  read from `fn_bodytbl`); `dbl_reach_first_ok` keeps the clean
  prefix for such a name.
* Fixtures: new `fp_int_width_held_literal` (i386 8632; arm64 22868,
  rv64 25256; C-lane oracle). `fp_int_width_scope`'s two literal-hold
  pins became computed holds (`46341 + 0`) so they keep pinning the
  unsafe shape; output and size (8500) unchanged.
  `fp_int_width_index_calls` is back to its 8-make limit shape
  (9119) with its header naming the new fixture.

## Gates (local)

* `test-native32`, `test-native-arm64`, `test-native-riscv64`,
  `test-sxisaexec`, `test-fn-budget`, `test-doc-claims`,
  `verify-entry` — PASS (same pass as PR #192).
* Refusal matrix stays 156; census 1,217 `.sa` / 9,453,090 B.
