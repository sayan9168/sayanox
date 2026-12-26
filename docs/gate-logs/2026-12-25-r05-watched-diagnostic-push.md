# R05 workspace-wide diagnostic push on watched-file changes (2026-12-25)

Closes the diagnostic-push residual on the R05 row. Compiler-grade
incremental re-parse and edit merging remain open.

## The gap

`diagnostics(text, dir)` in `tools/sayanox_lsp.sa` reads `use` targets from
disk (an unreadable target is `SX1005` "cannot read module ... looked next
to the document"). But `workspace/didChangeWatchedFiles` only republished
the changed files themselves: if `dep.sa` was removed or broken on disk,
an open buffer that uses it kept its stale diagnostics until the user
edited it.

## The change

In the `didChangeWatchedFiles` handler (`tools/sayanox_lsp.sa`), after
`watched_refresh` publishes the changed files, every open dependent is
republished from its buffer text — the same
`diagnostics(txt, dir_of(uri))` computation as didOpen/didChange. A
dependent is an open buffer (slots 0-5) whose `use`/`module` targets name
a changed file (`buffer_depends_on` resolves targets exactly as
`diagnostics()` does); unrelated buffers get no frame, and a changed file
that is itself open stays owned by didChange. Ordering is slot order,
after the changed-file publishes, so a client sees the cause before the
dependents. Pure Sayanox; no protocol surface changed (same
`publishDiagnostics` notifications).

## Evidence

- New probe session 10 (`run_probe_part6` in `tools/sxlsp_probe.sa`, 7 new
  facts, contract 61 -> 68 in `tools/sxlsp_gate_lib.sa`). The probe gained
  a phased driver (`read_frame`/`read_frames`/`read_to_eof`, bounded reads
  mirroring `tools/lsp_ide_test.sa`): it spawns the server, opens
  `watchmain.sa` (buffer only, `use "watchdep.sa"`) while `watchdep.sa`
  exists on disk and requires a clean publish with no `SX1005`; it then
  deletes `watchdep.sa`, sends `didChangeWatchedFiles` for it, and
  requires (a) the changed file republished empty (unreadable), (b) the
  open dependent republished with `SX1005` / "cannot read module", (c) the
  dependent publish ordered after the changed-file publish, and (d)
  exactly one such republish.
- `./sx target test-lsp` — PASS with the 68-fact contract
  (`gl_assert_out` over the probe's labelled stdout).
- Falsifiability: the same probe run against the pre-change server exits 1
  at "dependent diagnostics name the missing module" (the changed-file
  publish fact still passes, as that behavior pre-existed), so session 10
  cannot pass without the republish.
- Docs: `docs/LSP.md` (watched-files row, limits, disk-observation note),
  `docs/STATUS.md` and `docs/REMAINING_WORK.md` R05 ledgers, Linguist
  census (1,131 tracked `.sa` files / 8,475,796 bytes).
