# R02 — struct copy and assignment (2027-01-01)

Scope on `main` after PR #198 (`1dd4a6ff4ae336f88512f29c4550417903e8fe45` merge; rebased from the PR #196 base);
gates run locally before this log was committed.

## Findings

* Struct copy diverged: `hold q = r` and same-type `q = r` refused in
  native32 ("struct variable 'r' cannot be used in an arithmetic
  expression" / "struct assignment is not supported") while the C
  lanes copy by value (`5, 99, 6` -- mutating `q.x` leaves `r.x`).
* C-lane semantics probed first: numeric, string and double fields
  copy by value (pairs included); nested struct fields copy
  recursively; a list field aliases the source element block
  (element writes through the copy are visible in the source, and an
  assignment takes the source's length); a cross-type assignment
  refuses in both lanes; a copied value gives from a struct-returning
  make.

## Probes (observed)

* Matching the C lane on i386 after the fix: top-level copy with
  mutation (`5, 99, 6`), in-body copy (`21`), same-type assignment
  (`7`), string+double copy with later double field assignment
  (`hi, 1.5, 1.5`), nested+list copy reads (`3, 5, 2`), chained copies
  (`5, 5`), give-a-copy (`9`), nested extraction (`hold h = b.inner`).
* Documented divergences: an assignment whose type has a list field
  refuses in native32 (the C lanes alias) -- the name tables are
  append-only and `slot_of` reads the first entry, so the destination
  block cannot be reseated; element assignment through a list field
  (`r.xs[i] = v`) and deep field assignment (`r.inner.n = v`) refuse
  exactly as on unmodified `main` (a recorded
  native_aot-common-denominator boundary).
* The seed lane refuses the combined fixture source (a
  struct-returning make followed by an inline list inside a nested
  struct literal: "inline list arguments: unbound expression name"),
  so the give-a-copy form is its own fixture.

## Changes

* `tools/native32.sa`: new `emit_struct_copy` (fresh destination
  storage; field kinds read from the source's strnames/listnames
  bindings; list fields alias the element block and its `!` double
  marking) wired into the `hold` dispatch beside the struct-literal
  and struct-call forms, and new `emit_struct_assign` (copies into the
  existing destination slots, recursive for nested fields, named
  refusal for list fields) wired ahead of the scalar assignment path.
* Fixtures: new `struct_copy` (i386 8603; arm64 22868, rv64 25256) and
  `struct_copy_return` (i386 8404; arm64 16596, rv64 16596).
  `refuse/struct_nested_whole_value.sa` became a legal program
  (nested extraction) and was replaced by
  `refuse/struct_assign_list_field.sa`; the refusal matrix stays 156.

## Gates (local)

* `test-native32`, `test-native-arm64`, `test-native-riscv64` — PASS.
* `test-sxisaexec`, `test-fn-budget`, `test-doc-claims`, `verify-entry`
  — run with the docs/manifest refresh in this slice.
* Refusal matrix stays 156; census 1,263 `.sa` / 9,592,231 B (after rebase onto PR #198).
