# 2026-12-03 — user calls as `concat` operands everywhere; string struct fields take any string value (R02, native32, all three targets)

## What landed

* **A user call is an operand of `concat` in every position a `concat` is
  accepted**: `show`, `hold`, `=`, `give`, a `str` argument, `len(...)` and
  either `string_eq` argument. A `-> num` call inside `chr(...)` is accepted
  the same way (`len(concat(chr(step(64)), "x"))`). `len(concat(...))` and
  `string_eq(concat(...), ...)` used to refuse any user call with "user
  function calls inside concat in len are not supported".
* **A string struct field takes any string value** in its initializer — a
  literal, a string variable, another instance's field, a `concat(...)`, a
  `chr(...)` or a `-> str` call — and `p.text = <string value>` stores both
  words of the same forms. A number is refused ("a string struct field takes a
  string value, not a number"): the C lanes reject it as a type error rather
  than coercing it.
* **A field selector is a `concat` operand** like a variable:
  `concat(p.text, "!")` used to be refused with "concat arguments must be
  string variables, string literals or chr(...) values" because the shape test
  only accepted a bare name, a literal, `chr(...)`, `concat(...)` and a call
  shape. A selector of a *string* field is in `strnames`, so the operand
  resolver finds its pair; a numeric field is not, and stays refused.

## Why the refusal was wrong

The comment that guarded the refusal said an operand "evaluated by a recursive
user call could overwrite the absolute scratch pairs of an enclosing concat".
That has not been true since `emit_str_call` copies the callee's shared return
pair into a *fresh* absolute scratch (`abs_pair_scratch()`) immediately after
the call, before anything else can run. `concat(f("a"), g("b"))` and
`concat(f(s), f(f(s)))` already matched the C lane; the len/`string_eq` paths
just rendered their operands through `concat_token_text`, which refused the
shape before the resolver was reached. Removing the refusal exposed no defect:
16 concat-with-call programs, 8 `chr`-with-call programs and 30 string-field
programs agree with the C lane on i386, AArch64 and RV64IM, including recursion
(`down(3)` inside `chr` inside `concat` inside `len`) and a loop that rebuilds a
field from itself.

## Two defects found and fixed on the way

1. The first string-field assignment patch set its action but left the value in
   `extext`, and the generic expression block before the action emits whatever
   is left in `extext` — so `p.text = "new"` was compiled as the numeric
   expression `"new"` and refused. The value now moves to the shared text the
   other string actions use.
2. The string-field initializer accepted a `concat(...)`, a `chr(...)` and a
   `-> str` call, but a `concat` whose operand was a field selector was still
   refused by `split_concat`'s shape test, so `p.text = concat(p.text, "!")`
   failed with a message that named the wrong problem.

## Evidence

* `selfhost/native32_tests/concat_call.sa` (8613-byte i386) — a `-> str` call
  on the right, on the left, on both sides, in both levels of a nested concat,
  in both `string_eq` arguments, inside a body with a local built by `concat`,
  in a `when` condition. Oracle: the C lane (`sxc_seed_min` + `cc`); `gen2`
  agrees.
* `selfhost/native32_tests/concat_call_chr.sa` (8464-byte i386) — a `-> num`
  call inside `chr(...)` as a `concat` operand inside `len(...)` and
  `string_eq(...)`, including a recursive call. Oracle: the C lane; `gen2`
  agrees.
* `selfhost/native32_tests/struct_string_assign.sa` (8484-byte i386) — every
  initializer and assignment form, a byte index after an assignment, a field
  selector as a `concat` operand, a named initializer, a body that shadows the
  top-level instance name and rebuilds its field in a loop. Oracle: the C lane;
  `gen2` agrees. `native_aot` refuses a string-field assignment ("field
  assignment requires a resolved numeric field"), so the fixture is in the gate's
  write group, not the four-backend parity group.
* All three are deterministic, header-checked images on every target, executed
  on i386 and under `tools/sxisaexec` on AArch64 and RV64IM, with reviewed
  goldens for the two emulated targets and cross-ISA data equality.
* Refusal matrices: `len_refuse` 17 -> 16 (`concat_call.sa` deleted),
  `struct_string_refuse` 9 -> 7 (`computed_string.sa`, `string_write.sa`
  deleted). `string_write_number.sa` still refuses, now with the precise
  diagnostic. The main matrix stays 105.
* Sweep: all 747 `(fixture, target)` pairs under `selfhost/native32_tests`
  compiled with the previous tool (`31a3b87`) and with this one. The only 12
  differences are the three new fixtures (previously refused by the old tool)
  and the changed diagnostic of `string_write_number`. No pre-existing image
  moved.
* Gates: `test-native32`, `test-native-arm64`, `test-native-riscv64`,
  `test-sxmod`, `test-fn-budget`, `test-doc-claims` (all exit 0).

## Not closed by this slice

`numstr` is still absent from the native32 subset (the seed profile lacks it
too; the two full C lanes have it), so `concat(numstr(n), "x")` is refused.
Nested and list struct fields, whole-struct assignment, struct parameters and
returns remain refused. R02 is not closed.

## Known unrelated failure

`./sx target test-sxisaexec` still fails on `http_get: sxirexec failed` with
`sxirexec: unknown IR builtin: id50`, the portable-IR lane, at the base commit
`475917e` as well.
