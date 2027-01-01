# R02 — struct assignment through dotted paths (2027-01-01)

Scope on `main` after PR #201 (`42baed6` merge; rebased onto PR #202);
gates run locally before this log was committed.

## Findings

* Assignment forms the C lanes accept refused in native32: deep scalar
  field writes (`b.inner.n = v`, any depth), whole nested-field
  assignment (`b.inner = a`, `b.inner = mk(...)`), call-result
  assignment at the top level (`a = mk(...)`), and element writes
  through a list field (`r.xs[i] = v`).
* One of those refusals hid a wrong answer: a same-type whole-value
  assignment whose field kinds differ (numeric destination, double
  source) copied by the source's kind only, silently publishing half a
  pair (`0` where the C lane prints `1.5`). The copy path allocates
  fresh destination storage and was sound; only assignment into
  existing slots was affected.
* Field-kind changes cannot be honored in place: the name tables are
  append-only and `slot_of` reads the first entry, so a destination
  slot cannot be reseated from one word to a pair (the same boundary
  as list-field assignment). Kind-mismatched assignment therefore
  refuses by name instead of publishing half a value; the C lanes
  accept it (a documented refusal divergence).

## Probes (observed)

* Matching the C lane after the fix: deep scalar assignment at depth 2
  and 3, deep string-field assignment, computed right-hand sides,
  in-body forms (frame slots), whole nested assignment from a variable
  and from a nested field (`b.inner = c.inner`), nested assignment
  from a call, top-level call-result assignment (top level and in a
  body), list-field element assignment (integer and double lists,
  including a list field inside a nested struct).
* Refused by name, as before or newly: whole nested assignment from a
  literal (kept refusal), whole list-field reassignment (kept),
  cross-type call assignment (refused in both lanes), kind-mismatched
  whole-value assignment (new refusal; the C lanes accept).
* Existing struct fixtures byte-identical (`struct_return` 8826,
  `struct_copy` 8603, `struct_copy_return` 8404, `struct_return_wide`
  8865): the restructured dispatch emits the same code for the shapes
  it already handled.

## Changes

* `tools/native32.sa`: the field-assignment dispatch walks the full
  dotted path (intermediate segments must be nested fields) and routes
  the final segment by kind -- scalar fields keep the existing store
  block, nested fields copy whole values via `emit_struct_assign` or
  the new `emit_struct_call_assign`, list fields route element writes
  to `emit_list_set`. The generic assignment gains the struct-returning
  call form. `emit_struct_assign` verifies per-field kind agreement
  (recursively) before copying.
* Fixtures: new `struct_assign_flow` (i386 8458; arm64 16650,
  rv64 16650) and `struct_assign_list_elem` (i386 8508; arm64 22868,
  rv64 25256) -- separate files because the seed lane refuses combined
  sources with an inline list after a make declaration.
  `refuse/struct_slot_assign.sa` and
  `refuse/struct_nested_chained_assign.sa` became legal programs
  (list-field element assignment, deep field assignment) and were
  replaced by `refuse/struct_assign_kind_mismatch.sa` and
  `refuse/struct_assign_call_kind_mismatch.sa`; the refusal matrix
  stays 158. The separate `struct_mutation_refuse` pin likewise swaps
  its deep-target fixture for a nested-literal target (still refused),
  keeping its count at 6.

## Gates (local)

* `test-native32`, `test-native-arm64`, `test-native-riscv64` — PASS.
* `test-sxisaexec`, `test-fn-budget`, `test-doc-claims`, `verify-entry`
  — run with the docs/manifest refresh in this slice.
* Refusal matrix 158; census 1,285 `.sa` / 9,676,934 B with this slice
  staged (rebased onto PR #203).
