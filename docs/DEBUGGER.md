# Debugging a Sayanox program

`tools/sxirexec` is the portable IR virtual machine. It executes the
target-independent IR listing that `tools/emit_to_ir` produces, and the same
program has been running under it since `test-ir-exec` started comparing
`seed-min == gen2 == native_aot == sxirexec` four ways. The debugger is that
interpreter with the stop test switched on, not a second interpreter written
next to it: `execute_ir` takes the path of a command script, and with the path
empty every branch the debugger would take is skipped, so a session and a plain
run cannot drift apart.

```sh
# Compile the source to its portable IR bundle, then debug that bundle.
./tools/sxirexec debug <program.sa> <work_dir> <session-file>
./tools/sxirexec debug <program.sa> <work_dir> -        # commands on stdin

# Or debug a bundle that already exists.
./tools/sxirexec debug-bundle <prog.ir> <data.bin> <patch.bin> <session-file>

# Without a target of its own, the tool is built like any other tool:
./sx tool sxirexec
```

`<work_dir>` is where the bundle lands (`prog.ir`, `data.bin`, `patch.bin`).
It is created if missing, and the ELF binary `native_aot` writes on the way is
deleted before anything executes, exactly as `compile-and-run` already does: a
debugging session cannot run a machine binary either.

## A session

The fixture `selfhost/debug_tests/fact.sa` prints `9` (1! + 2! + 3!) and is in
the native subset, so it emits portable IR. This script
(`selfhost/debug_tests/fact.session`) sets a breakpoint on the recursive call
and looks around:

```
# A scripted debugging session for fact.sa.
#
# The session always stops at the entry instruction first: that is where a
# script sets its breakpoints, before the program has run. After that, one
# command line is consumed per stop, so "step 3" is followed by whatever the
# script wants read at the instruction it stopped on.
#
# 0x000133 is the source offset prog.ir prints for the recursive call inside
# fact (`; source-offset 0001c8 -> I102`).
break src 0x000133
run
where
bt
info
step 3
where
reg SP
delete 46
info
break 46
continue
```

```
$ ./tools/sxirexec debug selfhost/debug_tests/fact.sa /tmp/dbg selfhost/debug_tests/fact.session
sxdbg: at src 0x000062 (ip 0/134, depth 0)
sxdbg: break at ip 46 (src 0x000133)
2
sxdbg: at src 0x000133 (ip 46/134, depth 3)
sxdbg: at src 0x000133 (ip 46/134, depth 3)
sxdbg: #0 returns to src 0x0001e5 (ip 90)
sxdbg: #1 returns to src 0x00026d (ip 123)
sxdbg: #2 returns to src 0x00007b (ip 5)
sxdbg: breakpoints: 46
sxdbg: at src 0x000092 (ip 7/134, depth 4)
sxdbg: at src 0x000092 (ip 7/134, depth 4)
sxdbg: SP = 0x2000ff38 (536936248)
sxdbg: deleted ip 46; 0 breakpoints
sxdbg: no breakpoints
sxdbg: break at ip 46
3
sxdbg: at src 0x000133 (ip 46/134, depth 3)
2
sxdbg: at src 0x000133 (ip 46/134, depth 4)
9
sxdbg: end of program after 365 instructions and 5 stops
```

Every line this debugger writes starts with `sxdbg:`; every other line is the
program's own output, printed where it happened. The last line says how the
session ended and what it cost.

## Where you are

A stop line carries three coordinates:

* **`src 0x000133`** — the byte offset `emit_to_ir --source-offsets` recorded for
  this instruction. It is the value `prog.ir` prints itself
  (`; source-offset 000133 -> I62`), so a reader of the listing can set a
  breakpoint without counting instructions. `break src <offset>` is the
  coordinate to prefer.
* **`ip 46/134`** — the index of the instruction in the VM's own instruction
  list, which is what `break <n>`, `step` and `next` talk about. It is *not*
  the `I<n>` label in `prog.ir`: the listing also contains the runtime stubs and
  the collector, which the VM executes as builtin calls rather than as
  instructions, so the two numbering schemes are related but not equal.
* **`depth 2`** — how many calls are live, which is the length of the VM's
  return-address stack.

## Commands

| Command | Meaning |
| --- | --- |
| `break src <offset>` | stop before the instruction that carries this source offset |
| `break <ip>` | stop before this instruction index |
| `delete <ip>` / `clear` | drop one breakpoint / all of them |
| `info` | list the breakpoints |
| `step [k]` | retire `k` instructions (default 1) and stop again |
| `next` | run until the current call returns, then stop |
| `continue` (`run`) | run to the next breakpoint |
| `back [n]` | rewind registers/ip/flags/return stack to the state `n` visits ago and re-execute from there (memory writes and program output are not undone) |
| `where` | print the current stop line |
| `src` | print the current source offset alone |
| `bt` | the return addresses on the call stack, innermost first |
| `regs` / `reg <name>` | all twenty registers and the flags / one register |
| `mem <addr> [len]` | hex dump `len` bytes (default 16, at most 256) of the VM's memory |
| `watch <reg>` / `watch mem <addr>` | stop before the first instruction after the register / the 8 bytes at the address change |
| `unwatch <reg>` / `unwatch mem <addr>` | drop that watchpoint |
| `watches` | list the watchpoints |
| `prof` (`profile`) | retired-instruction counts by source line (top 10; needs the line table) |
| `proff` | retired-instruction counts by function (from the IR `make` markers) |
| `profmem` | VM memory accesses in bytes by region (data/stack/heap, reads/writes) |
| `print <var>` / `vars` | value of a local/parameter of the current function / all of them |
| `core` | write a bounded text dump of the stopped VM state to `<workdir>/core.txt` |
| `help` | the command list |
| `quit` | stop the session, leaving the program where it is |

`regs` prints `A C D B SP BP SI DI R8..R11 BASE R13..R15` then `F0..F3`, the
same names `prog.ir` uses, plus the C/Z/S/P flags.

## How a session is driven

* A session always stops at the first instruction. That is where a script sets
  its breakpoints, before the program has run.
* After that, **one command line is consumed per stop**. If a script wants to
  read state after `step 3`, the following line is read at the instruction it
  stopped on.
* Blank lines and lines starting with `#` are skipped, in a script file and on
  stdin alike.
* On stdin (`-`), an empty line or end of input means "continue", so a session
  can be replayed from a file with `cat` or typed a line at a time.
* When a script runs out, execution continues to the end rather than stopping
  again.

Exit status is 0 for a session that ended normally or on `quit`, 1 for a VM or
emit failure, and 2 for a usage error. A session file that does not exist is an
error (exit 1) rather than a session that quietly runs the program without
stopping.

## What it does not do, and why

The debugger debugs the **portable IR**, so it can show what the VM has:
instructions, source offsets, optional emitted source-line tables, registers,
memory, the call stack, conditional register breakpoints, per-line retired
instruction counts, and program output in order.

* **Source line table (`SX_LINE_MAP`).** `sxirexec debug` passes
  `SX_LINE_MAP=<work>/lines.map` when emitting the bundle, so `line` (`l`)
  prints the current 1-based source line and text, and `break line <n>` sets a
  breakpoint at the first emitted instruction on or after line `<n>`. Bundles
  built manually without `lines.map` still debug normally by offset or `ip`.
* **Conditional breakpoints (`if <reg> <op> <val>`).** Any `break <ip>`,
  `break src 0x<off>`, or `break line <n>` command accepts an optional
  `if <reg> <op> <val>` suffix (`==`, `!=`, `<`, `<=`, `>`, `>=` over `A..R15`,
  `BASE`, `F0..F3`).
* **No variable names or types.** The portable IR has no debug information:
  what a stack slot means is known to the front end that emitted it, not to the
  VM. `mem`, `reg SP` and the frame base are what the machine offers.
* **Watchpoints (`watch <reg>`, `watch mem <addr>`).** Setting a watchpoint
  snapshots the register (hi/lo pair) or the 8 VM bytes at the address. The
  interpreter loop compares every snapshot before each instruction while
  debugging, so a change stops the session *before* the next instruction runs,
  with the new value already readable via `reg`/`mem`; the snapshot is then
  refreshed, so `continue` cannot retrigger the same change. Up to 16
  watchpoints (register or memory) can be live at once.
* **Per-line profiler (`prof`).** While debugging with a line table, every
  visited instruction is bucketed by the source line its offset maps to, and
  `prof` prints the total plus the top 10 lines (ties keep the smaller line).
  These are exact retired counts, so a pinned session is reproducible byte
  for byte; there is no memory profiler.
* **Per-function profiler (`proff`).** The IR loader records a function
  table from the `; --- make NAME[i] at ... ---` markers `emit_to_ir`
  writes (name + the instruction index where the marker appeared); slot 0
  is the entry code before the first marker. Every visited instruction is
  bucketed by the last function whose start is <= its ip, and `proff`
  prints the total plus every nonzero function (ties keep IR order).
* **Memory profiler (`profmem`).** Byte counters per region
  (data/stack/heap, reads and writes separately) live in the VM byte
  helpers, gated by `vm_mem_on`: on only while an instruction executes
  under the debugger, off inside the stop block — so plain runs pay
  nothing and the debugger's own reads (watch checks, `mem`, `core`) are
  not counted. Qword accesses count as the 8 byte accesses they are.
* **Variable inspection (`print`/`vars`).** `emit_bundle` asks `native_aot`
  for a fifth env-gated seam, `SX_VAR_MAP=<workdir>/vars.map`: at each
  function end the emitter sweeps parameters (from the fn table) and
  locals (from the g table) as `func name rbp-offset kind` lines (kind:
  0 number, 1 string, 2 list, 3 struct). Recording never touches `est`,
  so generated code is byte-identical with or without it. The debugger
  resolves a name against the current function (later records win) and
  reads the slot at `BP+offset`: numbers print as values, everything
  else as raw bits in `reg` format. Globals are not in the map.
* **Core dumps (`core`).** Writes `<workdir>/core.txt`: a header (ip, source
  offset, depth, retired/stop counters, flags), the return stack
  (innermost first), all twenty registers as 64-bit hex, and per region
  (data/stack/heap) the length, byte sum and first 256 bytes in hex. The
  dump is bounded by design — sums cover every byte, hex previews are
  capped — and deterministic, so a pinned session can compare it byte
  for byte. It is a text snapshot for inspection, not a resumable image.
* **Reverse execution (`back`).** While debugging, every visit snapshots
  its pre-execution state (ip, flags, all twenty registers, return stack)
  into a ring of the last 4,096 visits (110 numbers each; visits deeper
  than 64 calls are not recorded). `back [n]` (default 1) restores the
  state `n` visits ago, truncates the newer history, and re-executes from
  there — breakpoints fire again on the replay. Memory writes and program
  output are **not** undone: this is register-level rewind for inspection,
  so a replayed program prints its output again. Re-executed visits count
  in the visited/profiler counters like any other visit.
* **No machine-binary debugging.** The subject is the portable listing, which is
  the point: the run that is debugged is the same run the parity gate compares
  with three other backends.

## Verification

`./sx target test-ir-exec` builds `sxirexec`, then:

* runs `selfhost/debug_tests/fact.session` and compares the transcript byte for
  byte with the reviewed `fact.session.want`;
* pipes `selfhost/debug_tests/stdin.session` into the debugger with `-` and
  compares that transcript with `stdin.session.want`, so the stdin path is
  pinned too, including the `quit` ending;
* runs `selfhost/debug_tests/watch.session` (register and memory watchpoints,
  duplicate/unknown rejection, `watches` listing, `unwatch`) and compares that
  transcript with `watch.session.want`;
* runs `selfhost/debug_tests/prof.session` (per-line retired counts at the
  entry stop and at a late line breakpoint) and compares that transcript
  with `prof.session.want`;
* runs `selfhost/debug_tests/core.session` and compares both the transcript
  with `core.session.want` and the dumped `core.txt` with
  `core.dump.want`;
* runs `selfhost/debug_tests/proff.session` (per-function retired counts at
  the entry stop and at a late line breakpoint) and compares that transcript
  with `proff.session.want`;
* runs `selfhost/debug_tests/rev.session` (entry-stop `back` refusal, rewind
  to ip 2 and replay to the same breakpoint twice) and compares that
  transcript with `rev.session.want`;
* runs `selfhost/debug_tests/mem.session` (memory-profiler counts at the
  entry stop and at a late line breakpoint) and compares that transcript
  with `mem.session.want`;
* runs `selfhost/debug_tests/vars.session` (per-function variable values:
  entry-stop emptiness, `total` locals at two loop iterations, cross-function
  refusal) and compares that transcript with `vars.session.want`;
* runs the same program undebugged and compares the result with a native build,
  which is what makes the program output inside a transcript checkable against
  something the debugger did not produce;
* feeds a session path that does not exist and requires the run to fail, so
  "missing script" cannot silently become "ran it anyway";
* keeps the four 4-way parity cases and the five `native == IR VM` cases that
  were there before the debugger existed.

The transcripts pin the VM's own numbering (`ip 46/134`, `365 instructions`), so
a change in how instructions are counted, or in the IR this fixture emits, shows
up as a diff to review instead of drifting quietly.
