# R10 formatter Unicode evidence; multi-line list note corrected (2026-12-25)

Bounded increment on the R10 row: the Unicode layout evidence the register
asked for, plus correction of a stale example. Full parser structure in
the formatter remains open.

## Findings

- The syntax formatter (`tools/sxfmt_syntax_lib.sa`) computes no columns:
  indentation is bracket depth only, and horizontal whitespace collapses
  to single spaces. There is therefore no width-dependent layout decision
  for multibyte text to affect -- the risk worth pinning is byte loss or
  corruption, not alignment.
- The register's example of the lexical/parser gap ("a multi-line list
  literal tokenizes fine and is formatted even though the parser refuses
  it") is stale: the current parser accepts multi-line list literals
  (verified against the pinned anchor compiler), and the canonical oracle
  fixture `fx_source` already contains one (`hold xs=[1,2,<newline>3,4]`).

## Evidence

- New gate section `fx_unicode` in `tools/sxfmt_gate_lib.sa` (run by
  `test-sxfmt-syntax` after `fx_parity`): Bengali/CJK/emoji/accented bytes
  built with `chr()` (so the expectation does not depend on the gate
  file's own encoding) appear in a comment containing `{ } "quotes"`, a
  string assignment, a second comment, and a nested `show` with an
  interpolation hole. Assertions: hand-built oracle matches byte for
  byte; token preservation (whitespace-squeezed equality); no trailing
  whitespace; idempotence; the shipped binary's output matches the
  oracle; gen2 emits byte-identical C for raw and formatted source; both
  programs print the expected Unicode stdout.
- `./sx target test-sxfmt-syntax` — PASS.
- Docs: `docs/REMAINING_WORK.md` R10 ledger (landed note + correction),
  Linguist census (1,131 tracked `.sa` files / 8,483,422 bytes).
