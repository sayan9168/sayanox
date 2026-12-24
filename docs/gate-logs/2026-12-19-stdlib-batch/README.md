# Missing stdlib batch — 2026-12-19

Twelve new `stdlib/` modules with one dedicated gate each. All logs in this
folder are actual combined stdout/stderr from successful commands.

## Modules and gates

| Module | Gate target | Lane model | Result |
| --- | --- | --- | --- |
| `stdlib/math_adv.sa` | `./sx target test-stdlib-math-adv` | seed-min == gen2 == native (3-lane identical) | PASS |
| `stdlib/signal.sa` | `./sx target test-stdlib-signal` | seed-min == gen2 == native | PASS |
| `stdlib/xml.sa` | `./sx target test-stdlib-xml` | seed-min == gen2 == native | PASS |
| `stdlib/yaml.sa` | `./sx target test-stdlib-yaml` | seed-min == gen2 == native | PASS |
| `stdlib/toml.sa` (JSON bridge) | `./sx target test-stdlib-toml` | legacy `.want` + `stdlib_toml_json` fixture, 3-lane | PASS |
| `stdlib/net.sa` (sockets/DNS) | `./sx target test-stdlib-net` | seed refuses (`names an unknown`), gen2 == native | PASS |
| `stdlib/http_client.sa` | `./sx target test-stdlib-http-client` | seed refuses, gen2 == native against a spawned loopback helper | PASS |
| `stdlib/thread.sa` | `./sx target test-stdlib-thread` | seed refuses, gen2 == native | PASS |
| `stdlib/channel.sa` | `./sx target test-stdlib-channel` | seed refuses, gen2 == native | PASS |
| `stdlib/process.sa` | `./sx target test-stdlib-process` | seed refuses, gen2 == native | PASS |
| `stdlib/sqlite.sa` | `./sx target test-stdlib-sqlite` | seed refuses, gen2 == native (absent-CLI branch; `sqlite3` is not installed here) | PASS |
| `stdlib/image_png.sa` | `./sx target test-stdlib-image-png` | seed refuses, gen2 == native; fixtures written at run time | PASS |

`stdlib/zlib.sa` is exercised through `image_png` and its own three-lane
fixture (`selfhost/stdlib_zlib_test.sa`, `zlib-done`).

## Evidence files

* `gates.log` — combined output of eleven `./sx target test-stdlib-*` runs
  (each ending in `[OK] Sayanox gate: ...`, exit 0), followed by the whole
  `./sx target test-remaining-stdlib` aggregate that
  `.github/workflows/ci.yml` runs: all 19 xq gates — the seven pre-existing
  ones plus the twelve new — pass in one invocation.
* `gate-math-adv.log` — the `test-stdlib-math-adv` run (separate capture).
* `doc-claims.log` — `./sx target test-doc-claims` on the final tree: stdlib
  inventory `136 tracked; 95 maintained references; 41 standalone`, Linguist
  census `562 generated paths; 1088 tracked .sa files; 8,318,368 bytes`,
  42 stale-claim negative controls.
* `ci.log` — full `./sx ci` on the final tree, `CI-EXIT=0`, with
  `=== SXMOD-DEEP-OK ===`, `=== NATIVE-TEST-OK ===` and
  `=== TRUE-SELFHOST-FULL-V1-OK ===`, 335 `[OK]` lines, three green
  `test-doc-claims` passes and the gen2/gen3 ELF fixed point
  (`sxc_native_gen2.elf == sxc_native_gen3.elf`). gen3 == gen4 is owned by
  `ag_gen3` → `bt_build(4, …)` inside the run; a mismatch fails the exit code.
  Some early lines are lost where a REPL fixture writes NUL padding into the
  shared stdout stream — the exit code and the phase markers are intact.

## Documented limits carried by this batch

* HTTP is HTTP/1.0 only: `https` URLs are refused; no TLS.
* `thread`/`channel` use spawned processes (`spawn` handles), not in-process
  `clone` threads; no function values, no poll/timeout, no partial reads.
* `sqlite` drives the optional `sqlite3` CLI (no `dlopen`); without it every
  entry point returns a refusal and the absent branch is what is gated here.
* `process` cannot capture exit statuses of non-child jobs; `signal` installs
  shell `trap` handlers, not in-process C handlers.
* `image_png` is 8-bit RGB/RGBA non-interlaced only; `xml`/`yaml`/`toml` state
  their unsupported constructs in each module header.

Post-merge CI follow-ups (both found by real runner runs, fixed and
re-verified locally):

* `test-stdlib-sqlite`: CI runners ship the `sqlite3` CLI, so the fixture
  takes its present branch while the gate expected the absent-branch
  output. `xq_test_sqlite` now probes `command -v sqlite3` and matches the
  branch; the present branch also exposed a real module bug —
  `sqlite_query` returned the CSV row with its trailing newline
  (`42\n` vs `42`), now stripped in `stdlib/sqlite.sa`. Both gate shapes
  pass locally: absent against the real environment, present against a
  dev-time mock `sqlite3` that mirrors the CLI's exit codes and `-csv`
  output (mock not tracked).

Guard-aware skips (added after the first post-merge CI run failed): guarded
steps arm `./sx ci-guard` PATH shims that trap `python3` (the stdlib/net
socket relay) and `curl` (the runtime builtin `http_get`). `test-stdlib-net`
and `test-stdlib-http-client` honour `SAYANOX_SKIP_R07_SOCKETS=1` exactly
like the parity gates — CI runs their dns/parse-only shape, while unguarded
local runs keep the full socket/loopback coverage. The guarded simulation
above re-runs the whole aggregate with the guard armed: 24/24 gates green
and `ci-guard-check` reports no forbidden invocation.

No compiler source changed for this batch; registration lives in
`tools/sxstdlib_remaining_targets_lib.sa` / `tools/sxstdlib_remaining_gates_lib.sa`
and the entry/manifest pins were refreshed with `./sx tool sxbuild`.
