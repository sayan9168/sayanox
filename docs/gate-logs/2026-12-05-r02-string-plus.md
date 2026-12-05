# 2026-12-05 — `+` joins two strings (R02, native32)

## What landed

* **`a + b` joins two strings**, as it does in the C lanes. Every such
  expression was a refusal in native32 before this step, on all three targets:
  `s + "!"` was *string variable 's' used as a number (index it with [i])*,
  `hold s = "x" + "y"` was *only a string literal may initialize a native32
  string value*, `len("a" + "b")` was *len() expects a string variable, string
  literal, chr(...), concat(...), numstr(...) or a `-> str` call*, and
  `concat(left, right + "!")` was *concat arguments must be string variables,
  string literals or chr(...) values*.
* **A chain is left-associative**, the way the C lanes parse it: `a + b + a`
  is `concat(concat(a, b), a)`, `a + b + a + b` is four operands in that
  order, and an empty operand contributes nothing (`a + ""` is `ab`).
* **Every position a `concat` is accepted takes one**: `show`, `hold`, `=`, a
  `-> str` `give`, a `str` argument, a `str` parameter of `read_file` /
  `write_file`, either `string_eq` argument, `len(...)`, a `concat` operand
  and a string struct field in its initializer and in an assignment.
* **An operand** is a string literal, a string variable, a string struct field,
  a whole `chr(...)`, `concat(...)` or `numstr(...)` call, a call of a declared
  `-> str` make, or a parenthesised string expression -- `a + (b + "!")`,
  `(a + "!") + b`, `a + (b + a)`, `(a) + b`, `(a + b) + (b + a)`.
* **A string and a number stays a refusal on every target**, exactly as the C
  lanes refuse it: `s + 5`, `5 + s`, `s + n`, `n + s`, `s + "x" + n`,
  `s + (1 + 2)`, `1 + 2 + s`, `s + 1.5`, `s + 0 - 1`. An indexed string is a
  byte value, so `s + s[0]` is refused (gen2 accepts it as `ab97`;
  `native_aot` refuses it), and only `+` works on strings, so `s - t` is
  refused.
* **Oracle.** `native_aot` is the oracle for the parenthesised forms, because
  gen2's parser refuses a string inside parentheses (*unexpected '"' in a
  parenthesized expression*). The two lanes agree on every other form. Where
  the oracle is a choice, the slice follows `native_aot`; `s == t` is a
  separate divergence (see *Not closed by this slice*).
* **Fixtures** (all three targets, deterministic images, pinned i386 sizes,
  cross-ISA data equality, output checked on every target):

  | fixture | i386 bytes | lines | oracle |
  | --- | --- | --- | --- |
  | `str_plus.sa` | 8350 | 11 | gen2 C lane |
  | `str_plus_operands.sa` | 8567 | 10 | gen2 C lane |
  | `str_plus_ctx.sa` | 8416 | 7 | gen2 C lane |
  | `str_plus_field.sa` | 8305 | 6 | gen2 C lane |
  | `str_plus_paren.sa` | 8400 | 7 | `native_aot` |
  | `str_plus_hold.sa` | 8254 | 1 | gen2 C lane |
  | `str_plus_len.sa` | 8254 | 1 | gen2 C lane |

  `str_plus_hold.sa` is the former `refuse/strvalue.sa`, `str_plus_ctx.sa`
  carries the former `refuse/concat_expression.sa` (`concat(a, b + "!")`) and
  `str_plus_len.sa` is the former `len_refuse/expression.sa`.
* **Refusals.** Eight new fixtures in `refuse/`, refused by name on all three
  targets: `str_plus_number` (`s + 5`), `str_plus_number_var` (`s + n`),
  `str_plus_number_left` (`5 + s`), `str_plus_number_chain` (`s + "x" + n`),
  `str_plus_number_paren` (`s + (1 + 2)`), `str_plus_index` (`s + s[0]`),
  `str_plus_minus` (`s - t`) and `str_plus_double` (`s + 1.5`). The matrix is
  121 -> 127 and the `len` matrix 16 -> 15.

## How it is built

* `str_plus_operand_end(toks, i, tn)` classifies one operand over the existing
  tokenizer's tokens: an `l` token that is not indexed, a `v` token that is a
  declared string (or a string struct field), a `v` `(` `)` group that is
  `chr`, `concat`, `numstr` or a declared `-> str` make and is not indexed, or
  a `(` `)` group whose inside is itself a string chain or a single string
  operand. A number never qualifies, so a mixed expression is left untouched
  and the numeric emitter refuses it with the diagnostic it always had.
* `str_plus_chain_end(toks, i, tn)` walks `operand (+ operand)*` and answers
  the index just past the chain, or -1 when the tokens there are not one --
  including when a later operand is a number. `str_plus_full_end` adds the
  whole-value case: a chain that ends at the end of the range, or parentheses
  that wrap such a chain (`(s + t)`, `((s + t))`).
* `str_plus_fold(toks, text, i, end)` builds one chain as the `concat(...)`
  calls it means, left-associative, recursing into a parenthesised operand.
* Two entry points, because a chain is only a value where a string is
  accepted:
  * `str_plus_rewrite_value(text)` for a string-value position: the whole text
    is rewritten when it is a chain (parentheses around the whole value are
    dropped), and otherwise every chain inside a `len(...)`, `string_eq(...)`
    or `concat(...)` argument is. Call sites: the `hold` value, the `show`
    operand, the assignment value, a string struct field assignment, a struct
    initializer field, the `-> str` `give` and `materialize_concat_operand`
    (so a `str` argument and a file path reach it).
  * `str_plus_rewrite_numeric(text)` for a numeric position: only a chain
    inside a `len(...)`, `string_eq(...)` or `concat(...)` argument is
    rewritten. A chain used as a number -- an index (`xs[s + t]`), an indexed
    result (`(s + t)[0]`), an operand of `==` (`s + t == "abcd"`) or of
    arithmetic (`len(s) + (s + t)`) -- is left exactly as it was, so the
    numeric emitter refuses it with the diagnostic it had before this slice.
    Call sites: `emit_expression` and a numeric struct field assignment.
  * `str_plus_rewrite_args` splits a call's arguments at depth-0 commas (the
    tokenizer's comma token is `o,`) and rewrites each as a value;
    `str_plus_rewrite_calls` walks a token range, recursing into `(` `)` and
    `[` `]` groups and into the three calls above. Both answer the tokens' own
    text when nothing changed, and the entry points compare that text with the
    range's own text, so a program without string `+` reaches every path
    byte-for-byte as before.
* The rewriting is compile-time only: no runtime path, no routine and no data
  layout is new, and the concat heap limits apply unchanged.
* The gate lib gained `xc_aot_oracle`, the contract of `xc_text_oracle` with
  `native_aot` in place of the gen2 C lane.

## The gap this closed

String `+` was the last string-value form the C lanes answered and native32
refused outright: `s + "!"`, `s + t`, `"a" + "b"` and every chain of them. The
documented way to spell it was `concat(a, b)`, and two pinned refusals
(`refuse/strvalue.sa`, `refuse/concat_expression.sa`) and one `len` refusal
existed only because of it.

## Evidence

* 48 probes (`/tmp/fpx/g/now/pl`, run through `/tmp/fpx/g/now/lanes.sh`) on the
  gen2 C lane, `native_aot` and native32 on i386, AArch64 and RV64IM. After the
  change native32 answers the same as `native_aot` on 47 of the 48, and its
  three targets agree with each other on all 48. The 36 accepted forms: `s +
  "!"` -> `ab!`, `s + t` -> `abcd`, `"a" + "b"` -> `ab`, `s + t + s` ->
  `abcdab`, `s + t + s + t` -> `abcdabcd`, `s + f() + t` -> `abFcd`, `s +
  (t + "!")` -> `abcd!`, `(s + "!") + t` -> `ab!cd`, `s + (t + s)` -> `abcdab`,
  `(s) + t` -> `abcd`, `s + chr(65)` -> `abA`, `chr(65) + s` -> `Aab`, `s +
  numstr(1)` -> `ab1`, `numstr(1) + s` -> `1ab`, `s + concat("x", "y")` ->
  `abxy`, `concat("x", "y") + s` -> `xyab`, `s + f()` -> `abF`, `f() + s` ->
  `Fab`, `s + p.text` -> `abtx`, `p.text + s` -> `txab`, `p.text + p.text` ->
  `txtx`, `hold r = s + "!"` -> `ab!`, `r = r + s` -> `abcdab`, `g(s + t)` ->
  `4`, `len(s + t)` -> `4`, `string_eq(s + "!", "ab!")` -> `1`,
  `string_eq(s + t, t + s)` -> `0`, `concat(s, t + "!")` -> `abcd!`, `j(s, t)`
  (a `-> str` `give` of `a + b`) -> `abcd`, `h()` (a `give` of `a + "!"`) ->
  `ab!`, a `when string_eq(s + "!", "ab!")` condition -> `1`, `s + ""` ->
  `ab`, `write_file(path, s + t)` -> `1`. The 11 refusals: `s + 5`, `5 + s`,
  `s + n`, `n + s`, `s + "x" + n`, `s + (1 + 2)`, `s + 1.5`, `s + 0 - 1`,
  `s - t`, `s + s[0]`. Two numeric controls that must keep working: `s[0] + 1`
  -> `98` and `len(s) + 1` -> `3`. The one probe where the lanes differ is
  `s == t` (`native_aot` answers 0, native32 refuses by name); it is not a
  string `+` form and is listed below.
* 20 further probes (`/tmp/fpx/g/now/pl2`) for the positions and edge shapes:
  native32 agrees with `native_aot` on all 20. `len(s + t) + 1` -> `5`,
  `len(s + t) * 2` -> `8`, `when len(s + t) == 4` -> `four`,
  `string_eq(s + t, "abcd") + 1` -> `2`, `xs[len(s + "c")]` -> a bounds-checked
  exit 1, `s + t + s + t + s` -> `abcdabcdab`, `"a" + "b" + "c"` -> `abc`,
  `s + (t + (s + "!"))` -> `abcdab!`, `len(concat(s + "!", t + "?"))` -> `6`, a
  `while string_eq(s + t, "abcd")` loop -> `1`, `p = p + "!"` -> `abcd!` and
  `len(p)` -> `5`, a struct field operand `p.text + p.text` -> `abcdabcd`,
  `hold n = len(s + t)` then `n + 1` -> `5`, `s + "x" + t + "y" + s` ->
  `abxcdyab`, and the numeric controls `s[0] + 1` -> `98`, `len(s) + 1` -> `3`.
  Refused on all three targets, as `native_aot` refuses them: `s + t + s[0]`,
  `s + t + 1 + t`, `give x + t` in a `-> num` make. The two edge forms that
  `native_aot` accepts and native32 still refuses are listed below.
* 10 further probes (`/tmp/fpx/g/now/pl3`) for the value positions around a
  chain: `Row { s + t, "x" }` -> `abcd`, `x` (a struct initializer field takes
  a chain, as gen2 and `native_aot` do), `hold n = s + t` -> `abcd`,
  `n = s + t` on a numeric `n` -> refused on every lane, `p.n = s + t` on a
  numeric field -> refused on every lane, `show (s + t)` and
  `hold r = (s + t)` -> `abcd`, `abcd` (a parenthesised chain as the whole
  value, which the first draft of this slice refused), `xs[s + t]` -> refused
  on every lane, `len(s) + (s + t)` -> refused on every lane,
  `(len(s + t) + 1) * 2` -> `10`, `len(f(s + t))` -> `4`,
  `string_eq(s + t, t + s)` and `len(s + t)` -> `0`, `4`. native32 agrees with
  `native_aot` on all 10.
* Sweep: all 897 `(fixture, target)` pairs under `selfhost/native32_tests`
  compiled *and run* with the previous tool (`n32m.aot`, the build of the merged
  tree `4407dfe`) and with this one, comparing image bytes as well as size,
  output and status. 21 differences, all intended: the seven new fixtures on
  three targets each. No pre-existing image changed, and no golden, size pin or
  entry pin moved.
* Refusal matrices re-run by hand on all three targets: `refuse/` 127 of 127
  refused with a `native32: ` diagnostic, `struct_mutation_refuse/` 6,
  `struct_string_refuse/` 7, `struct_string_initializer_refuse/` 3,
  `len_refuse/` 15, `refuse_no_x87/` 14 on AArch64 and RV64IM and all 14
  accepted on i386.
* Gates: `test-native32`, `test-native-arm64`, `test-native-riscv64`,
  `test-sxmod`, `test-fn-budget`, `test-doc-claims` (all exit 0).

## Not closed by this slice

* `s == t` is still refused by name, although gen2 and `native_aot` answer 0
  or 1 for it; `string_eq(a, b)` is the supported form. For the same reason
  `s + t == "abcd"` is refused: the chain is rewritten, and a `concat(...)` in
  a numeric position has always been a refusal.
* An indexed string expression stays a refusal, as it was before this slice:
  `concat(s, t)[0]` is not a form native32 lowers, so `(s + t)[0]` -- which
  `native_aot` answers `97` -- is refused too (now with the diagnostic of the
  `concat` form it is rewritten to).
* The diagnostic of `s + 1.5` names the string operand on i386 (*a
  floating-point expression takes numbers, not the string 's'*) and names the
  missing x87 unit on the other two, because those targets refuse a
  floating-point expression before its operands are read.
* gen2 and `native_aot` disagree with each other on the parenthesised forms
  and on `s + s[0]`; native32 follows `native_aot`. The gen2 C lane therefore
  still cannot compile a program that writes a string inside parentheses.
* A number as the first `concat` operand stays a refusal, because the C lanes
  reject it too. A run-time double on AArch64 or RV64IM is still a named
  refusal. Integer arithmetic is still 32-bit. R02 is not closed.
