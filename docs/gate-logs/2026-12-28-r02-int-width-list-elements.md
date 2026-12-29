# R02 integer-width arithmetic list elements (native32) — gate log (2026-12-28)

## Slice

The guarded scalar widening kept run-time arithmetic at 32-bit inside
list elements: `[a * b]` with `a = b = 46341` stored the wrapped word
and printed `-2.14748e+09` where the C lanes hold `2.14749e+09`
(`fp_int_width_scope.sa` pinned that wrap). A list's element kind is a
whole-scope decision taken by the fixed-point double scan, so this
slice widens the scan and the element stores together:

- `tools/native32.sa`: new `dbl_elem_wide` (arithmetic operator
  present, no comparison token, and the scalar rule's
  `needs_fp_arith` guards -- no call, no logic chain, no string
  value, no multiple/nested comparison, not a small literal fold).
  `dbl_scan_scope` marks a named list double when any element passes
  it, exactly as a decimal/dbl-name/big-literal element already did;
  `dbl_scan_calls` takes the same trigger for a literal argument so
  the callee parameter earns the double-list mark, and
  `emit_list_arg_literal` takes it for its local element size.
  New `dbl_elem_fp_ok` (arithmetic present; no comparison, logic or
  string value) routes element/value stores into an already-double
  list through `emit_fp_expression` at all four store sites -- named
  literal, literal argument, `push`, indexed assignment -- so integer
  operands are converted one by one instead of the whole expression
  wrapping through a 32-bit intermediate first.
- `selfhost/native32_tests/fp_int_width_list.sa` (+ frozen `.want`):
  `[a * b, 2]` at top level, `[n * m, n + m]` in a body whose `give`
  sums the elements, `[1.5, a * b]` and `[a * b, 1.5]`, a literal
  `[a * b, 3]` argument to a list parameter, indexed assignment of a
  product into a decimal list, and `push` of a product into a widened
  list; wired through `xc_native_width_store` (C-lane oracle on
  i386, emulator output on AArch64/RV64IM; sizes 9104 / 22868 /
  25256).
- `fp_int_width_scope.sa` shrinks to the remaining boundary it now
  pins alone: bare-name and literal elements (`[a, b]`; sizes
  8492 / 22868 / 25256).

## Side effects (audited, accepted)

Existing fixtures that widened because they hold guarded arithmetic
elements: `list_expr` (`calc`/`spread` bodies and the top-level list;
i386 pin 8612 -> 8876 in both the ISA gate and the budget gate's
pre-existing size list, AArch64/RV64IM goldens regenerated) and the
runtime-FP oracle fixtures `list_fixed_alias` (8272 -> 8652) and
`list_literal_grow_reset` (8333 -> 8713). The last two joined
`list_literal_grow` in `xc_text_oracle`'s exemption from raw
cross-ISA data comparison (i386 x87 pairs vs the ELF64 helper ABI;
deterministic encode, ELF header and the shared output oracle are
still checked). Outputs are unchanged everywhere (small values;
integral doubles print with the same `%g` spelling). Verified
unchanged by size and gate: `fp_list` (8992), `fp_list_grow` (9072),
`list_grow` (8316), `list_num` (8612), `list_neg` (8800), `list_set`
(8268) and `struct_list_field` (8268 -- struct-field lists are not
scanned and keep the integer element path).

## Still 32-bit in this slice

Bare-name, literal, call and comparison elements; struct-field list
elements; lists grown from `[]` by `push` alone (the push value keeps
the integer route into a not-yet-double list); in-body arithmetic
call sites, multi-call lines and logic-chain sites. The refusal
matrix stays 156 (no shape became refused; guarded shapes that were
legal-but-wrapped are now legal-and-double, and the store-site
routing only fires inside lists the scan already marked double).

## Verification (local, this slice)

`test-native32`, `test-native-arm64`, `test-native-riscv64`,
`test-sxisaexec`, `test-fn-budget` and `test-doc-claims` pass;
`./sx verify-entry` passes (`sx` itself is unchanged -- the widened
emitter lives in `tools/native32.sa`, rebuilt into the ignored
`tools/native32` artifact by the target builds). Census after
staging: 1,142 tracked `.sa` files, 8,535,063 bytes.
