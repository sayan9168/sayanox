# Incremental types: implementation constraints

**Current contract (2026-10-28):** a generic struct type argument is `num`,
`str`, `list`, or an instantiation of another generic struct. `Box<Box<num>>`
and `Box<list>` are implemented on seed-min, gen2 and native and gated by
`./sx target test-generic-structs-nested`; a *concrete* struct name, an unknown name,
an escaped type parameter and the wrong argument count stay refused on all
three. This replaces the 2026-10-16 "scalar arguments only" decision — see
[Nested and list type arguments](#nested-and-list-type-arguments-2026-10-22),
which records what changed and why the earlier decision was reversed.
First-use literal/type-argument agreement now also holds on gen2/gen3; see
[First-use literal constraints](#first-use-literal-constraints-2026-10-27).
Dated implementation notes below are historical where they describe generic
structs as entirely absent or describe expansion work as still pending.

Status: seed hold annotations and fully typed num/str/list functions and generic function specialization implemented; **generic structs are implemented on all three backends** (2026-10-13) as one mangled concrete struct per instantiation, gated by `./sx target test-generic-structs` with a shared parity fixture and five named refusals. What is still missing is listed under "What is still missing" below.

## Historical implementation log (2026-10-13 through 2026-10-28)

The dated notes and retired C file names below are preserved as history. Use the
current contract above and [STATUS](STATUS.md) for present support.
<!-- historical-commands:start -->

The runtime kinds are double, string, double-list, and named literal-typed
struct. Function generics specialize by kind, not arbitrary structural type.
Gen2 already accepts optional `hold n: num = 4`, `hold s: str = "abc"`, and
`hold xs: list = [1, 2]` (`test-full-lang`). Seed-min now accepts these annotations outside `make` (including blocks
outside functions) and inside fully typed functions, tested by
`test-seed-hold-types` and `test-seed-typed-functions`. Do not strip annotations as a compatibility transformation:
`hold n: num = "x"` must never become an inferred string silently.

## Generic structs: what is implemented (2026-10-13)

`struct Box<T> { v }` declares a **template**: parameter names and field names,
and no layout. A template never becomes a struct of its own — it is recorded in
a separate table, and each *instantiation* becomes an ordinary concrete struct
under a mangled name:

| Instantiation | Mangled name | Emitted layout |
|---|---|---|
| `Box<num>` | `Box__n` | `typedef struct { double v; } Box__n;` |
| `Box<str>` | `Box__s` | `typedef struct { char *v; } Box__s;` |
| `Pair<num, str>` | `Pair__ns` | `typedef struct { double a; char *b; } Pair__ns;` |
| `Box<list>` (2026-10-22) | `Box__l` | `typedef struct { sx_list *v; } Box__l;` |
| `Box<Box<num>>` (2026-10-22) | `Box__Box__n` | `typedef struct { Box__n v; } Box__Box__n;` |
| `Pair<Box<num>, str>` (2026-10-22) | `Pair__Box__n_s` | `typedef struct { Box__n a; char *b; } Pair__Box__n_s;` |

Those are the suffixes generic **functions** already use, so the mangled name
*is* the type identity: `Box__n` and `Box__s` have their own field kinds, their
own typedef and — on native — their own GC block descriptor, and they can never
share a field slot. Creation is idempotent (look the mangled name up first), so
repeated rounds of literal scanning agree on struct indices and gen2/gen3 stay
byte-identical.

Measured against the five-point list this document used to carry as the price
of a safe implementation:

1. **Concrete type identity** — done: template plus fully substituted type
   arguments, mangled to one name per instantiation.
2. **Per-instantiation layouts** — done: a template's field list is copied into
   each instantiation and never mutated, and the template itself is not
   registered as a struct, so no literal can give it a layout.
3. **Ordered typedefs and native field/GC descriptors** — done for the
   supported forms: instantiations are created in first-use order, typedefs are
   emitted with the other structs, and native records the pointer-kind map per
   instantiation for its collector. There is no cycle check because a recursive
   layout cannot be spelled yet (see below).
4. **Kind checking at every boundary** — partly done: the type argument fixes
   the field kind at the literal, so one instantiation used with two kinds is
   refused by all three backends. Concrete named struct holds now work on all
   three: `hold p: Pt = Pt { 1, 2 }` and `hold q: Pt = p` preserve `Pt`'s
   identity; `hold p: Pt = 5` and `hold p: Pt = Other { 1, 2 }` are errors.
   Seed-min records the declared struct index beside the annotation; native
   records it during collection and rechecks it at emission. `make test-type-refusals` pins the positive copy plus both negative cases. Calls,
   returns and reassignment still cannot be checked against a struct type on
   every backend.
5. **A finite specialization worklist** — done by construction: instantiation
   happens on demand at a literal site, is idempotent and needs no recursion
   (nesting is refused), so the order is stable and gen3 is reproducible.

Per backend:

* **seed-min** (`selfhost/seed/sxc_seed_min.c`): a `GStruct` template table
  beside the concrete `StructDef` table; `parse_type_params`,
  `skip_struct_decl` and `instantiate_gstruct` are shared by all four places
  that walk a struct declaration, and instantiation happens where a struct
  literal is parsed, so `collect()`'s own right-hand-side scan learns the same
  mangled type that the assignment emits.
* **gen2** (`selfhost/compiler_min.sa`): a pre-pass — `gxscan` collects the
  templates, `gxpass` rewrites every instantiation to its mangled name and
  seeds `sdefs` with the instantiations in first-use order — so the existing
  struct machinery (field kinds, `ftypes`, typedefs) only ever sees a concrete
  struct. Both scans walk *positions* and build a string only once an
  occurrence is confirmed; see "Self-host memory ceiling" in
  [`STATUS.md`](STATUS.md) for why that is not a style choice.
* **native** (`selfhost/native_aot.c`): a `GSDef` template table plus
  `gs_find`/`gs_instantiate`, called at both struct-literal sites (kind packing
  and emission). The type arguments seed the per-field kind map that the
  collector's pointer scan uses, so a `Box<str>` field is a GC root and a
  `Box<num>` field is not — measured with a `Box<str>`/`Box<num>` pair kept
  alive across 3000 allocating iterations (`show gc_runs()` reports 2 and both
  fields survive).

`selfhost/generic_struct_box.sa` is the shared parity fixture: `Box<num>`,
`Box<str>`, a second `Box<num>` and `Pair<num, str>` in one program, printing
`7 seven 8 7 9 nine` byte-identically on seed-min, gen2 and native.
`make test-generic-structs` pins that fixture, the three mangled typedefs in
the generated C, the five refusals below, and the two older sections (the
concrete-name workaround and the dotted-field-read divergence).

### Refusals, measured 2026-10-13

| Program | seed-min | gen2 | native |
|---|---|---|---|
| `Box<num, str> { 7 }` (one parameter) | `Box takes 1 type argument, got 2`, exit 1 | `#error sayanox-min: undefined name: Box` | `struct 'Box' takes 1 type argument, got 2`, exit 1 |
| `Box<NumBox> { n }` (a *concrete* struct as a type argument) | `a type argument must be num, str, list or an instantiation of a generic struct (got 'NumBox')`, exit 1 | `#error sayanox-min: undefined name: Box` | the same sentence as seed-min, exit 1 |
| `Box { 7 }` (a bare template name) | `Box is a generic struct: write Box<num> { ... } with one type argument per type parameter`, exit 1 | `#error sayanox-min: unexpected '{' (expected the end of the statement or a new statement)` | `'Box' is a generic struct: write Box<num> { ... } with one type argument per type parameter`, exit 1 |
| `Box<num> { 7 }` and `Box<num> { "seven" }` | `Box__n field 'v' is num (its type argument says so), the literal gives str`, exit 1 | `#error sayanox-min: struct field is used with two different value kinds (number, string, list, or concrete struct)` | `struct 'Box__n' field 'v' is a number (its type argument says so), the literal gives a string`, exit 1 |

(The `Box<list>` row was removed on 2026-10-22: a list type argument is now
implemented. The four rows above are still refused by all three backends.)

All three backends refuse all four. seed-min and native name the problem; gen2
refuses three of them through its general undefined-name/stray-token errors, so
`make test-generic-structs` pins gen2's *failure* for those and pins its
wording only where gen2 names the problem (the two-kinds case). Freezing gen2's
weak wording in a gate would make it harder to improve, and no gate claims it
is good.

### What is still missing (measured 2026-10-13)

* ~~**Nested instantiations**~~ — **implemented 2026-10-22** on all three
  backends; see [Nested and list type arguments](#nested-and-list-type-arguments-2026-10-22).
* ~~**A list type argument**~~ — **implemented 2026-10-22**: `Box<list>` is
  `Box__l` and its field holds the list pointer.
* **A *concrete* struct as a type argument** — still refused everywhere
  (`Box<Pt>`). The template table is the only source of a type argument's
  identity; a concrete struct has no parameter list to substitute, so there is
  nothing a `Box<Pt>` instantiation would specialize. Pinned by
  `test-generic-struct-limits` and `test-type-refusals`.
* ~~**gen2's diagnostics for a bad type argument list**~~ — implemented
  **2026-10-28**: default-profile C emitters now prepend the template-specific
  reason for wrong counts, unsupported/unknown argument names and bare
  templates. General walker errors are retained for compatibility. See
  [Generic-head diagnostics](#generic-head-diagnostics-2026-10-28).
* ~~**gen2 learns field kinds from literals without checking type arguments**~~ —
  **fixed 2026-10-27** for the existing positional generic-field contract.
  A first bad literal now produces a precise semantic `#error`, without needing
  a previous good literal. The existing two-value-kinds error remains present
  for programs that also violate that rule. See the new gate coverage below.
* **Uniform struct-typed functions and generic-struct signatures** — this dated
  list predates the later concrete struct parameter/return slices on gen2/gen3
  and x86-64 native ([SYNTAX](SYNTAX.md), [NATIVE](NATIVE.md)). A uniform
  all-backend/native32 contract and generic-struct identity in function
  signatures still need a richer shared type representation.
* **Struct field annotations** — `p: Pt` inside a struct body is refused on
  all three backends since 2026-10-13 (`struct field annotations are not
  supported: write just the field name`, `test-type-refusals`). Before that
  it silently registered `Pt` as an extra field and changed the literal
  arity — the worst failure mode in this file. A literal after the colon
  (`k: 2`) remains the old tolerated spelling and registers field `k` only.

The adjacent divergence below predates this increment and is unchanged —
`make test-generic-structs` still pins it:

* a **dotted field read inside a struct literal** — `hold a2 = NumBox { a.v }` —
  is accepted by seed-min (prints the field's value) and refused by gen2
  (`#error sayanox-min: struct/list literal value must be a number, string,
  name, or nested struct`) and by native (`struct field 'NumBox.v' is used with
  two different types`). Portable spelling: bind the field first
  (`hold v = a.v`), then use the name in the literal.

This is a diagnostic increment, not a type-system increment: no layout, no type
identity and no specialization worklist was added, and the five requirements
above are all still open.

## Implemented seed hold-annotation increment

Collection, literal scanning and emission now share `hold_annotation()`.
The declared kind is stored separately from inference; collection preserves
that storage kind, and the full expression parser checks initializers and
later `hold`/bare assignments against it. Unknown names, incompatible
reannotations and kind mismatches are compiler errors, not C pointer casts.
The portable success fixture is checked against gen2 output; rejection tests
cover num/str/list mismatches and unsupported annotations.

Limits: annotations inside legacy untyped `make` are explicitly refused.
Legacy parameters may not shadow annotated globals; fully typed functions
have isolated environments and can reuse those names. Generic structs,
struct annotations and bare struct assignment are not added. This is not a
full inference rewrite or a native ABI change.

## Fully typed function increment

An ordinary signature table records each parameter and return kind, with
shared parsing in collection, scanning and emission. Prototypes and calls
use that table, including forward calls. Signatures are either fully typed
num/str/list with explicit return type, or legacy untyped numeric. All typed
calls check counts/kinds, including nested argument expressions in main.

Typed bodies have isolated parameters/locals, stable local kinds, optional
hold annotations, conditions, while/for and early returns. New block-local
bindings expire at block end; existing outer bindings are reassigned by
repeated hold. The subsequent structural return-path increment accepts either a returning
suffix or an exhaustive returning when/elif/else chain, including nested
branches. Functions with an explicit return signature may not fall through.
Loops are conservatively treated as possibly executing zero times; no
constant-condition or termination proof is claimed. String parameters are copied on
entry for alias-safe reassignment; lists share references. Seed allocations
remain uncollected. Generic specialization now reuses this typed-body
contract (see GENERICS.md); global captures remain absent.

`test-seed-typed-functions` compares seed/gen2 typed calls, recursion,
string/list alias behavior, control flow and typed-function for loops. A
former seed-only fixture covers sibling-block names, typed forward calls
and boolean literal arguments; these cases now also pass on gen2 with
dedicated regressions. Native parameter reassignment is now covered by test-native-param-reassign;
function-local for now has frame-local binders/hidden state and recursion/GC
coverage. Native list growth now preserves aliases via GC-traced forwarding
links; test-native-for-functions and test-native-list-alias cover these paths. `test-typed-sig`
and `test-stdlib` retain separate supported three-backend comparisons.


Native now accepts num/str/list hold annotations at top level and inside
functions, and bound type variables in specialized generic bodies
(`test-native-generic-local`). This also promotes the original annotated
function-local loop fixture to native coverage. Native generic bodies are
emitted on demand rather than forcing an unused numeric specialization.
None of these changes provides generic struct type identities or layouts.


Gen2 now isolates function parameter/local tables and restores the incoming
name-table lengths when a nested function block closes. This fixes valid
sibling-branch declarations of different kinds and same-named globals versus
function locals. The compiler's existing top-level flat declaration contract
is intentionally unchanged. That declaration-tracking increment did not supply reference diagnostics or
native sibling-kind scoping; gen2 reference checking is now added separately. Structural return-path
checking has since been added separately (below).

Gen2's subsequent bounded list-expression increment supports complete literal
returns through existing hold/list checks, and numeric-expression list arguments, now including variables, checked
nested calls, modulo/comparisons and indexing. General list postfix/struct-field
expressions, whole-program expression/type analysis and generic structs remain
open. See SYNTAX.md for the exact boundary.
A caller-frame GC anchor fixes the observed -O0 root-loss bug; focused -O0/-O2
compiler/program tests and all four bootstrap gates pass. This does not expand
the collector's conservative, target-dependent portability guarantees.


## Structural return-path checking

`test-return-paths` covers seed, gen2 and native. Typed num/str/list functions
and instantiated generic functions must return on every structurally reachable
fall-through path. A give guarantees a return; sequential suffixes can finish
otherwise unreturned paths; a branch chain guarantees a return only if every
arm does and a final else/otherwise exists. Nested branches compose. The seed
no longer insists that the last top-level statement itself be give.

The scanner skips quoted/escaped text, comments and balanced expression
brackets/braces. It is separate from ordinary expression and type validation,
not a replacement for it. Loops never establish a guaranteed return, even
`while true`; use a returning suffix. Nesting beyond 128 cannot establish a
proof. Legacy untyped function behavior is unchanged. This conservative
structural analysis is implemented; arbitrary termination/constant-condition
reasoning, full undefined-name checking, generic structs and the remaining
list-expression extensions are not.


## Gen2 reference-resolution increment

Value and call names are now checked before lowering each supported expression
statement category, against the active value tables and collected signatures.
This covers initializers, arithmetic, nested calls, list/index expressions,
assignments, conditions, loops, returns and instantiated generic bodies.
Unknown names/callees emit explicit diagnostics. Field labels/selectors,
quoted/commented text, builtin-like variable names, string iterators and
forward/generic calls have positive regressions.

`test-name-resolution` is part of test-typed-sig/native-test. Function-local
scope boundaries are honored. Legacy top-level flat bindings remain unchanged;
definite assignment, full expression type analysis and top-level lexical-scope
redesign are not claimed. Generic structs and the outstanding inline-list
expression extensions remain unimplemented.


## Typed inline numeric-list expressions

A typed recursive precedence parser now lowers inline lists before lexical
kind tables expire. It checks numeric results, nested call arity/kinds, scalar
operators and index operands; specialization requests now record parameter
kinds early enough for this check. Strings/lists may be intermediate values
consumed by matching calls, not final numeric-list elements. Generated double
temporaries preserve the list varargs ABI and left-to-right element evaluation
in the newly lowered inline path. Allocation/evaluation remain in loop and
branch expressions. Native list inference/counting now accepts comparisons,
matching its existing comparison emitter.

Shared fixtures match seed/gen2/native. Seed sequencing now has an explicit
linked builder stack and passes the shared order fixture at O0/O2; nested and
recursive constructors have a separate regression. Gen2's legacy named-hold
and direct-literal-return constructors have not been migrated to the new
sequenced lowering.

The parser now resolves named/nested struct fields through concrete field
metadata. Checked whole-call parsing accepts numeric postfix results, grouped
list literals and indexed list-returning calls as arguments. Generic argument
inference uses a resolved expression kind when available rather than assuming
that a leading list token means a list-valued argument. Unknown fields,
nonstruct selectors and parameter-kind mismatches have seed/gen2 regressions.

Inline-only string runtime dependencies have their own regression. Arbitrary
literal-headed/grouped expressions outside these checked call paths, generic
structs, full expression type inference and definite assignment remain open.

## 2026-10-15 boundary and prerequisites

Concrete list-valued fields now exist on **seed-min, Gen2 and native**. Seed-min
has an explicit `FT_LIST` field kind, emits `sx_list *`, preserves the list
pointer instead of copying elements, and fixes an early-pass provisional `for`
binder once literal scanning discovers the field kind. Gen2 has a distinct
field tag `3`, emits `sx_list *`, and type-lowers concrete literals/copies,
nested chains, indexed reads/writes, list-field index conditions and `for v in
p.xs`. Native already stores each struct field as one word; a list field uses
that word as the list pointer and its `BK_STRUCT` tracer marks it.
`test-list-struct-fields` proves shared seed-min/Gen2/native aliasing and
`for v in p.xs`, list growth through an alias, list/number field-conflict
refusal, and native collection retention. `test-gen2-list-struct-fields` compiles/runs strict-C
Gen2 coverage for pointer layout, literals/copies, indexed read/write,
conditions, nested layout and iteration, and pins clear refusals for generic
kind conflicts, direct field `push`, whole-list `show`, and whole-list
conditions.

> **Superseded on 2026-10-22.** Both paragraphs below were accurate when
> written; `Box<list>` and `Box<Box<num>>` are now implemented on all three
> backends. The conditions this section set out are what the implementation
> had to meet, and
> [Nested and list type arguments](#nested-and-list-type-arguments-2026-10-22)
> answers them one by one.

Generic `Box<list>` remains deliberately refused. The concrete representation
is not a claim of generic specialization parity: safe support still needs a
generic layout/GC worklist and explicit type-argument propagation.

`Box<Box<num>>` remains refused on all three backends. This is the current
bootstrap-dialect limit: safe support needs recursive specialization identity,
a bounded worklist, dependency-ordered layouts, cycle rules and correct native
tracing for each pointer field. Merely accepting nested angle brackets or
mangling a nested name would not meet those requirements.

`test-type-refusals` now builds and executes the positive `hold p: Pt` copy on
seed-min/gen2/native and checks scalar and wrong-concrete-struct failures. It
is real named-layout checking, not untyped acceptance.

## Permanent bootstrap contract (2026-10-16 decision) — reversed 2026-10-22

> **Reversed on 2026-10-22.** This section called the scalar-only boundary
> *permanent*. It is not any more: `list` and nested instantiations are
> implemented on all three backends. The word "permanent" was the wrong word
> to use — the cost list below was a real engineering estimate, but calling an
> estimate a contract turned a to-do into a promise never to do it. The text
> is kept verbatim because the requirements it set are exactly what
> [Nested and list type arguments](#nested-and-list-type-arguments-2026-10-22)
> has to answer. What is *still* refused is a concrete struct name, an unknown
> name, an escaped type parameter and a wrong argument count.

The current bootstrap dialect permanently limits generic struct type arguments
to `num` and `str`. Nested generic/struct arguments and `list` arguments remain
explicitly refused on seed-min, Gen2 and native. Earlier “still missing” and
“prerequisite” discussions above describe the cost of a possible *different*,
expanded dialect; they are not a promise to add these forms to this bootstrap
contract. This decision supersedes earlier broad statements that generic
structs are wholly unimplemented: scalar instantiations work; recursive/list
instantiations do not.

No new layout or GC descriptor is introduced. In particular, concrete
`sx_list *` fields on all three backends do not prove generic list-field
specialization, and native concrete pointer tracing is not recursive generic
layout support. A future proposal must establish recursive canonical identity,
a bounded dependency worklist, cycle/size rules, ordered layouts and matching
per-field tracing before lifting any refusal. String-bearing and list-bearing
recursive layouts would need collection-pressure retention tests, not just
matching `sizeof` or mangled names.

Both public gates (`test-generic-structs`, `test-type-refusals`) depend on the
cross-backend refusal matrix in `test-generic-struct-limits`. As of 2026-10-22
that matrix holds seven bad *type arguments* (a concrete struct name in first
and in second position, an unknown name, an escaped type parameter, too many
arguments, too few, a bare template name) and three bad *literals* (a nested
or list instantiation filled with the wrong kind). Valid specializations —
including a nested one — precede each bad request to detect accidental reuse
of a wrong layout. Gen2 must emit `#error` and fail downstream C compilation;
seed/native must exit nonzero with diagnostics. This is refusal coverage; the
positive support is gated separately by `test-generic-structs-nested`. See [GENERICS.md](GENERICS.md#permanent-bootstrap-boundary-generic-structs-2026-10-16)
for the exact scope and known diagnostic limitations.

## Nested and list type arguments (2026-10-22)

A generic struct type argument may now be `list`, or an instantiation of
another generic struct. `Box<Box<num>>` is `Box__Box__n` and its field holds a
`Box__n`; `Box<list>` is `Box__l` and its field holds the list pointer. Three
backends, one spelling, one fixture
(`selfhost/generic_struct_nested.sa`, eleven byte-identical lines).

### What actually blocked it

Not the generics pass. The 2026-10-13 note guessed that nested instantiation
needed "recursive specialization identity, a bounded worklist,
dependency-ordered layouts, cycle rules and correct native tracing". The
measurement on 2026-10-22 found one concrete blocker and three non-problems:

* **gen2 could not represent a struct-typed struct field at all** when the
  value came from a *name*: `struct Outer { b }` with `hold o = Outer { i }`
  gave `field 'b' of struct 'Outer' is not a struct`, while the same program
  written with a nested *literal* (`Outer { Inner { 7 } }`) already emitted
  `typedef struct { Inner b; } Outer;` and worked. So the layout existed and
  only the literal's *name* case was missing: the struct-literal walker looked
  a name up in the string table (`sdecls`) but not in the struct-variable
  table (`svars`). That is the whole fix, and it is what
  `test-struct-field-struct` now gates positively on all three backends.
* **Identity** needed no new machinery: the mangled name already *is* the
  identity, and a nested argument just contributes a longer code.
* **Ordering** needed no worklist or sort: build the inner instantiation
  *first*, and the outer one necessarily has a higher struct index, which is
  the order the typedefs are emitted in. `test-generic-structs-nested` pins
  `Box__n`'s typedef line number as lower than `Box__Box__n`'s.
* **Cycles** cannot be spelled. A type argument is written out in full at the
  literal site, so the nesting depth is bounded by the source text; there is
  no name a template could use to refer to itself. gen2 additionally caps the
  recursion at depth 8.

### Mangling

The suffix after `__` is one code per argument: `n`, `s`, `l` for `num`,
`str`, `list`, and the inner mangled name for a nested instantiation. Codes
run together while every one of them is a single letter, so `Pair<num, str>`
is still `Pair__ns` and nothing that existed before changed name. As soon as
one argument is nested the codes are separated by `_`:

| Written | Mangled |
|---|---|
| `Box<num>` | `Box__n` |
| `Box<list>` | `Box__l` |
| `Box<Box<num>>` | `Box__Box__n` |
| `Box<Box<Box<num>>>` | `Box__Box__Box__n` |
| `Pair<num, str>` | `Pair__ns` |
| `Pair<Box<num>, str>` | `Pair__Box__n_s` |
| `Pair<num, Box<str>>` | `Pair__n_Box__s` |

### Per backend

* **seed-min** (`selfhost/seed/sxc_seed_min.c`): `instantiate_gstruct` now
  recurses. A type argument that is a name followed by `<` and known to the
  template table is instantiated first, contributes `SD[inner].name` as its
  code, and is recorded in a parallel `nks[]` array so the literal can check
  *which* struct the field must hold. The `TY_LIST` refusal is deleted; the
  existing `FT_LIST` field kind does the rest.
* **gen2** (`selfhost/compiler_min.sa`): the pre-pass grew three functions.
  `gxargs` parses one type-argument list recursively and returns a record of
  `ENDPOS / CODE / COUNT / DEFS`, where `DEFS` carries the `Name:fields;`
  record of every nested instantiation innermost-first; `gxmerge` folds those
  into the running instantiation list without duplicating a typedef. `gxskip`
  lets a type-argument list span lines and contain `// ...` notes, which
  seed-min's `skip()` always allowed. Everything downstream still sees only
  concrete struct names.
* **native** (`selfhost/native_aot.c`): `gs_instantiate` recurses the same
  way, with `gss[sid][i]` recording the struct identity of a nested argument
  so the kind pass can refuse `Box<Box<num>> { Box<str> { "x" } }` by naming
  both mangled types. A struct field is one machine word and `BK_STRUCT`
  tracing already visits every word, so a nested field is a collector root
  with no new descriptor.

### What is still refused, and by whom

| Program | seed-min | gen2 | native |
|---|---|---|---|
| `Box<Pt>` (a *concrete* struct) | names it, exit 1 | `#error`, C will not compile | names it, exit 1 |
| `Box<Nope>` (unknown name) | names it, exit 1 | `#error` | names it, exit 1 |
| `Box<T>` (escaped parameter) | names it, exit 1 | `#error` | names it, exit 1 |
| `Box<num, str>` / `Pair<num>` (arity) | names it, exit 1 | `#error` | names it, exit 1 |
| `Box` (bare template) | names it, exit 1 | `#error` | names it, exit 1 |
| `Box<Box<num>> { 7 }` | `field 'v' is Box__n (its type argument says so), the literal gives num` | **accepted** (see below) | the same sentence |
| `Box<Box<num>> { aBoxStr }` | `the literal gives a Box__s` | **accepted** (see below) | the same sentence |
| `Box<list> { 7 }` | names it, exit 1 | **accepted** (see below) | names it, exit 1 |

The three gen2 acceptances are the **long-standing divergence** recorded under
"gen2 learns field kinds from literals" above, not a new one: a single literal
that contradicts its own type argument gives gen2's `ftypes` the literal's
kind. Nested arguments inherit it unchanged. A *second* literal of the other
kind is still refused by all three. `test-generic-struct-limits` asserts the
two checking backends by name and says in its own output that gen2 diverges.

### First-use literal constraints (2026-10-27)

The C-output frontend used to accept a lone `Box<num> { "seven" }`, inferring
`Box__n.v` as a string. The shared frontend now checks expected generic field
kinds at both ordinary-value and completed-nested-literal recording sites.
For example, gen2/gen3 emit:

```text
#error sayanox-min: Box__n field 'v' is num (its type argument says so), the literal gives str
```

`gxpass` collects expectations only from already-parsed, first-use literal
heads, including their nested type arguments. It does not add a full-source
scan to the default profile. Repeated instantiations reuse the metadata.
The seed profile retains its existing full-source type-argument diagnostics.
This preserves the existing contract: fields map positionally to arguments
when their counts match; unequal counts keep their inferred layout. This is
not struct field annotations or arbitrary structural typing.

`./sx target test-generic-struct-limits` retains all seven type-argument
refusals and the three earlier literal mismatches, extends the latter to the
C emitters, and adds eleven cases: all six primitive/list mismatch directions,
a wrong direct nested struct, bad scalar/nested second `Pair` fields, a bad
nested inner literal and a function-local mismatch. Seed/native must return failure with
the expected diagnostic (native retains its existing two-types wording for
the function-local case); C emitters must output the expected semantic
`#error` and their output must fail host C compilation. For literal and
positive checks, gen3 participates when available (and can be required with `SXSUITE_REQUIRE_GEN3=1`).

The positive companion `selfhost/generic_struct_first_literal.sa` covers
num/str/list, `Pair`, nested literals, strings/comments resembling bad
literals, and unchanged unequal-field-count inference. Seed and C emitters
compile it at `-O0` and `-O2` with strict pointer/declaration warnings; their
eight output lines must match the checked-in oracle and native output.
Existing `test-generic-structs` and `test-generic-structs-nested` remain
separate positive/negative parity gates.

Acceptance for this increment passed on 2026-10-27:

```sh
./sx ci
./sx target test-generic-struct-limits test-generic-structs test-generic-structs-nested test-seed-bootstrap-budget test-recovery
SXSUITE_REQUIRE_GEN3=1 ./tools/sxsuite generic_struct_limits selfhost/seed_tests/generic-types-gen3
./sx target all-sayanox
./tools/sxpack verify
./sx verify-entry
sha256sum -c bootstrap/sx.sha256
```

The full CI chain includes gen3 == gen4. The 64 MiB C1 emission is byte-identical
to the uncapped C output. Recovery parts and the compiler-source checksum pin
were refreshed; the native compiler anchor and `sx` binary are unchanged.

### Generic-head diagnostics (2026-10-28)

The default C-output profile now carries a semantic error out of the existing
`gxpass` alongside rewritten source and expected field metadata. It reuses the
Sayanox diagnostic helper on only the offending head span, rather than adding
another full-source scan. Invalid heads are recovered only through a balanced
closing angle bracket followed by a literal brace; the recovered head must end
within 4096 bytes. Longer or incomplete syntax retains the existing walker errors.
A previous-word check excludes template declarations; generic function body
diagnostics remain deferred to the existing on-demand specialization walker;
quoted strings and comments retain the pass's existing lexical skipping.

Examples of the leading generated-C diagnostics:

```text
#error sayanox-min: Box takes 1 type argument, got 2
#error sayanox-min: Pair takes 2 type arguments, got 1
#error sayanox-min: a type argument must be num, str, list or an instantiation of a generic struct (got 'Nope')
#error sayanox-min: Box is a generic struct: write Box<num> { ... }
```

This supplements rather than removes the walker's existing errors. It does not
introduce concrete-struct type arguments, field annotations, a new generic type
representation, or a promise to diagnose every malformed syntax form precisely.
The older measured refusal table above remains historical for gen2's wording.

`tools/sxsuite.sa` keeps all seven earlier type-argument refusals and adds bare
`Pair` and three-argument `Pair` cases. Each of these nine cases now requires a
specific semantic `#error` on gen2 and gen3 when available, and the generated C
must still fail compilation. Seed/native must still reject with a generic
refusal diagnostic. The fourteen literal-agreement refusals and strict O0/O2
positive parity companion remain unchanged. All new compiler/test logic is
Sayanox; no host-language test script or build recipe was added.

`selfhost/generic_head_conditions.sa` additionally preserves the default C
profile's existing numeric bindings that share a template name. Less-than
comparisons, bare conditions and compound `when`/`while` conditions must still
compile at O0/O2 and print the four-line oracle on gen2/gen3. The fixture also
preserves unused generic bodies with bound `T`, including nested blocks; the
negative cases place a generic function before the bad literal to verify scope
restoration. This is explicitly
a C-profile regression, not a claim to expand the seed/native shared slice.

Acceptance for this increment passed locally on 2026-10-28 with native guards
armed, their bin directory first on PATH, and `ci-guard-check` at exit:

```sh
./sx ci
./sx verify-entry
./sx target test-native-bootstrap doctor test-driver test-remaining-stdlib test-sxpkg-pubkey test-sxpkg-transfer-hardening test-sxc-native test-sxisaexec test-sxmod-deep
SXSUITE_REQUIRE_GEN3=1 ./tools/sxsuite generic_struct_limits selfhost/seed_tests/generic-diagnostics/gen3
./sx target test-recovery all-sayanox
./sx ci-guard-check
```

These cover both checked-in CI workflow acceptance chains, without changing
workflow YAML, lowering budgets or disabling a gate. Gen3 == gen4, C1 emission
under 64 MiB (byte-identical to uncapped output), no-Make/poison-tool integration,
release-plan validation and offline recovery all passed. Recovery parts and
the compiler-source checksum pin were refreshed; `sx` and the native compiler
anchor are unchanged. This does not claim a remote CI run or a published release.

<!-- historical-commands:end -->
