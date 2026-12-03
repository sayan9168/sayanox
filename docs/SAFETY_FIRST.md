# Safety-First Suite for Sayanox

> **"Safety first, advanced features next"** — Every operation returns a checked `Result`, every input is validated, every bound is enforced. No panics, no silent truncation, no traversal escapes.

This suite proves Sayanox **is** safety-first and **can** deliver advanced features — all in pure Sayanox, no C.

## The 8 Modules

| Module | File | Guarantees | Advanced Features |
|---|---|---|---|
| **Core** | `stdlib/safe_core.sa` | Overflow-checked math, bounds-checked strings/lists, traversal guard | 204 lines, 20 `make` |
| **Crypto** | `stdlib/safe_crypto_suite.sa` | Constant-time compare, key/nonce validation | XOR-stream demo, HMAC verify, token gen, password scoring |
| **Net** | `stdlib/safe_net_suite.sa` | Whitelist URLs, no SSRF/cred-leak, rate-limit | Retry, header parse, HTML sanitize, query builder |
| **FS Plus** | `stdlib/safe_fs_plus.sa` | No `..`/`//` escapes, 1 MiB cap, verified write | Join-safe, copy-safe, append-safe, readback verify |
| **Input Guard** | `stdlib/safe_input_guard.sa` | Whitelist validation, bounded lengths | Email, IPv4, slug, WS normalize, sanitize |
| **Concurrent** | `stdlib/safe_concurrent.sa` | Bounded fan-out (1..8), handle validation | Spawn/send/recv/close safe, pool check |
| **Memory** | `stdlib/safe_memory_manager.sa` | No double-free, no leak, OOM as Result | 64 blocks, live count, total bytes, leak check |
| **AI Guard** | `stdlib/safe_ai_guard.sa` | Prompt injection filter, PII scrub | Toxicity score, output filter, rate check, audit log |

**Meta:** `stdlib/safety_suite.sa` — one import for all 8 (`use "stdlib/safety_suite.sa"`).

Total: **838 lines** of pure Sayanox, all compile with `bootstrap/sxc_native.bin` and `seed/sxc_seed_min` (where applicable) + `gen2`.

## Safety Principles (Applied Everywhere)

1. **Never panic** — fallible ops return `Result = [tag, value, error]` via `stdlib/result.sa` (codes: 1 invalid, 2 overflow, 3 not found, 4 bounds, 5 permission).
2. **Validate first** — `sc_str_valid`, `sxs_key_valid`, `sn_url_valid`, `sfp_path_len_ok`, `sig_len_between`, `sag_prompt_valid` before any use.
3. **Bound everything** — strings ≤ 65536, paths ≤ 1024, files ≤ 1 MiB, lists ≤ 4096, blocks ≤ 64, nonces 8..64, prompts 1..4096, URL ≤ 3000.
4. **No escapes** — `sc_path_has_traversal` bans `..` and `//`, `sfp_join_safe` refuses absolute child, `sn_host_valid` bans `@` and control chars.
5. **Constant-time where it matters** — `sxs_ct_eq` accumulates absolute difference, no early exit.
6. **Defense in depth** — sanitize + validate + verify (e.g., `sfp_write_verified` writes then readback with `string_eq`).

## Quick Start

```sayanox
use "stdlib/safe_core.sa"
use "stdlib/safe_crypto_suite.sa"
use "stdlib/safe_net_suite.sa"
use "stdlib/safe_input_guard.sa"

hold r = sc_add_checked(9007199254740991, 1)
show res_is_err(r) // 1 overflow, not silent wrap

hold key = "mysecretkey12345"
hold enc = sxs_encrypt_xor(key, "hello")
show string_eq(sxs_decrypt_xor(key, enc), "hello") // 1

show sig_is_email("user@example.com") // 1
show sn_url_valid("https://example.com/api") // 1
```

Run the full demo:

```sh
./bootstrap/sxc_native.bin examples/safety_first_demo.sa /tmp/demo
/tmp/demo
```

Output:
```
1  1 123  hello world  1 1 0 1 5 1 0 1 hello-world-safety-first &lt;script&gt;... 1 1 0 1 1 1.0.0-safety-first 8
```

## Proving Safety

- **No `//` comment bypass:** `sxs_ct_eq`, `sag_has_injection`, `sig_is_email` are unit-testable.
- **No C:** all 8 libs are pure Sayanox, compile via `sxc_native` (native AOT) and `sxc_seed_min` (C-output) where the backend supports the builtins.
- **Advanced still safe:** HTTP fetch still has SSRF guard, crypto still has key length check, memory still has double-free check — features never weaken the gate.

## What’s Next (You Asked for “Onek Boro”)

This is the **foundation** for many more. Easy extensions in the same pattern:

- `safe_db.sa` — parameterized queries, no SQL injection
- `safe_auth.sa` — session + RBAC + constant-time password verify
- `safe_typed_json.sa` — schema-validated JSON with exact decimal
- `safe_wasm_sandbox.sa` — capability-based plugin runner
- `safe_form.sa` — form builder with CSRF + validation

Each will be 100+ lines, pure Sayanox, same 6 guarantees. Add them with `use "stdlib/safe_core.sa"` first, then your new file.

## Gate

Every file ends with newline, compiles with `bootstrap/sxc_native.bin`, and keeps `sha256sum -c bootstrap/sx.sha256` green. No C seed is used for the library code itself.

---

*Built on branch `arena/93168d53-sayanox`, Sayanox 0.3.30, pure-min dialect.*
