# R02 Gap 1 — Double as List Element / Param / Return

**Status: IN PROGRESS — Plan + First Slice**
Branch: `arena/93168d53-sayanox` (2026-12-03 start)

## Gap Definition (from STATUS.md)

> `hold x = 1.5` works (8-byte slot, kind=2), but `hold xs = [1.5]` is refused:
> `refuse/fp_double_list.sa` → *"a list of doubles is not supported, because a list element is one 32-bit word"*
> Double as param `make f(d: num)` with `f(1.5)` is refused as `unknown numeric struct field 'd1.5'`
> Needs same 8-byte model in list and call paths.

Size: **Large** — touches list storage, emit, load/store, call displacements, budget.

## Current 8-Byte Model (landed)

- `hold a = 1.5` → `names="|a=slot|"`, `strnames="|a=2|"`, `data[slot]=low`, `data[slot+4]=high`
- `show a` → load both words → call `%g` routine (i386 only, 656B, 29 fixups)
- Reassign `a = 0.125` / `a = b` → kind-aware store (kind 2 accepts literal or double var)
- AArch64/RV64IM still refuse double store by name — explicit, not nonsense output

## What Must Change

### 1. List Storage: 4-byte → 8-byte per element for double lists

Current (tools/native32.sa:7260):
```sayanox
data = put_zeros(data, 4 * (lel - 1))   // lel = element count
eslot = lslot + 4 * lk                  // read/write offset
```

Needed for double list:
```sayanox
hold is_dbl_list = list_has_decimal(lb) == 1  // already detected at 7146
when is_dbl_list == 1 {
  when arch != 0 { fail("only i386 has FPU") }
  data = put_zeros(data, 8 * (lel - 1))
  eslot = lslot + 8 * lk
  // emit double immediate: split into low/high words from decimal literal
  // store both words at eslot/eslot+4
}
```

New table: `listkinds = "|xs=2|"` where 1=int, 2=double. Same encoding as `strnames` (2=double). Keeps 64-global limit.

Budget: `fn_listcap` counts elements, but `fn_frame_words` must count `2*lel` for doubles? Check BUDGET.md §4: `lists` budget is element count, `locals` is words. Double list needs 2 words per element → update `fn_frame_words += 2*(lel-1)` analog to frame locals.

### 2. List Write: `xs[i] = 1.5` and `push(xs, 1.5)`

`push` currently one 32-bit word (16 cap). For doubles:
- `push(xs, 1.5)` needs 2-word push, capacity 8 doubles (16 words / 2)
- Index check: `emit_checked_index` needs element size param (4 vs 8)
- Dynamic len `|#xs|` still counts elements, not words

### 3. List Read: `xs[i]` and `show xs[i]`

Current: `emit_load_var(eslot)` → integer print
Needed: detect `listkinds[xs]==2` → load 8 bytes → `%g` call

`show xs[i]` path already has folding for `fp_has_double`, but list element read is new: need `show` of double element → route to `dbl` show path (same as `show a`).

### 4. Call Params: `make f(d: num, x: str)` → `f(1.5)`

Current: `fn_ptypetbl` encodes 0=num, 1=str. Need 2=double.
- Parser: allow `d: double` or keep `num` but detect double arg at call site?
- Simplest first slice: keep `num` param, but at call `f(1.5)` detect double literal and emit 8-byte push (two words) vs 1-word.
- Displacement calc: double param = 2 words on stack (like str=2 words), vs num=1
- Prologue: copy double arg from caller's stack area into frame local (like str params already do via `sp_*`)

### 5. Return Double: `make f() -> num { give 1.5 }`

Current: `fn_retstr` 0=num, 1=str. Need 2=double.
- `fn_retpair` shared absolute pair currently for `->str` (pointer,length). For double reuse same slot as (low,high)
- Caller copies 8 bytes immediately after call, before next call clobbers slot
- `give 1.5` in `->num` body: currently integer expr path; need double literal path

## Evidence Required (per R02 gate)

1. `selfhost/native32_tests/fp_list_double.sa` — literal list `[1.5, -0.25, 123.456]` → `show xs[0]` etc, len 3, 15 byte oracle
2. `selfhost/native32_tests/fp_list_push_double.sa` — `hold xs=[]; push(xs,1.5); xs[0]=2.5`
3. `selfhost/native32_tests/fp_param_double.sa` — `make f(d:num)->num{d*2}; f(1.5)`
4. `refuse/fp_double_list.sa` becomes legal → delete, update matrix 105→104
5. New refusals: double on AArch64/RV64IM, mixed int/double list, overflow (8-cap)

All 6-way parity, deterministic i386 size pinned, goldens for ARM/RV.

## First Slice: Literal Double List + Show (this PR)

Scope to keep review small:
- Only `hold xs = [1.5, 2.5]` literal at top level + `show xs[i]` 
- i386 only, AArch64/RV64IM keep refusing (gate log states reason)
- No param/return yet, no push yet, no index write yet

Steps:
1. Add `listkinds` global (replaces unused `list_has_decimal` check's refuse)
2. In list literal emitter, branch on `list_has_decimal(lb)` → emit 8-byte path
3. In list read emitter, check `listkinds` → emit 8-byte load + `%g` call site (`dbl_calls`)
4. Add `fp_list_double.sa` fixture, verify `selfhost/native32_tests/fp_list_double.want`
5. Update `STATUS.md` gap description to "partial: literal double list landed, push/param/return remain"

## Risks

- 64-global limit: `listkinds` reuses one slot (check `selfhost/native_aot.sa` limit)
- Frame word count: must update `fn_frame_words` correctly or budget gate fails
- Data image arch-neutrality: double bits same on all ISAs, but storage width differs — data segment must stay pinned size

---
*Next: Implement first slice, gate with `sx target native32` (i386) + `test-native-*`.*
