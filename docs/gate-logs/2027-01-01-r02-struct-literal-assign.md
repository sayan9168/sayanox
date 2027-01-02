# R02 — struct literal assignment (2027-01-01)

Scope on `main` after PR #206 (`07fc796` merge) with PR #205
(`struct_nested_var`) still open; gates run locally before this
log was committed.

## Findings

* A struct literal assigned whole (`a = P { ... }`) refused in
  native32 ("struct assignment is not supported"), into a nested
  field (`b.inner = A { ... }`) refused ("a nested struct field
  cannot be assigned") at any depth, and a list field reassigned
  (`a.xs = [7, 8]`) refused ("a list struct field cannot be
  reassigned") -- all accepted by the C lanes.
* Probing the C lanes pinned the semantics the fix had to match:
  a literal field value that reads the destination
  (`a = P { a.y, a.x }`, a swap) prints the old words, so the
  literal cannot be built straight into the destination's slots;
  and a list-field rebind reseats the field onto a new block (a
  copy made earlier keeps reading the old one), exactly the move a
  named list rebind already makes.
* Building a nested field from a call (`B { get(7), 2 }`) is
  refused by both lanes and keeps its refusal; a kind change
  inside an assigned literal refuses in both lanes (the type
  table refuses at build time here); an empty list literal keeps
  its native32 refusal (a count-0 list breaks `len()`'s registered
  count check). A double literal rebound onto an integer list
  field is accepted by the C lanes and stays a named refusal here
  (the field's element kind is fixed by the scan).

## Probes (observed)

* Matching the C lane after the fix: whole-literal assignment
  (positional and named), a destination-reading swap at the top
  level and into a nested field, nested literal assignment at
  depth 2 and 3, in-body literal assignment (frame slots),
  list-field rebinds growing, shrinking and from a variable,
  reseat visibility through an earlier copy, a list field inside
  an assigned nested literal, and a double list field rebound
  with integer elements.
* Refused by name, as the C lanes refuse or as documented above:
  a type-changing literal assignment, a kind-changing literal,
  double elements on an integer list field, an empty list rebind.

## Changes

* `tools/native32.sa`: new `emit_struct_literal_assign` builds the
  literal aside under a temp name (`$stmp<stmts>`, reusing the
  statement counter so no new global is needed) -- with the
  destination subtree's double-list scan marks mirrored under the
  temp (`mirror_list_marks`) -- then `emit_struct_literal_copy`
  copies field by field into the destination's slots, verifying
  per-field kind agreement again and reseating list fields onto
  the temp's block through the new `emit_list_field_reseat`
  (the `name_set_slot`/`listnames_set` move a named list rebind
  uses). The nested-field dispatch gains the literal form, the
  list-field dispatch gains the literal and variable rebind forms
  (the literal built by the new `emit_temp_list_literal` under a
  mirrored mark), and the top-level struct assignment gains the
  literal form; `struct_literal_head`/`struct_literal_text`
  recognise and split the head.
* Fixtures: new `struct_literal_assign_flow` (i386 8288; arm64
  16480, rv64 16480) and `struct_literal_assign_list` (i386 8300;
  arm64 16492, rv64 16492), both C-lane-oracle checked.
  `refuse/struct_list_field_assign` and
  `refuse/struct_nested_field_assign` became legal programs and
  are replaced by `refuse/list_field_rebind_double` and
  `refuse/struct_literal_assign_kind`; the `struct_mutation_refuse`
  pin swaps `nested_literal_target` for
  `nested_literal_mismatch` at count 6, so the refusal matrix
  stays 158. Existing struct fixture images are byte-identical.

## Gates (local)

* `test-native32` — PASS.
* `test-doc-claims`, `verify-entry` — run with the docs/manifest
  refresh in this slice.
* Refusal matrix 158; census 1,320 `.sa` / 9,858,313 B with this slice
  staged (rebased onto PR #210).
