# R02 — whole-list rebinding and struct-typed returns (2027-01-01)

Scope on `main` after PR #195 (`0db9878ffd909b7c1742867cfcf95e899468731d`);
gates run locally before this log was committed.

## Findings

* Whole-list rebinding diverged: `xs = [1, 2]; xs = [1.5, 2.5]` refused
  in native32 ("a list of doubles is not supported, because a list
  element is one 32-bit word") while the C lanes re-kind the variable
  by the new literal (`1.5, 2.5, 2`). Every double-trigger rebind form
  probed (top level, in-body, push-after, alias-visible,
  wide-arithmetic, empty-then-push, kind change in both directions)
  refused the same way; integer rebinds already matched.
* Struct-typed returns diverged: the C lanes accept
  `make f(n) -> P { hold r = P { 1.5 }; give r }` with a held result
  (`1.5`), while native32 refused the header outright ("a make returns
  `-> num`, `-> str` or `-> list`"). Direct `show f(0).x` refuses in
  both lanes.

## Probes (observed)

* Rebinding, native32 (i386) vs seed_min C lane, all matching after the
  fix: decimal rebind `1.5, 2.5, 2`; integer rebind `3, 5, 3`; second
  decimal literal `3.5, 4.5`; wide-arithmetic rebind
  `2.14749e+09, 2.5`; push-after-rebind `3.5, 3`; in-body rebind
  `2.5, 2`; alias-visible `1.5, 9.5` and `5, 3`; single-element
  `1, 3.5`; wide-then-decimal `2.14749e+09, 1.5`; decimal-then-wide
  `2.14749e+09`; empty-then-double-push `1.5, 1`. String-list rebind
  refuses in both lanes.
* Struct returns, all three targets vs the C lane: numeric fields
  (`k, k + 1` → `11`), double field (`1.5`, `5`), string field
  (`hi`, `7`), result re-wrapped by another struct-returning make
  (`12`), multi-give bodies with agreeing kinds (`1.5, 3` / `2.5`),
  double-parameter field (`2.5`), field assignment after return
  (`16`, `100`).
* Negative probes: multi-give bodies whose field kinds disagree refuse
  in native32 (the C lane accepts -- a documented refusal divergence,
  never a miscompile); wrong-typed give, direct literal give, and
  `mk(5).x` refuse in both lanes. Struct copy assignment
  (`hold q = r`) refuses in native32 on unmodified `main` too -- a
  pre-existing boundary, not a regression of this slice.
* Bug-hunt probes: a recursive struct-returning make matches (`103`);
  a give inside a loop matches; two held results keep their own field
  words (`1`, `2`); a body with no give refuses in both lanes; a
  7-field return refuses in native32 (the v1 limit) while the C lane
  accepts; a make declared before its struct type compiles in
  native32 (`lift_structs` now runs first) where the C lane refuses --
  an accepted-more divergence with unambiguous semantics. String
  fields built from a string parameter, a local string hold, a chained
  hold of a parameter, `chr(...)`, or a `-> str` call initially
  refused at the give (the scan classified them numeric while the
  emitter made them string fields); the scan now mirrors the
  emitter's string-field test (`dbl_body_str_hold` plus the parameter
  kind table), and all match the C lane.

## Changes

* `tools/native32.sa`:
  * Rebinding: `dbl_scan_scope` marks a whole-list rebinding double
    when any element carries a double trigger (decimal literal or
    guarded wide arithmetic), guarded so an existing scalar/list kind
    is never retyped; the emission decimal refusal now fires only for
    unmarked lists, and appends take the existing double push path.
  * Struct returns: the header accepts `-> P {` for a registered
    struct type with at most 6 fields, packed as
    `10 + ti*4096 + kindmask` in `fn_retstr`; the scan
    (`dbl_struct_ret_mask`) fills the mask from the body's first
    struct give using the emitter's own field tests (`expr_fp_walk`
    for doubles; literal/`chr(...)`/`-> str` call/string parameter/
    local string hold for strings), and `emit_struct_give`
    re-verifies the actual bindings at every give. The giving side publishes field words into one shared
    area (`fn_names` `$retstruct`, allocated once); the caller
    (`emit_struct_call_result`) copies them into its own binding at
    once, numeric fields one word, string/double fields their pairs.
    `lift_structs` now runs before `lift_functions` so the header can
    resolve the type name (declaration lines are blanked either way;
    every existing size pin held).
* Fixtures: new `fp_int_width_rebind` (i386 9556; arm64 22868,
  rv64 25256) and `struct_return` (i386 8826; arm64 22868,
  rv64 25256), both checked against the C-lane oracle through the
  store checker on all three targets; size pins `iw_rebind`/`sr_ret`
  in `tools/sxisa_gates_lib.sa`.

## Gates (local)

* `test-native32`, `test-native-arm64`, `test-native-riscv64`,
  `test-sxisaexec`, `test-fn-budget` — PASS.
* `test-doc-claims`, `verify-entry` — run with the docs/manifest
  refresh in this slice.
* Refusal matrix stays 156; census 1,219 `.sa` / 9,470,747 B.
