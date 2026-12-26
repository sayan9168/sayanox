# R19 register/memory watchpoints in the IR debugger (2026-12-25)

Extends the R19 debugger row with watchpoints in `tools/sxirexec.sa`
(`sxirexec debug`). Reverse execution and core dumps remain open on the row.

## What landed

- `watch <reg>` snapshots a register's (hi, lo) pair; `watch mem <addr>`
  snapshots the 8 VM bytes at an address. Up to 16 watchpoints (either kind)
  live in preallocated parallel tables (`dq_watch_kind/id/hi/lo` + count),
  in the same style as the breakpoint table, so no outer binding is
  reassigned from a nested block.
- The interpreter loop compares every snapshot before each instruction while
  debugging (`dbg_watch_check`). A change prints
  `sxdbg: watchpoint <what> changed 0x<old> -> 0x<new>`, refreshes that
  slot's snapshot (so `continue` cannot retrigger the same change), and
  stops before the next instruction with the new value already readable.
- `unwatch <reg>|mem <addr>` drops one entry (table compaction, like
  breakpoint delete); `watches` lists them. Duplicate sets, a full table,
  unknown registers and unwatching a missing entry all report instead of
  silently succeeding.
- `help` gained the watchpoint line. No existing command or output changed:
  `fact.session.want`, `stdin.session.want` and `cond_line.session.want`
  still match byte-for-byte under the new binary.

## Evidence

- New pinned session `selfhost/debug_tests/watch.session[.want]` wired into
  `ep_ir` (`tools/sxparity_gates_lib.sa`) as `dbg_a6`, run by
  `./sx target test-ir-exec`. The session sets a register watch on `DI`,
  proves a duplicate set is rejected, sets a memory watch on the first
  stack slot (`0x2000ffe8`; SP starts at `0x2000fff0`), proves a bogus
  register is rejected with the usage line, lists the table, then observes
  both watchpoints fire with the expected values (memory `0 -> 5`, the
  pushed return index; `DI` `0 -> 0x4008000000000000`, the bits of `3.0`),
  unwatches `DI`, lists again, and requires a second unwatch to report
  "watchpoint not found" before the program runs to completion.
- `./sx target test-ir-exec` — PASS (`[OK] sxbuild target: test-ir-exec`).
- Falsifiability: the same session with `watch SI` substituted for
  `watch DI` produces a different transcript, so the pinned assertion can
  fail when the watched location changes.
- Docs: `docs/DEBUGGER.md` command table/limits/verification,
  `docs/REMAINING_WORK.md` R19 ledger (sixth step),
  `docs/STATUS.md` limits paragraph, and the Linguist census
  (1,131 tracked `.sa` files, 8,465,979 bytes).
