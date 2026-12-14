# 2026-12-08 — scoped run-time integer width on native32 (R02)

## What landed

* On i386, a no-call run-time integer arithmetic expression used directly by
  `show` or a numeric `when`/`while` condition uses the x87 path, preserving the
  C lanes' double result instead of wrapping a 32-bit word. With `a` and `b`
  holding 46341, `show a * b` prints `2.14749e+09`, and `when a * b > 0`
  enters its body.
* A no-call, non-comparison arithmetic `give` in an otherwise-integer `make -> num` can also
  use the double result ABI on i386, but only when the function has no
  call-bearing `give` and every caller consumes the whole call directly in
  `show`. `square(46341)` therefore prints `2.14749e+09` on i386, matching the
  C lane. AArch64/RV64IM keep the integer-returning 32-bit path and print
  `-2.14748e+09`.
* The scope remains intentionally narrow: ordinary integer slots, integer-list
  elements, call results saved by the caller, and arithmetic mixed with a call
  stay 32-bit. A make result used anywhere other than a whole-call `show` also
  keeps its integer ABI. Return promotion is limited to arithmetic-only gives;
  comparison-valued returns remain integers. Nested/multiple comparisons, logic
  chains, strings and calls are not routed through the new no-call x87 arithmetic
  path. Already-double slots and the existing double-function ABI are unchanged.

## Regression and pins

* `selfhost/native32_tests/fp_int_width.sa` covers direct display, the numeric
  condition, a literal-only product, `square(0)` and `square(46341)`. Its i386
  output is:

  ```text
  2.14749e+09
  1
  2.14749e+09
  0
  2.14749e+09
  ```

  The seed C lane matches all five lines. `fp_int_width.want` is the C oracle.
  AArch64 and RV64IM intentionally retain the variable-product wrap; their
  output is pinned by `fp_int_width_no_x87.want`.
* `selfhost/native32_tests/fp_int_width_scope.sa` protects the unchanged
  boundaries. It pins 32-bit results for an arithmetic value stored in a scalar,
  an integer-list element, a `make` result saved by its caller, and a `give`
  that mixes arithmetic with a call. These are intentionally native-only
  expectations rather than C-lane parity claims:

  ```text
  -2.14748e+09
  -2.14748e+09
  -2.14748e+09
  -2.14743e+09
  ```

* `fp_int_width` image sizes are 8604 bytes on i386 and 8256 bytes on both
  AArch64 and RV64IM. The boundary fixture is 8256 bytes on all three targets.
  The i386 pins for existing fixtures that now return arithmetic through the
  x87 ABI were refreshed (including `list_body`, `list_neg`, `list_expr`,
  `list_call`, `list_index`, `struct_num`, `fn`, and `string_compare_nested`).
  Their output oracles remain checked; cross-ISA raw-data comparisons are
  skipped only where i386-only x87 result/formatter data changes the payload.

## Gates

All three native target gates passed on the final source state:

* `./sx target test-native32` — exit 0; includes the C-lane oracle and i386
  execution.
* `./sx target test-native-arm64` — exit 0; includes `sxisaexec` execution.
* `./sx target test-native-riscv64` — exit 0; includes `sxisaexec` execution.
