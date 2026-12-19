# 2026-12-08 — scoped run-time integer width on native32 (R02)

## What landed

* No-call run-time integer arithmetic preserves the C lanes' double result in
  the gated scalar contexts on all three native32 targets: i386 uses x87,
  AArch64 uses hardware FP, and RV64IM uses an integer-only software-FP helper.
  This covers direct `show`, numeric `when`/`while` conditions, scalar `hold`
  initialization and reassignment, plus eligible arithmetic-only `give`
  results. Literal-only expressions continue to fold on every target.
* An otherwise-integer `make` may use the double result ABI only when every
  call site consumes the whole result in `show` or stores/assigns it directly
  to a top-level scalar slot, and no return path mixes the arithmetic with a
  call. Other call-site shapes keep the integer ABI. A make-local scalar
  initialized by no-call arithmetic can be returned through the eligible
  whole-call path.
* The widening is deliberately not a general integer retype. Integer-list
  elements, call-mixed arithmetic and results from call-mixed or otherwise
  ineligible makes remain on the existing 32-bit path. Broader expression
  contexts (including logic chains and nested/multiple comparisons) are not
  added by this change. Existing double slots and their target-specific
  arithmetic remain unchanged. R02 remains open.

## Regression and pins

* `selfhost/native32_tests/fp_int_width.sa` covers direct display, a numeric
  condition, a literal-only product, `square(0)` and `square(46341)`. The C
  lane's five output lines are pinned by `fp_int_width.want` and match on all
  three targets:

  ```text
  2.14749e+09
  1
  2.14749e+09
  0
  2.14749e+09
  ```

  Images are deterministic at 8604 bytes on i386, 14676 on AArch64 and 17064
  on RV64IM. The i386 C-output lane is checked directly; the two ELF64 outputs
  are executed under `sxisaexec` against the same oracle.
* `selfhost/native32_tests/fp_int_width_store.sa` covers a stored and
  reassigned product, a make-local product returned through a whole-call
  `show`, a caller-held make result and assignment of a make result to an
  existing top-level scalar. All five lines match the C-lane oracle on all
  targets:

  ```text
  2.14749e+09
  2.14753e+09
  2.14749e+09
  2.14749e+09
  2.14749e+09
  ```

  Images are deterministic at 8668 bytes on i386, 14676 on AArch64 and 17064
  on RV64IM. The i386 gate also builds and runs the independent C output lane;
  AArch64/RV64IM run under `sxisaexec`.
* `selfhost/native32_tests/fp_int_width_scope.sa` protects the unchanged
  boundaries: integer-list elements, a stored result from a call-mixed make,
  and arithmetic mixed with a call. These native32-specific 32-bit results are
  pinned separately from the C-lane oracle:

  ```text
  -2.14748e+09
  -2.14743e+09
  -2.14743e+09
  ```

  Its deterministic image is 8252 bytes on each target.

## Gates

All three native target gates passed on the final feature source state:

* `./sx target test-native32` — exit 0; includes the C-lane oracle and i386
  execution.
* `./sx target test-native-arm64` — exit 0; includes `sxisaexec` execution.
* `./sx target test-native-riscv64` — exit 0; includes `sxisaexec` execution.
* `./sx target test-doc-claims` — exit 0; current-guide consistency and
  negative controls.
* `./sx target test-fn-budget` — exit 0 after updating the cross-ISA budget
  check: the four width fixtures now carry architecture-specific runtime-FP
  work areas, so ELF64 helper-load headers are validated instead of comparing
  incompatible data tails; the i386 output and independent budget-model checks
  remain pinned.
* `sha256sum --check docs/full-language-v1.sha256` and
  `sha256sum --check bootstrap/sx.sha256` both exited 0 with every listed entry
  verified after the current-main reconciliation and manifest refresh.
* `git diff --check` passed on the reconciled worktree.
