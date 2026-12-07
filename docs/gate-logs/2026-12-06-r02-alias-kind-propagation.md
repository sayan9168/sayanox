# 2026-12-06 — bidirectional double-list alias kinds (R02)

## Scope

The Sayanox `native32` compiler's double-kind scan now propagates a list's
8-byte element kind in both directions across `hold alias = source`, so a
double store or push through an alias promotes its original and sibling aliases
as well. Fixed and empty-origin lists, mutation, heap growth, recursive local
frames and chains are covered. Scope-local names remain separate. Inconsistent
scalar/list uses continue to be refused rather than reinterpreting storage.

The scope-table walker previously missed marks following other table entries;
it now skips each entry's closing delimiter. Inference runs to a monotone fixed
point instead of stopping at 64 rounds. Extra arguments cannot count as a
parameter upgrade: they are rejected by the regular arity check, rather than
keeping the fixed-point scan alive indefinitely.

This is still an i386 runtime-double feature. AArch64 and RV64IM refuse the
new fixtures because their native32 emitters do not have runtime double
support. At that point fixed-list push was still open; a later
[increment](2026-12-06-r02-list-growth-local.md) implements bounded growth.
General rebinding, list arguments/results, integer overflow parity, double struct fields, GC, and other R02 and language gaps are
not addressed here.

## Evidence

* `refuse_no_x87/fp_alias_kind_propagation.sa` tests fixed and growing lists,
  aliases and sibling chains, mutation, growth beyond 16 elements, recursive
  local lists and same-named integer lists in another function. The checked-in
  expected output matches native AOT, seed-min C, gen2 C and native32 i386.
* `refuse_no_x87/fp_alias_long_chain.sa` covers 70 aliases and verifies
  convergence beyond the former 64-round limit. It matches native AOT and
  gen2 C and runs on i386. Both new programs are named refusals on AArch64
  and RV64IM and are registered with the ISA gates.
* Two former alias-kind refusals became supported. Two new negative fixtures
  cover a scalar indexed as a list and a double-valued extra call argument; all
  three targets refuse them. The main refusal matrix remains 141, and the
  no-x87 matrix rises from 16 to 18.
* `./sx target test-native32 test-native-arm64 test-native-riscv64` passed
  after the final compiler and fixture changes. The existing oversized-literal
  C tests emitted two overflow warnings. The 963-pair compile sweep against the
  pre-increment compiler found differences only in the new long-chain fixture
  (three target pairs); 960 other fixture/target results, diagnostics and ELF
  bytes were unchanged. This was compilation comparison, not execution of all
  960 images. Full guarded CI was not run.
* `./sx target test-doc-claims`, `./sx target test-fn-budget`,
  `sha256sum -c bootstrap/sx.sha256`, `./sx verify-entry` and
  `git diff --check` also passed locally.
