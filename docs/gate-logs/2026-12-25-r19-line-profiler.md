# R19 per-line profiler in the IR debugger (2026-12-25)

Extends the R19 debugger row with a per-line retired-instruction profiler
in `tools/sxirexec.sa` (`sxirexec debug`). Per-function profiling, memory
profiling, reverse execution and core dumps remain open on the row.

## What landed

- While debugging with a source-line table loaded, the interpreter loop
  buckets every visited instruction by source line: `dbg_src` maps the
  instruction to its source offset, `dbg_line_for_src` maps the offset to
  a 1-based line, and `dq_prof_counts[line]` (preallocated to the table's
  maximum line at load) is incremented at the same stop point that counts
  retired instructions. Instructions with no mapped line (runtime stubs
  before the first mapped offset) are not bucketed.
- `prof` / `profile` prints `sxdbg: profile by source line (<total>
  retired)` followed by the top 10 lines as `sxdbg: line <n>: <count>`
  (ties keep the smaller line number); with no line table it reports
  `sxdbg: no source line table available`, and before anything mapped has
  retired, `sxdbg: no instructions retired yet`.
- Counting runs only inside the existing `dq_dbg_on` block, so plain runs
  pay nothing; the four pinned sessions (`fact`, `stdin`, `cond_line`,
  `watch`) are byte-for-byte unchanged under the new binary. The help text
  also gained the watchpoint line (landed with watchpoints; restored here
  where it had been lost from `dbg_help`).

## Evidence

- New pinned session `selfhost/debug_tests/prof.session[.want]` wired into
  `ep_ir` (`tools/sxparity_gates_lib.sa`) as `dbg_a7`, run by
  `./sx target test-ir-exec`: entry-stop `prof` (nothing mapped retired
  yet), `break line 25`, `continue`, then `prof` showing 408 bucketed
  instructions with line 6 (the `when n <= 1` test) hottest at 87, the
  recursive-call line 10 at 72 — a deterministic transcript (411 visited,
  3 on unmapped stub instructions).
- `./sx target test-ir-exec` — PASS.
- Docs: `docs/DEBUGGER.md` command table/limits/verification,
  `docs/REMAINING_WORK.md` R19 ledger (seventh step), `docs/STATUS.md`
  limits paragraph, and the Linguist census (1,131 tracked `.sa` files /
  8,479,050 bytes).
