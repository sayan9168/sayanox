# Desktop & GUI Suite for Sayanox

> **Desktop apps in pure Sayanox** — no Electron, no C bindings. One `use` builds window, widgets, layout, canvas, theme, events.

## One Import

```sayanox
use "stdlib/desktop_gui_suite.sa"

hold app = dgui_app("My App", menubar, sidebar, main)
hold ok = write_file("app.html", app) // open in browser → desktop-like app
```

**Suite:** `stdlib/desktop_gui_suite.sa` (261 lines, pure Sayanox, compiles with `bootstrap/sxc_native.bin`)

## 7 Layers Inside One File

| Layer | Prefix | What | Functions |
|---|---|---|---|
| **Core** | `dgui_` | Escape, tag, color `#rrggbb`, size check | 8 |
| **Theme** | `dgui_` | Primary #2563eb, bg, radius, css vars, light/dark | 10 |
| **Widgets** | `dgui_` | Button, input, heading, card, list, badge, modal, table | 10 |
| **Layout** | `dgui_` | Flex row/col, center, grid, spacer, sidebar, container | 8 |
| **Canvas** | `dgui_` | SVG, rect, circle, text — safe colors | 5 |
| **Events** | `dgui_` | onclick, alert, navigate, toast | 5 |
| **Desktop** | `dgui_` | Menubar, toolbar, statusbar, dialog, notification, build | 9 |

All inputs bounded (title ≤100, body ≤50000, colors `#rrggbb`, sizes 1..4096). No `..` traversal in `dgui_build` — uses `sc_path_has_traversal` from `safe_core`.

## Build 3 Apps in 40 Lines

See `examples/desktop_gui_demo.sa`:

```sayanox
use "stdlib/desktop_gui_suite.sa"

hold menubar = dgui_menubar_str("<span>File</span><span>Edit</span>")
hold side = dgui_tag("a", "link", "Dashboard")
hold toolbar = dgui_toolbar(dgui_button("new", "New File"))
hold cards = concat(dgui_card("Welcome", "Safety first"), dgui_card("Files", "Browse"))
hold main = concat(toolbar, dgui_tag("div", "card-grid", cards))
hold app = dgui_app("Sayanox Desktop Suite", menubar, side, main)
hold ok = write_file("examples/desktop_app.html", app)
show ok // 1 → real HTML file, open in browser
```

Run:

```sh
./bootstrap/sxc_native.bin examples/desktop_gui_demo.sa /tmp/demo_gui
/tmp/demo_gui
# → 1 1 1 1.0.0-desktop-gui
# → creates examples/desktop_app.html (1.3K), dashboard.html, canvas.html
```

Open `examples/desktop_app.html` in any browser — menubar, sidebar, toolbar, cards, statusbar. Real desktop UX from pure Sayanox.

## Safety + Advanced

- **Safety:** every string ≤4096, escaped (`&lt;` `&gt;` `&amp;`), colors validated, path traversal blocked.
- **Advanced:** flex/grid layout, SVG canvas, modal/dialog, dashboard builder, theme vars.

Add more:

```sayanox
hold svg = dgui_svg(400, 200, dgui_rect_svg("#2563eb"))
hold page = dgui_html_shell("Canvas Demo", svg)
hold ok = write_file("canvas.html", page)
```

## What Else Can This Become?

- `gui_file_explorer.sa` — file list + preview + search
- `gui_editor.sa` — text area + syntax highlight + save
- `gui_charts.sa` — bar/line/pie via SVG (safe numbers)
- `desktop_electron_bridge.sa` — `spawn` + `write_file` to drive real window

All follow same pattern: `use "stdlib/desktop_gui_suite.sa"` first, then your app.

## Gate

- Pure Sayanox, no C
- Compiles: `bootstrap/sxc_native.bin` + `seed/sxc_seed_min` (where builtins allow)
- Demo builds real HTML files via `write_file`
- `sha256sum -c bootstrap/sx.sha256` stays green (libs are additive)

---
*Built on `desktop_gui_suite.sa` v1.0.0-desktop-gui, branch `arena/93168d53-sayanox`*
