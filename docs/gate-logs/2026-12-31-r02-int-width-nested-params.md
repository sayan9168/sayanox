# R02 — nested struct-field lists and invariant-parameter recursive sites (2026-12-31)

Scope on `main` after PR #187 (`830a8bec76de148542a6bb7dc2e3c64b22869e78`);
gates run locally before this log was committed.

## Findings

* A nested struct's list field refused with the 32-bit-word message
  even when the scan could see its triggers: the scan only walked the
  assigned struct's own fields, so `bb.inner.xs` was never marked and
  the emission's decimal refusal fired. The emission itself already
  registered nested fields under the full dotted key through the
  recursive `emit_struct_value`, so only the scan (and the dotted
  read check) lagged.
* A parameter operand before a reaching call is as safe as a literal
  prefix WHEN the recursive call passes that parameter back unchanged
  at its own position: the operand is read from the activation's own
  frame, and every nested activation receives the identical argument
  bits, so the pending slot is rewritten unchanged. Passing it changed
  (`k + 1`) breaks the invariant, and on a mutually recursive call the
  value arriving at the nested activation is not the pending one, so
  both stay integer. Probes first misled: bare double names and
  comparisons already trigger named lists (`[d, d]`, `[a < b]`), so
  the open element boundary is only unmarked names/literals.

## Probes (observed)

* Nested decimal `B { A { [1.5, 2.5] } }`, named form, three-deep
  `C { B { A { [7, 1.5] } } }`, in-body nested with a trailing local,
  and a mixed give over `bb.inner.xs[0]` all read back their C-lane
  values (`1.5`/`2.5`, `7`, `2.14749e+09`, `4.29498e+09`).
* `give k * rec(k, n - 1)` = `1.09951e+12` (2^40); `give k *
  rec(k + 1, n - 1)` at depth 40 stays `0` (C lane `3.34525e+49`);
  mutual parameter prefix stays `0`. A token-stream debug build
  showed comma tokens carry the `o` kind prefix (`o,`), which the
  argument splitter now matches.

## Changes

* `tools/native32.sa`: new scan `dbl_scan_struct_expr` recurses into
  nested struct literals under the full dotted prefix and marks
  triggered list fields at any depth (`dbl_scan_structlist` calls it
  for non-list fields); `text_has_dbl_name` accumulates the whole
  dotted path. New predicates `dbl_param_index_of`, `dbl_call_arg_ok`
  and `dbl_pend_ok`; `dbl_reach_first_ok` records bare parameter
  operands instead of clearing the literal-prefix acceptance and
  verifies them at a direct recursive call.
* Fixtures: nested forms in `fp_int_width_struct_list` (i386 8988);
  invariant-parameter pin in `fp_int_width_index_calls` (i386 9119);
  `fp_int_width_scope` drops the nested-field pin (it widens now) and
  gains the changed-argument and mutual-parameter pins (i386 8500).

## Gates (local)

* `test-native32`, `test-native-arm64`, `test-native-riscv64`,
  `test-sxisaexec`, `test-fn-budget`, `test-doc-claims`,
  `verify-entry` — PASS (same pass as PR #187).
* Refusal matrix stays 156; census 1,194 `.sa` / 9,256,934 B.
