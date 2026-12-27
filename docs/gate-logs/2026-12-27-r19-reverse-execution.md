# R19 reverse execution (`back`) — gate log (2026-12-27)

Tenth step on R19 (IR debugger).

## Slice

- While debugging, every visitpushes a pre-execution snapshot into a ring
  of 4,096 entries x 110 numbers in `dq_hist`: ip, cf/zf/sf/pf, return
  depth, regs_hi x20, regs_lo x20, return stack x64. Visits deeper than
  64 calls are not recorded; `dq_dbg_st[8]` skips the push for the first
  re-executed visit after a `back` (its state is already the newest
  snapshot).
- `back [n]` (default 1): if the ring holds <= n snapshots it refuses
  (`sxdbg: back: no earlier state recorded`). Otherwise it stashes the
  target slot in `dq_dbg_st[9]`/`[10]`, prints the restored stop line, and
  the post-command-loop block performs the actual restore (ip, flags,
  registers, return stack, ring truncation), then re-enters the loop so
  execution replays from the restored ip and breakpoints refire.
- Memory writes and program output are NOT undone; re-executed visits
  count in the visited and profiler counters. Help line added.

## Compiler quirk found (and worked around)

The first version restored state inside the command handler. Symptoms:
`back` printed the right restored ip, but execution resumed at the OLD
next ip (visited count equalled the undebugged base; a step-trace showed
the replayed breakpoint never refiring). Diagnosis by isolation:
plain-variable assignment inside a `when` nested 2 deep propagates
(standalone scope test), but the handler's `ip = ...` (nested inside
`when` > command `while` > `when` > `when/otherwise`) did not reach the
post-loop block — while `dq_back_done = 1` in the same handler did.
A second trap: `continue` jumps to the loop bottom, where
`ip = next_ip` runs with the stale pre-restore `next_ip`.
Fix: the handler only stashes slot/count in `dq_dbg_st[9..10]` (list
elements always land); the restore runs in the post-loop block
(`next_ip = ip` before `continue`, `op = 0 - 1` so no stale instruction
executes on the way out).

## Evidence

- Pinned session `selfhost/debug_tests/rev.session` on `fact.sa` under
  `test-ir-exec` (assert `dbg_a11`): entry-stop refusal; `break 4` +
  `continue`; `back 2` prints ip 2 and replays to the ip4 stop
  (`reg A` = 0, identical to the first-pass stop); second `back` rewinds
  to ip 3 and replays again; final `continue` runs to completion:
  426 instructions = 421 base + 5 replay visits (ip2 x1, ip3 x2, ip4 x2
  extra), 4 stops.
- Falsifiability: sxirexec rebuilt from pre-slice source answers
  `sxdbg: unknown command: back`.
- All seven earlier debugger sessions byte-identical under the new binary
  (manual run + gate).
- `./sx target test-ir-exec` PASS; `./sx target test-doc-claims` PASS.
  Census: 1,131 `.sa` files / 8,501,553 bytes; pins refreshed.
