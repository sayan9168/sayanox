# 2026-12-04 — an integer literal of 2^31 or more is a double value (R02, native32)

## What landed

* **A literal of 2^31 or more is a double value on all three targets.** The C
  lanes keep every number as a double, so `hold m = 3000000000` then `show m`
  prints `3e+09` there; native32 used to refuse the program with *an integer
  literal of 2^31 or more*. Such a literal is now classified as a double
  wherever a value is classified (`lit_is_big` compares the digits with
  2147483647 as text, so a literal of any length is classified without
  overflowing the 32-bit accumulator), materialised from its own text, and
  never routed through a 32-bit integer. The two halves of the boundary print
  the same text from both sides of it: `show 2147483647` -> `2.14748e+09` and
  `show 2147483648` -> `2.14748e+09`.
* **A constant over such literals folds on every target**, the way a constant
  `show` already did: an arithmetic expression (`show 3000000000 * 2` ->
  `6e+09`), a comparison (`show 3000000000 > 2147483647` -> `1`), a
  `when`/`while` condition, and a `&&`/`||` chain with `&&` binding tighter and
  every operand folding (`when (3000000000 > 1 || 0) && 2 < 3`). AArch64 and
  RV64IM have no x87 unit and no other way to answer a constant, so the fold is
  what keeps the three targets identical. A non-finite operand is never folded,
  and a condition or chain with a name, a call or an index in it keeps the
  run-time paths.
* **A run-time value works on i386**: a variable, a parameter, a list element,
  a reassignment, a `chr` argument and a condition that holds such a literal
  are evaluated on the x87 stack and printed by the image's own `%g` routine.
  AArch64 and RV64IM refuse a run-time double by name, as they refuse every
  other.
* **Nine silent wrong answers on i386 are now named refusals.** A double is an
  8-byte pair, and so is a string; the name table records both kinds in the
  same place, and the tests that asked "is this a string value?" accepted
  either. A double could therefore be stored in a numeric struct field (a
  one-word slot that kept the truncated word: `1.5` printed as
  `1.07322e+09`), assigned to a string struct field, passed to a `str`
  parameter, given by a `-> str` make, used as a `concat` operand (all four
  published a pointer into the frame as a string), and a variable could be
  re-declared across the two kinds in either direction. Each is refused by
  name now, on all three targets, with one negative-control fixture per site:
  the refusal matrix goes 105 -> 114.

## Why the refusal was wrong

A literal's value is a property of the literal. The C lanes hold every number
as a double, so `3000000000` is exactly representable and prints as `3e+09`;
refusing it made a number the language has always had a backend limitation.
The classification is also what makes the rest of the slice safe: a value that
cannot fit in 32 bits is never silently truncated on its way into a one-word
slot, because every one-word slot now refuses it by kind.

## Defects found and fixed on the way

1. **A folded `show` that looked like an integer.** `fp_needs_g` decided
   between the integer lowering and the `%g` text from the folded value, so on
   AArch64/RV64IM `show 3000000000 / 3` folded to `1e+09`, read as an in-range
   integer and was refused at run time. It now checks for a literal of 2^31 or
   more in the source text first.
2. **A comparison was not folded.** `fp_fold_cond` handled one top-level
   comparison in a `when`/`while` condition only, and `expr_fp_walk` answers 0
   for any text holding `&&` or `||`, so a constant chain reached the run-time
   paths. The folder is now `fp_fold_atom` (one operand, enclosing parentheses
   dropped) under `fp_fold_logic` (the `||` parts and their `&&` parts), and it
   is used for a `show` as well, where only a comparison or a chain is a 0/1
   answer and a bare value keeps its own `%g` text.
3. **A double variable was a string field.** `emit_struct_value` tested
   `slot_of(strnames, expr) >= 0`, which is true for a double as well as for a
   string, so `Point { q, 2 }` with a double `q` built a (pointer, length)
   pair out of the double's two words: `show p.x` printed nothing and only
   `show p.y` appeared. The test is now kind 1.
4. **A bare decimal literal in a struct field kept its truncated word.**
   `expr_is_fp` deliberately answers 0 for a bare decimal literal, a bare
   double variable and a whole double-returning call, so the field path
   compiled `1.5` as an integer expression. A numeric field now refuses any
   expression `expr_fp_walk` calls floating-point, which includes `/`.
5. **The same for a field assignment**, which had the same hole for a bare
   decimal literal.
6. **A double as a string value in three more places**: a `str` parameter, a
   `-> str` `give`, and a `concat` operand. `materialize_concat_operand` now
   refuses kind 2 before it hands back a slot, so no caller can publish a
   double as a pair even if it believed the name was a string.
7. **A `hold` that changed an 8-byte slot's kind.** The type-change check
   covered a one-word slot only; `hold q = 1.5` followed by `hold q = "x"`
   printed `2.18846e-314`. Both directions are refused now. The assignment
   form (`q = "x"`) already was.

## Evidence

* `selfhost/native32_tests/big_literal.sa` — 30 output lines, every one a
  constant: the boundary pair, arithmetic, the three 32-bit unsigned edges,
  two literals past 2^53, nine comparisons and chains, ten conditions and a
  loop that reaches one of them three times. The oracle is the C lane
  (`sxc_seed_min` + `cc`, asserted in the gate; `gen2` agrees). The image is
  8366 bytes on all three targets, deterministic and header-checked, and is
  executed on i386 and under `tools/sxisaexec` on AArch64 and RV64IM.
* `selfhost/native32_tests/big_literal_runtime.sa` — 16 output lines on i386
  (8960 bytes): a variable, arithmetic on it, a reassignment, two variables,
  `%` and `/`, a condition, a mixed integer/double expression, a list element,
  `len`, a parameter, a call result and `len(chr(...))`. AArch64 and RV64IM
  refuse it by name (*'f' returns a double, which is not supported on this
  target yet*), which the gate asserts.
* 33 one-program run-time contexts compared with the C lane on i386
  (assignment, block-local `hold`, `give`, list element store, `push`, index,
  `chr`, a double list element, two calls in one expression, a loop body, a
  mixed chain): 31 agree byte for byte. The other two are refused: `push` on a
  literal-declared list (an existing R02 item) and a struct field. 14 further
  list, call and `chr` contexts agree; `xs[3000000000]` is a compile-time
  refusal here where gen2 exits 1 at run time with `sx: list index` — both
  refuse, with different diagnostics.
* 53 constant comparisons and chains, with and without parentheses: 38 match
  the C lane on all three targets. Of the other 15, 11 are a bare chain in a
  `show` (`show 3000000000 && 1`), a form both C lanes refuse and native32 has
  always accepted for integers, so it now folds for big literals too — the same
  divergence, not a new one; 3 mix a literal with a variable
  (`when 3000000000 > 1 && i < 5`), which i386 answers and the two targets
  without an x87 unit refuse; and 1 is `show (3000000000 > 1) + 1`, where the
  comparison is an operand of an arithmetic expression, which the folder
  declines for the same reason.
* Nine negative controls in `selfhost/native32_tests/refuse/`:
  `struct_double_field`, `struct_double_field_var`,
  `struct_double_field_assign`, `struct_double_string_field`,
  `double_as_string_arg`, `double_as_string_give`, `double_concat_operand`,
  `double_to_string_hold`, `string_to_double_hold`. Every one is refused on
  all three targets.
* Sweep: all 789 `(fixture, target)` pairs under `selfhost/native32_tests`
  compiled *and run* with the previous tool (the committed `8509d0c`, rebuilt
  from its source) and with this one. 19 differences, all of them the eleven
  new fixtures: the two positive fixtures on three targets each, the nine
  negative controls on i386 (the previous tool accepted all nine: eight printed
  a wrong answer and one exited 1 on a pointer into the frame), and two of the
  nine on each of AArch64 and RV64IM, where both tools refuse but the
  diagnostic is now the field's. No other image changed size, output or
  refusal, and no goldens or entry pins moved: the print routines at code
  offset 0 are untouched.
* Headroom under the two-page code cap: `big_literal` uses 1191 bytes of code
  on i386 (6885 free), 1708 on AArch64 (6308 free) and 2092 on RV64IM (5924
  free); `big_literal_runtime` uses 4379 on i386 (3697 free).
* Gates: `test-native32`, `test-native-arm64`, `test-native-riscv64`,
  `test-sxmod`, `test-fn-budget`, `test-doc-claims` (all exit 0).

## Not closed by this slice

Integer *arithmetic* is still 32-bit: `hold n = 2147483647` then `show n + 1`
prints `-2.14748e+09` where the C lanes print `2.14748e+09`. A struct field
cannot hold a double (a field is one 32-bit word, or a (pointer, length)
pair), so `Point { 1.5, 2 }` is a named refusal where the C lanes print
`p.x=1.5`; a double is not converted to text for a `concat` operand, so
`concat("x", q)` is refused where the C lanes print `x1.5` (the same gap an
integer operand has). A condition that mixes a literal of 2^31 or more with a
variable (`when 3000000000 > 1 && i < 5`) is answered on i386 and refused on
AArch64/RV64IM, like every other run-time double. A run-time double on
AArch64 or RV64IM is still a named refusal. `numstr` is still absent from the
native32 subset. R02 is not closed.
