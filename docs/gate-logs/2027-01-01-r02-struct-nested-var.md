# R02 — nested struct values from variables (2027-01-01)

Scope on `main` after PR #204 (`d0efde6` merge); gates run locally
before this log was committed.

## Findings

* A nested struct field built from an existing struct variable
  (`B { a, 2 }`) refused in native32 ("struct variable 'a' cannot be
  used ...") where the C lanes accept it: the literal dispatch in
  `emit_struct_value` handled brace literals and list literals, and a
  bare struct variable fell through to the scalar expression path,
  which cannot evaluate a whole struct value.
* A struct-returning make whose give name was bound by a call hold
  (`hold q = mk(v); give q`) or a copy hold (`hold r = q; give r`)
  refused with "struct return field kinds differ between give
  sites": the scan (`dbl_struct_ret_mask`) only recognised a give
  name bound by a same-body literal, so the packed kind mask stayed
  all-numeric and the emission-time verification rejected the real
  string/double bindings.
* Returning a struct that itself has a nested field stays refused by
  name at the give ("giving a struct with a nested struct field is
  not supported yet"): the 2-bit mask has no nested code and the
  caller could not reconstruct the inner type. No wrong answer is
  reachable on that path (reads of the unregistered inner fields
  refuse too).

## Probes (observed)

* Matching the C lane after the fix: nested-from-variable positional
  and named forms, three levels deep, string/double/list fields in
  the source, in-body builds (frame slots), deep assignment after a
  nested-var build (source value unaffected), call-hold gives,
  copy-hold gives at chain depth 2, and a transitive
  call-then-copy give.
* Refused by name, as before: a nested field built from a call
  (`B { get(7), 2 }` then reading `b.inner.n` -- refused in both
  lanes), a make returning a struct with a nested field, struct
  parameters (refused in both lanes).

## Changes

* `tools/native32.sa`: `emit_struct_value` gains a variable branch --
  a bare struct-variable field value routes through
  `emit_struct_copy` under `name.field`, registering the same
  bindings and kinds (3 for the nested field itself) as a `hold`
  copy. The scan's struct-return mask now follows copy holds
  (recursively, depth-capped) and call holds (the callee's packed
  `fn_retstr`) in the new `dbl_struct_mask_of`, and the mask write
  in `dbl_scan_scope` sets the fixpoint `changed` flag, so a caller
  scanned before its callee converges on a later pass.
* Fixtures: new `struct_nested_var` (i386 8571; arm64 22868,
  rv64 25256), `struct_nested_var_body` (i386 8248; arm64 16440,
  rv64 16440) and `struct_return_hold` (i386 8722; arm64 22868,
  rv64 25256), all C-lane-oracle checked. `refuse/struct_nested_var_init`
  became a legal program and was replaced by
  `refuse/struct_nested_call_init`; the refusal matrix stays 158.
  Existing struct fixture images are byte-identical.

## Gates (local)

* `test-native32`, `test-native-arm64`, `test-native-riscv64` — PASS.
* `test-sxisaexec`, `test-fn-budget`, `test-doc-claims`, `verify-entry`
  — run with the docs/manifest refresh in this slice.
* Refusal matrix 158; census 1,320 `.sa` / 9,858,313 B with this slice
  staged (rebased onto PR #210).
  staged.
