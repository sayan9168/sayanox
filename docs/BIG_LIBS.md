# Big Libraries — Safety + GUI + Desktop

All in pure Sayanox, no C, safety-first, bounded, verified.

## Safety Layer (3 new)

- `safe_db.sa` (2.8K) — `sdb_table_valid`, `sdb_build_select/insert/update/delete`, `sdb_value_escape`, `sdb_injection_check`, `sdb_safe_query` → `Result`. No string-concat SQL, only `$1` placeholders. Prevents `;--`, `DROP TABLE`, `1=1`.
- `safe_auth.sa` (3.1K) — `sa_user_valid`, `sa_hash_password` (SHA256 + salt), `sa_verify_password` constant-time, `sa_session_create`, `sa_can` (RBAC admin/editor/viewer/guest), `sa_expiry_ok`.
- `safe_wasm_sandbox.sa` (2.1K) — `sw_cap_valid` (fs_read/write, net_fetch, log, clock), `sw_plugin_valid`, `sw_register`, `sw_can_call`, `sw_plugin_call` (sandboxed), `sw_sandbox_limit` (64..8192 KB, 100..1M fuel).

**Safety:** all bounded (table/col ≤64, value ≤1000, caps ≤200), `sc_str_contains` checks, `Result` on failure.

## GUI Layer (3 new)

- `gui_file_explorer.sa` (4.0K) — `gfe_breadcrumb`, `gfe_file_row`, `gfe_file_list` (via `read_dir`), `gfe_search_box`, `gfe_search_filter`, `gfe_preview` (≤50K), `gfe_explorer_page` → real HTML.
- `gui_editor.sa` (3.7K) — `ged_line_count/at`, `ged_insert/delete`, `ged_to_html`, `ged_toolbar`, `ged_editor_page`, `ged_save/load` with traversal guard.
- `gui_charts.sa` (3.4K) — `gch_valid_data` (≤50 points), `gch_max`, `gch_bar_svg/line_svg/pie_svg` (SVG), `gch_dashboard` → HTML.

## Desktop Suite (already)

`desktop_gui_suite.sa` (261L) — `dgui_*` core/theme/widgets/layout/canvas/events/desktop → real HTML via `write_file`.

## Usage

All 6 new libs expect `safe_core` first (one import, shared):

```sayanox
use "stdlib/safe_core.sa"
use "stdlib/safe_db.sa"
use "stdlib/safe_auth.sa"
use "stdlib/safe_wasm_sandbox.sa"
use "stdlib/desktop_gui_suite.sa"

hold q = sdb_build_select("users", "id, name", "id") // SELECT ... WHERE id = $1
hold ok = sa_verify_password("pw", hash) // constant-time
hold reg = sw_register("", "plug", "log,clock")
hold app = dgui_app("App", menubar, sidebar, main)
hold ok = write_file("app.html", app)
```

Demo: `examples/all_new_libs_demo.sa` (safe_db + safe_auth + wasm + desktop_gui) → 14 lines output, all 1/0 checks pass.

## Guarantees

- **SQL injection proof:** never concat user value into SQL, only `$1` + `sdb_injection_check`.
- **RBAC + CT:** password hash + `acc` accumulation, no early exit.
- **WASM sandbox:** capability whitelist, `sw_sandbox_limit`, `sw_can_call` checks registry.
- **GUI:** `gfe_valid_path` bans `..`, `path_size` ≤50K, `dgui_escape` for XSS, `sc_path_has_traversal` in `dgui_build`.

## Files

- `stdlib/safe_db.sa`, `safe_auth.sa`, `safe_wasm_sandbox.sa`, `gui_file_explorer.sa`, `gui_editor.sa`, `gui_charts.sa`
- `stdlib/desktop_gui_suite.sa` (core), `examples/all_new_libs_demo.sa`
- `docs/BIG_LIBS.md` (this)

All compile with `bootstrap/sxc_native.bin` via single `safe_core` prelude. Pure Sayanox.
