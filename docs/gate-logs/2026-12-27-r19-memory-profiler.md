# R19 memory profiler (`profmem`) — gate log (2026-12-27)

Eleventh step on R19 (IR debugger).

## Slice

- Global counters `vm_mem_counts = [data_r, data_w, stack_r, stack_w,
  heap_r, heap_w]` (bytes) incremented in the three region branches of
  `vm_read_byte` / `vm_write_byte` in `tools/sxirexec.sa`. Counting is
  gated by the global `vm_mem_on`:
  - `execute_ir` resets both at run start (flag 0, counters 0).
  - The flag is cleared at the top of the debugger stop block (so watch
    checks and the `mem`/`core` commands' own reads are not counted) and
    set again after the stop block, for the instruction execution that
    follows. Plain (non-debug) runs never set it and pay only the
    (false) branch check per byte access.
- New `profmem` command (`dbg_mem_show`): total bytes first, then
  per-region `read/written` counts; `sxdbg: no memory accesses recorded
  yet` at the entry stop. Qword helpers are built from byte helpers, so
  a qword access counts as 8 bytes — labelled as bytes in the output.
- Help line added. No signature changes (globals, not parameters).

## Evidence

- Pinned session `selfhost/debug_tests/mem.session` on `fact.sa` under
  `test-ir-exec` (assert `dbg_a12`): entry stop records nothing; at the
  line-25 stop (same stop as the per-line profiler session, 411 visits)
  the profile is 1,408 bytes: data 64 read / 120 written, stack
  608/616, heap 0/0 (fact.sa touches no heap).
- Falsifiability: sxirexec rebuilt from pre-slice source answers
  `sxdbg: unknown command: profmem`.
- All eight earlier debugger sessions byte-identical under the new
  binary (manual run + gate) — in particular `watch.session`, whose
  per-visit watch snapshots must not pollute the counts, and
  `core.dump.want` (the dump itself is read with counting off).
- `./sx target test-ir-exec` PASS; `./sx target test-doc-claims` PASS.
  Census: 1,131 `.sa` files / 8,504,215 bytes; pins refreshed.
