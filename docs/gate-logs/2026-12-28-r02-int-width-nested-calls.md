# R02 integer-width nested/grouped sites, call elements and value chains (native32) — gate log (2026-12-28)

## Slice

After the in-body/multi-call slice, three consumption shapes still kept
a widened make on the 32-bit kind: the result nested inside a group or
another call's arguments (`(big(n) + 1) * 2`, `plus1(big(n) + 1)`), a
widened call stored as a list element (`[big(n) + 1]`), and a logic
chain in value position (`hold ok = big(n) > 0 && ...`). Probing showed
the emitter already handled all three once the make was widened (the
FP evaluator recurses into groups, call arguments convert per the
fixed-point parameter kinds, list elements FP-evaluate, chain terms
route through `emit_fp_expression`); only the eligibility scan blocked
them. This slice relaxes the scan:

- `tools/native32.sa`: new `dbl_fp_arith_operand_inner` — every call of
  the make sits outside an **index** bracket. Parenthesis depth is
  unrestricted (groups and call arguments are fine); a `[` opens an
  index bracket only when the previous significant character ends an
  operand (name char, `)`, `]`), so list-literal brackets do not
  reject while `xs[f()]` still keeps the integer kind. New
  `dbl_value_operand_ok` — the inner shape for plain values, the
  per-term chain rule (`dbl_cond_operand_ok`, now term-checked with
  the inner shape) when the value holds a logic chain. All operand
  forms (show/hold/assignment/give, any scope) use it, keeping the
  `fn_reaches` guard for in-body sites. List-literal and struct-literal
  destinations pass the destination check (`dest_ok`).
- Storing sites (hold/assignment/give, whole-call or operand) inside a
  body with an unguarded call-mixed give (`body_has_bad_mixed_give`)
  keep the callee integer (`home_bad`): such a body publishes integer
  results from every give, and the emitter cannot convert a stored
  double value (or a double-list element read) in an integer `give`.
  `show` sites in such bodies stay accepted (the value never reaches a
  give). This is what keeps `list_call`'s `add` integer — `recur`'s
  recursive mixed give makes its body integer-publishing — while
  `build`'s element sites in the same file stay consistent with the
  integer kind.
- `selfhost/native32_tests/fp_int_width_nested_calls.sa` (+ frozen
  `.want`): grouped and grouped-whole calls, a call nested in another
  call's arguments at top level and in a body, call elements in a
  named list, a body-local list, and a literal argument, value chains
  in hold and show, and a nested struct initializer; wired through
  `xc_native_width_store` (C-lane oracle on i386, emulator output on
  AArch64/RV64IM; sizes 9040 / 22868 / 25256).
- `fp_int_width_scope.sa` grows the index-consumption pin
  (`keys3[idxbig(1)]` works, `idxbig(46341)` still wraps); sizes
  8512 / 22868 / 25256.

## Side effects (audited, accepted)

- `fn`: `add`/`twice`/`inc` widen through nested-argument, grouped and
  condition sites (i386 pin 8597 -> 9169 in the ISA gate and the
  budget gate's pre-existing list; AArch64/RV64IM goldens
  regenerated). `apply2`'s give (`add(inc(n), inc(n))`) follows via
  the double-call give shape. Outputs unchanged (small values;
  cross-checked i386 vs AArch64 and against the gate's C oracle).
- `concat_call_chr`: `step` widens through chr-nested sites inside
  `concat`/`len`/`string_eq` (i386 pin 8464 -> 8660; goldens
  regenerated; joined `xc_runtime_fp_fixture` because the runtime-FP
  helper data is target-specific). `chr` argument emission converts
  the double result to the byte the C lanes compute; outputs
  unchanged.
- `list_call`: verified unchanged — `add` stays integer through the
  `home_bad` rule above (output matches its frozen `.want`).

## Still 32-bit in this slice

Recursive and mutually recursive sites (the `fn_reaches` guard),
nested/recursive call-mixed gives (`dbl_mixed_give_ok` still requires
depth-0 calls), index consumption, calls in `exit(...)`/`push(...)`
contexts, bare-name/literal/comparison list elements, struct-field
*reads* in mixed gives, and nested list literals (refused at
emission, as before). The refusal matrix stays 156.

## Verification (local, this slice)

`test-native32`, `test-native-arm64`, `test-native-riscv64`,
`test-sxisaexec`, `test-fn-budget` and `test-doc-claims` pass;
`./sx verify-entry` passes. Census after staging: 1,144 tracked
`.sa` files, 8,549,128 bytes.
