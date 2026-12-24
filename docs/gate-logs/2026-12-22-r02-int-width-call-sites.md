# R02 integer-width call-site forms on all three targets (2026-12-22)

## What changed

`tools/native32.sa`'s guarded make-return rule now accepts a **top-level
arithmetic or comparison expression that consumes the call as an FP
operand**, so a make whose `give` is no-call run-time arithmetic returns the
C lanes' double ABI and the site lowers through the target's runtime-FP
evaluator:

| accepted site | example |
| --- | --- |
| top-level `show` | `show square(a) + 1` |
| top-level `hold` | `hold y = square(a) * 2` |
| top-level assignment | `y = square(a) + 3` |
| top-level `when` / `while` | `when square(a) + 1 > 0 {` |
| whole-call `show` in a body (already accepted) | `show square(v)` |

The change is one helper (`dbl_fp_arith_operand`: a top-level operator joins
the value, the call sits at bracket depth 0 outside strings, no logic chain)
plus four acceptance branches in
`dbl_call_uses_show_or_top_level_store`. Emission needed no new code: once
the make is marked double-returning, `expr_is_fp` / `expr_fp_walk` already
route the expression to `emit_fp_expression`, whose call operand takes the
`dbl_call_index` path and copies the shared return pair out at once.

Still on the 32-bit path (each blocks widening for that make, all-or-nothing,
so a program never mixes ABIs): integer-list elements (`push(xs, f() + 1)`),
call-mixed `give`s (`give n * n + identity(n)`), an in-body arithmetic call
site, a second call of the same make on one line, a logic-chain site, a call
nested in another call's arguments or a parenthesised group, and
`exit(...)` / `push(...)` contexts. `fp_int_width_scope.sa` still pins the
list-element and call-mixed-`give` cases; the refusal matrix stays 141.

## Fixtures

| fixture | oracle | notes |
| --- | --- | --- |
| `fp_call_width.sa` | gen2 C lane, runtime-FP family (all three targets) | the task forms (`show f() + 1`, `hold y = f() * 2`, assignment, condition, in-body whole-call show) plus the `twice` block moved out of `fp_expr.sa` |
| `fp_expr.sa` (trimmed) | gen2 C lane, i386 pin **9948** (was 10012) | the `twice` block moved because its newly widened sites pushed the composite past the i386 two-page code budget (8192 - 116 = 8076 code bytes); `fp_cmp` stays 9346 |

`fp_call_width.want` (10 lines): `1.5`, `15.5`, `2.14749e+09`,
`4.29498e+09`, `2.14749e+09`, `2.14749e+09`, `7`, `2.14749e+09`, `46341`,
`10` -- every value the C lanes print for the same program. The output is
byte-identical on i386, AArch64 and RV64IM.

## Gates (all green)

| command | result |
| --- | --- |
| `./sx target test-native32` | green -- refusal matrix 141, `fp_expr` pin 9948, `fp_call_width` in the runtime-FP set |
| `./sx target test-native-arm64` | green -- `fp_call_width` matches the C-lane oracle under `sxisaexec` |
| `./sx target test-native-riscv64` | green |
| `./sx target test-sxisaexec` | green |
| `./sx target test-fn-budget` | green |
| sha repin | outside-in: `docs/full-language-v1.sha256` first, then `bootstrap/sx.sha256` (it pins the first file); `sha256sum -c` all OK |
| `./sx target test-trust-anchor` x2 | green |
| `./sx target test-doc-claims` | green (census updated for the new fixture) |
| `./sx target test-boot` | green |

## Defects found on the way

1. **`fp_expr` overflowed the i386 code budget.** Widening `twice` (its two
   sites are `show twice(3) / 4` and `show twice(n) + f`) added the double
   ABI copy and the x87 operand conversion: 8145 code bytes > 8076. The
   backend refuses with "the emitted code is ... bytes; a v1 image keeps code
   in two pages". Resolved the way `fp_list_grow` was split out of
   `fp_list`: the `twice` block moved to the new `fp_call_width` fixture and
   `fp_expr`'s pin went 10012 -> 9948.
2. **The first probe draft mixed a forward-referenced helper** and was
   rewritten before any gate ran; the bounded-shape probes (in-body
   arithmetic site, multi-call line, `push(xs, f() + 1)`) all compile and
   keep their documented 32-bit output, which is what the scope fixture
   pins.
