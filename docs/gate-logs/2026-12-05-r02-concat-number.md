# 2026-12-05 — a number as the second `concat` operand (R02, native32)

## What landed

* **A number is accepted as the second operand of `concat`**, the one position
  the C lanes convert. gen2's macro is
  `#define sx_cat(a,b) sx_cat((a),_Generic((b),char*: __sx_cat_text,const char*: __sx_cat_text,default: sx_numstr)(b))`,
  so `concat("x", n)` prints `x5` there and a number in the *first* position is
  a C compile error (*incompatible type for argument 1 of 'sx_cat'*). native32
  refused both positions; it now accepts the second, with the same `%g`
  spelling `numstr` and `show` use.
* **Every position a `concat` is accepted takes it**: `show concat("x", n)`,
  `hold s = concat("x", n)`, `s = concat("y", n)`, either `string_eq` argument,
  `len(concat("x", n))`, a `str` argument, a `-> str` `give`
  (`make label(v: num) -> str { give concat("v=", v) }`), a string struct field
  in its initializer and in an assignment, nested
  (`concat("a", concat("b", n))`), and the path of `read_file` / `write_file`.
  The operand may be any integer expression: a literal, a variable, a list
  element, a call, `len(...)`, a comparison, a parenthesised expression.
* **A literal-only operand is folded at compile time on every target.**
  `materialize_concat_number` asks `fp_is_foldable` first and materialises the
  `%g` text `fp_eval_text` produced as an ordinary literal pair, so no routine
  is emitted and the three targets agree by construction: `concat("x", 5)` ->
  `x5`, `concat("x", 0 - 1)` -> `x-1`, `concat("x", 1.5)` -> `x1.5`,
  `concat("x", 7 / 2)` -> `x3.5`, `concat("x", 0.1 + 0.2)` -> `x0.3`,
  `concat("x", 3000000000)` -> `x3e+09`, `concat("x", 2147483647)` ->
  `x2.14748e+09`, `concat("x", 0 - 2147483648)` -> `x-2.14748e+09`,
  `concat("x", 999999)` -> `x999999`, `concat("x", 1000000)` -> `x1e+06`,
  `concat("x", 1234567)` -> `x1.23457e+06`.
* **Anything else is the `numstr` site.** `materialize_concat_number` raises
  the same flag `numstr(...)` does and delegates to `materialize_numstr`, so a
  run-time integer is formatted by the text routine the image carries (311
  bytes on i386, 136 words on AArch64, 608 bytes on RV64IM) and a program that
  only writes `concat("x", n)` gets that routine emitted. A double computed at
  run time needs the x87 unit and the dtoa routine: i386 answers
  `concat("x", n + 1.5)` -> `x4.5`, and AArch64 and RV64IM refuse it by name
  (*"a double as a concat operand needs the x87 unit; only i386 has a
  floating-point unit"*).
* **The first position is unchanged.** `materialize_concat_operand` takes an
  `allow_num` flag that only `emit_concat_pair` sets for its right operand, so
  the five first-position fixtures keep their diagnostics and `refuse/` stays
  121; `concat_num_double` joins `refuse_no_x87/` (8 -> 9).
* **Fixtures.** `concat_num.sa` (8649 bytes on all three targets, 7 output
  lines), `concat_num_field.sa` (8778 bytes, 8 lines) and
  `concat_num_const.sa` (8545 bytes, 13 lines), each with a deterministic
  image, a pinned i386 size, cross-ISA data equality, a gen2 C-lane oracle and
  an output oracle on every target; `refuse_no_x87/concat_num_double.sa`
  (`x4.5` on i386, refused by name on the other two). The gate lib gained
  `xc_text_oracle`, which states that contract once for the three fixtures.

## How it is built

* `split_concat` accepts a right operand that `arg_is_static_string` rejects
  when `arg_is_number_expr` accepts it: text that tokenizes as an expression
  and contains no string literal. An unknown name or a malformed expression is
  left to the expression emitter, which refuses it with its own diagnostic.
* `materialize_concat_operand(text, allow_num)` routes every numeric form --
  a numeric variable, a numeric struct field, an expression, a call, a list
  element -- to `materialize_concat_number` when `allow_num` is 1.
* `concat_token_text`, which renders a `concat` inside `len(...)` and
  `string_eq(...)`, now also renders a decimal-literal token (`d`), so
  `len(concat("x", 1.5))` reaches the operand resolver instead of *unsupported
  token in concat inside len*.

## The gap this closed

A bare number as a `concat` operand was the one R02 string gap the C lanes
already answered: `concat("x", n)` compiled there and printed `x5`, while
native32 refused the program (*"concat variable arguments must be strings"*).
`numstr(n)` was the documented way to spell it; writing the number directly now
works where the C lanes allow it and stays refused where they do not.

## Other corrections made in the same commit

* `docs/NATIVE32.md`, `docs/STATUS.md`, `docs/REMAINING_WORK.md` and
  `docs/BUILTINS.md` still said a bare number is refused as a `concat` operand;
  they now say the second position takes one and the first stays a refusal.

## Evidence

* 34 probes compared with the gen2 C lane (`/tmp/fpx/g/now/cc`, `/tmp/fpx/g/now/cn`).
  Equal on i386, AArch64 and RV64IM: `concat("x", n)` -> `x5`,
  `concat("x", n + 1)` -> `x6`, `concat("x", n * 2)` -> `x10`,
  `concat("x", 0 - 1)` -> `x-1`, `concat("x", 3000000000)` -> `x3e+09`,
  `concat("x", one())` -> `x1`, `concat("x", xs[1])` -> `x20`,
  `len(concat("x", xs[2]))` -> `3`, `string_eq(concat("x", n), "x5")` -> `1`,
  `hold s` then reassignment -> `x5`, `y5`, `concat("a", concat("b", n))` ->
  `ab5`, `string_eq(concat("x", n), concat("y", n))` -> `0`,
  `concat(concat("a", n), concat("b", n))` -> `a7b7`, `string_eq("x7",
  concat("x", n))` -> `1`, `concat("x", n == 5)` -> `x1`, `concat("x", n > 9)`
  -> `x0`, `concat("x", n && 1)` -> `x1`, a `-> str` function -> `v=5`, a
  struct field in its initializer and in an assignment -> `t5`, `u5`, a `str`
  argument -> `x5`, `concat(chr(65), n)` -> `A5`, a call as the left operand ->
  `[q5`, a `when string_eq(...)` condition, a `while` body -> `i=0`, `i=1`, and
  a `read_file` / `write_file` path -> `1`, `body`. The twelve literal-only
  forms are listed above. i386 only, refused by name on the other two:
  `concat("x", n + 1.5)` -> `x4.5`, `concat("x", half(5))` -> `x2.5`,
  `concat("x", ds[0])` -> `x1.5`, `concat("x", q)` -> `x1.5`. Refused on all
  three, as the C lanes refuse the first position: `concat(n, "x")`.
  `concat(left, right + "!")` (string arithmetic) stays refused by native32
  while gen2's C accepts it, as before.
* Sweep: all 846 `(fixture, target)` pairs under `selfhost/native32_tests`
  compiled *and run* with the previous tool (the `6601707` commit, rebuilt from
  its source) and with this one, comparing image bytes as well as size, output
  and status. 12 differences, all intended: the four new fixtures (three
  targets each). No pre-existing image changed and no golden, size pin or entry
  pin moved.
* Gates: `test-native32`, `test-native-arm64`, `test-native-riscv64`,
  `test-sxmod`, `test-fn-budget`, `test-doc-claims` (all exit 0).

## Not closed by this slice

A number as the first `concat` operand stays a refusal, because the C lanes
reject it too. A run-time double on AArch64 or RV64IM is still a named refusal,
here as everywhere else. `concat(left, right + "!")` and the other string
arithmetic forms are still refused. Integer arithmetic is still 32-bit. R02 is
not closed.
