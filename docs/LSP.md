# Sayanox LSP

A language server for `.sa` files maintained in Sayanox, including protocol,
scanning and binder logic. The Sayanox driver builds the native executable;
there is no maintained C filesystem bridge. Host filesystem/runtime facilities
remain necessary dependencies.
There is no Node or Python runtime in the path: the server is a native binary
that speaks JSON-RPC 2.0 with `Content-Length` framing on stdin/stdout.

```sh
./sx target lsp        # builds tools/sayanox_lsp from Sayanox
./sx target test-lsp   # a full session, checked fact by fact
tools/sayanox_lsp < session.txt        # or wire it into an editor
```

## Capabilities

| Method | Support |
|--------|---------|
| `initialize` | yes — `textDocumentSync: {openClose: true, change: 2}` (incremental, full replacements still accepted), completion/hover/definition/documentSymbol/references/formatting/workspaceSymbol/diagnostic/rename/signatureHelp/codeAction providers, `positionEncoding: utf-16`, `serverInfo: sayanox-lsp 2.0` |
| `initialized` | yes |
| `textDocument/didOpen` | yes — stores the document in the open-document table (four slots) and publishes diagnostics |
| `textDocument/didChange` | yes — incremental (up to eight `range` + `text` objects, applied in order) and full-text changes; rewrites that document's slot and re-publishes its diagnostics |
| `textDocument/didClose` | yes — clears that document's slot, publishes empty diagnostics for its URI and stops serving it |
| `textDocument/publishDiagnostics` | on every open/change |
| `textDocument/diagnostic` | pull model (`kind: full`) |
| `textDocument/documentSymbol` | `make` (Function), `struct` (Class), `hold` (Variable) |
| `textDocument/completion` | keywords/builtins plus lexical document/import symbols and namespaced module members; prefix-filtered user symbols, duplicate labels suppressed |
| `textDocument/hover` | builtin documentation, a `make` signature, or the variable's declaration |
| `textDocument/definition` | jumps to the **binder** of the word under the cursor: a parameter or a `hold` in the enclosing function body, else the top-level `make` / `hold` / `struct` line (2026-10-22) |
| `textDocument/references` | every occurrence of the word under the cursor **in the scope that binds it**: a local or parameter is reported inside its own function body only, a top-level name across **open documents plus eligible workspace disk files**, as `Location[]` with UTF-16 columns that cover the whole word. Words inside string literals and `//` comments are not occurrences. `context.includeDeclaration: false` leaves out the binder; a position that is not on a word answers `[]` |
| `workspace/symbol` | symbols from open buffers plus a bounded scan of the initialized local folder; case-insensitive substring query. Open buffers override disk copies; queries refresh the disk snapshot. See limits below |
| `textDocument/formatting` | the `tools/sxfmt.sa` rule set over the protocol: one whole-buffer `TextEdit`, or `[]` when the document is already formatted |
| `textDocument/rename` | a `WorkspaceEdit` with the same resolution as references: a local is renamed **inside its own body**, a top-level name in **every open document and every indexed folder file** (declaration included, strings and comments left alone); the new name must be an identifier, otherwise `null` |
| `textDocument/signatureHelp` | the declaration of the innermost call enclosing the cursor **on the same line, in the same document**, with its parameter list and the argument index the cursor is in; `null` when no declaration is found |
| `textDocument/codeAction` | one action, "Format this Sayanox document", carrying the whole-buffer formatting edit; `[]` when the document is already formatted |
| `workspace/didChangeWatchedFiles` | yes (2026-10-22) — registered with `client/registerCapability` for `**/*.sa` when the client offers dynamic registration; each change re-reads the file and publishes its diagnostics, a delete clears them, and files the client has open are left to `didChange` |
| `shutdown` / `exit` | yes (EOF also ends the session) |

## Error responses (robustness)

A client should never wait for an answer that will not come. The server
follows JSON-RPC 2.0 for input it cannot dispatch (`./sx target test-lsp-robust`,
probe `tools/sxlsp_probe.sa`):

| Input | Response |
|---|---|
| a request (has an `id`) with a method the server does not implement | error `-32601` "method not found", with the same `id` |
| a notification (no `id`) with an unknown method | **no response** (the spec says so) |
| a body that is not a JSON object (`this is not json`) | error `-32700` "parse error", `id: null` |
| an object with no `method` | error `-32600` "invalid request", with its `id` or `null` |
| junk lines before a `Content-Length` frame | skipped; the next valid frame is answered |
| a frame that ends before its declared length | the session ends cleanly; no crash |

After any of these the server keeps serving the next valid request.

Request ids are echoed as sent, so a **string id** (`"id":"abc-1"`) comes back
with its quotes and escapes, a number or `null` comes back unchanged, and a body
with no `id` is a notification (no reply). Covered by `test-lsp-robust`.

Limits, stated plainly: framing needs `Content-Length`, so a header-less stream
is ignored until one appears.

## Diagnostics

Diagnostics are computed from the document text and the file system — not from
a regex over one line:

| Code | Severity | Meaning |
|------|----------|---------|
| `SX1001` | error | unknown statement: the line starts with a word that is neither a keyword/builtin nor a declared `hold`/`make`/`struct` — and the line is not an assignment or a call |
| `SX1002` | error | unterminated string literal |
| `SX1003` | error | unbalanced braces (with the count of unclosed blocks) |
| `SX1004` | error | unbalanced parentheses |
| `SX1005` | warning | `use "file.sa"` cannot be read next to the document (the same resolution the compiler uses) |

## Editor setup (Neovim)

```lua
nvim.api.nvim_create_autocmd("FileType", {
  pattern = "sa",
  callback = function()
    vim.lsp.start({
      name = "sayanox",
      cmd = { "/path/to/sayanox/tools/sayanox_lsp" },
      root_dir = vim.fn.getcwd(),
    })
  end,
})
```

## How it is built and tested

* `tools/sayanox_lsp.sa` implements the protocol/scanning: a JSON reader (string escapes,
  `\uXXXX`), a JSON writer with escaping, the document scanner, the diagnostic
  pass, symbols, completion, hover, definition, references, the formatter and
  the framing loop.
* `tools/sxlsp_probe.sa` pipes six real sessions into the binary —
  (1) initialize, didOpen, hover, definition, documentSymbol, completion,
  diagnostic, didChange, shutdown, exit; (2) a closed document; (3) the
  four-slot cap; (4) references with and without the declaration, plus a
  non-word position; (5) workspace/symbol and formatting; (6) rename across
  the open documents, signature help on a two-parameter call, and the format
  code action (offered, then empty once formatted); (7) incremental sync — the
  advertised `change: 2` capability, a range replacement, the dropped old
  identifier, a line deletion and an out-of-range clamp; (8) three change
  objects in one notification — two replacements and an insertion — and prints
  one line per verified fact, 47 in all. `./sx target test-lsp` asserts that exact list, and
  the target is part of the `true-selfhost-min` gate — i.e. the LSP is
  exercised by `./sx target test`.
* The server keeps up to **four documents** open. It applies up to eight `range`
  edits per `didChange` notification, in order, and still accepts full
  replacements. It advertises
  UTF-16 positions and converts UTF-8 scanner offsets at the protocol
  boundary.

## Incremental text sync (2026-10-31)

`initialize` advertises `textDocumentSync: {"openClose": true, "change": 2}`, and
`textDocument/didChange` accepts both change forms:

* `contentChanges: [{"text": "..."}]` (no `range`) replaces the whole buffer, so
  an editor configured for full sync keeps working;
* `contentChanges: [{"range": {...}, "text": "..."}]` splices the UTF-16
  `(line, character)` range out of the current buffer and inserts the text.

Positions go through the same UTF-16 helpers hover/definition use. A character
past the end of its line clamps to the line end, a line past the last line
clamps to EOF, and a reversed range becomes an insertion at its start, so a
malformed edit cannot move text outside the document. Diagnostics are
re-published for the edited document exactly as before.

Up to **eight** change objects are applied per notification, in order, each to
the buffer as the previous one left it; an object without a `range` is a full
replacement of that document. That bound is a resource limit, not a protocol
subtlety: a ninth object in the same array is ignored rather than partially
applied, and the server does not try to re-order or merge overlapping edits
beyond the sequential rule the protocol specifies.

Limits that remain: the open-buffer cap is now six (raised from four in 2026-12-02), and this is text
splicing - not compiler-grade incremental re-parsing - and not a
workspace-wide diagnostic push. `test-lsp` drives real framed sessions that
replace an identifier, delete a line, append at an out-of-range position and
send three change objects in one notification, then check `documentSymbol`,
`formatting` and `diagnostic` responses, including that the replaced names are
gone and that the inserted text is diagnosed. The server still is not
IDE-complete; R05 in the [remaining-work register](REMAINING_WORK.md) lists what
is left.

## Multiple documents (2026-10-13)

The server used to keep ONE document: a second `didOpen` overwrote it, so with
two Sayanox files open in an editor every request for the first file was
answered from the second file's buffer — a wrong answer, not a missing one.
(`didChange` was guarded against a foreign URI; `didOpen`, `hover`,
`definition`, `documentSymbol` and `textDocument/diagnostic` were not.)

It now keeps a table of six documents (raised from four in 2026-12-02).
... output truncated ...
epth those
braces return to. Tokens and comments are never rewritten.

`format_edit(text)` answers `[]` when `format_text` gives back the same text —
so a client leaves an already-formatted buffer alone — and otherwise one
`TextEdit` whose range is the whole document: `{0,0}` to one past the last
newline when the text ends with one, else to the UTF-16 width of the last line.
`newText` goes through the existing `json_esc`, so newlines, quotes and
backslashes are escaped.

The probe feeds it the same badly indented source that `./sx target test-sxfmt` feeds
the formatter program (`hold x = 1  ` with trailing spaces, a `}` and a `//`
inside a string literal, a nested block) and asserts the indentation, the
stripped trailing whitespace and the whole-buffer range, which is what makes
"the LSP formats like `sxfmt`" a checked claim rather than a comment.

## Bounded local workspace folder index (2026-10-16)

The built server now finds declarations and references in `.sa` files that
were **never opened**, including subdirectories and more than four disk files.
This is an on-demand filesystem snapshot index, not a persistent/incremental
symbol database. Each `workspace/symbol` or `textDocument/references` refreshes
the manifest and reads eligible disk files. No shell command or external
indexing service runs.

### Root, overlay and refresh behavior

* `initialize.params.rootUri` selects one local folder. If absent/null/empty,
  the first `workspaceFolders` URI is used. Only `file:///...` and
  `file://localhost/...` are accepted; percent escapes are decoded and the
  root is canonicalized with `realpath`. Invalid escapes, encoded NUL,
  nonexistent roots and nonlocal/HTTP roots give an empty disk index, without
  breaking later requests. No root means the prior open-buffer behavior.
* `workspace/symbol` merges the six open buffers with eligible disk symbols.
  An exactly matching open URI suppresses its disk copy, so unsaved text wins
  and a declaration is not duplicated. Matching uses canonical percent-encoded
  file URIs; alternate URI aliases/symlink spellings are not unified.
* `references` can take its cursor word from an unopened eligible disk file
  and search all open buffers plus eligible disk files. Existing UTF-16 range
  generation and `includeDeclaration` filtering are reused. Closed files are
  read only—no workspace file edits are made.
* Closing a buffer restores its disk view for these two methods. A fifth open
  buffer still evicts one of the four unsaved overlays; its eligible disk copy
  can then be searched, but unsaved evicted text is not retained.
* Edits, new files and deletion on disk are observed on the next query, and
  since 2026-10-22 a client that supports `workspace/didChangeWatchedFiles`
  also gets diagnostics for a changed file without querying. There is still no
  background worker and no cancellation. Queries are synchronous and a large
  folder can be slow.
* Folder changes after initialization, multiple workspace roots, `rootPath`,
  remote/virtual filesystems and scanning dependencies outside the selected
  root are not implemented.

### Actual scan limits

`workspace_manifest` in `tools/sayanox_lsp.sa` walks the folder with the
Sayanox directory builtins (`read_dir`, `path_kind`, `path_size`,
`path_real`). The limits are:

* 128 regular `.sa` files; 256 KiB per file; a 2 MiB manifest;
* depth 16 below the selected root and at most 4,096 names per directory
  (the `read_dir` cap);
* no symlink traversal (`lstat`, so kind 3 is skipped); hidden entries and
  `node_modules`, `build`, `dist`, `target`, `vendor` are skipped; filenames
  containing CR/LF are skipped by `read_dir`.

Traversal delegates directory ordering to the runtime's `read_dir`; the first
128 eligible files in the resulting walk form the index. Beyond directory
collection limits, the subset can depend on filesystem enumeration order.
Do not rely on a stable cross-platform choice of files in an oversized tree.
The current Sayanox walk applies the 128-file and 2 MiB manifest caps to the
finished listing; these are index-size limits, not a total traversal-memory
or hostile-filesystem guarantee. The 128-file cap test pins the index bound.

Unreadable/oversized/skipped files and files beyond a cap simply do not
contribute. There is **no truncation/progress notification** yet. These filters are not a total
process-memory bound, hostile-filesystem sandbox, race-proof symlink defense
or stable cross-query snapshot: files can change while a query runs.

### Build and test boundary

The current build is `./sx target lsp`: the driver compiles
`tools/sayanox_lsp.sa` with the source-built native Sayanox compiler, with no
legacy C-emitter fallback. The folder index and binder are ordinary Sayanox.
The retired header and generated binder are historical implementation details,
not current build dependencies. Use the supported driver rather than a deleted
Makefile or old shell wrapper.

Both `test-lsp` and `test-lsp-robust` now require `test-lsp-workspace`.
The test client `tools/lsp_workspace_test.sa` is Sayanox too: it spawns the
server with the language's own `spawn`/`child_send`/`child_line`/`child_recv`/
`child_close` builtins and reads actual `Content-Length` frames with
handshakes (no timing sleeps or interpreter). It checks unopened/nested file
symbols, case-insensitive query, references with/without declarations, URI
encoding for spaces, more than four disk files, open overlay precedence and
no duplicates, close fallback, disk edit/delete refresh, first workspace
folder, invalid/nonlocal roots, symlink/hidden/oversized filtering and the
128-file cap. Existing protocol, Unicode and four-buffer probes remain.
Logs: [2026-10-16 workspace LSP](gate-logs/2026-10-16-lsp-workspace/).

### Remaining IDE gaps — still not IDE-complete

*Updated 2026-10-24: `hover`, `definition`, and `signatureHelp` now perform
static type inference and cross-file resolution across `use "..."` imports,
open overlays, and unopened indexed workspace `.sa` files (`./sx target test-lsp-types`,
`tools/lsp_types_test.sa`), including parameter types, cross-file call return
types, struct field hover/definition (`p.x`), and single-parameter generic
struct field substitution (`Box<num>.val -> num`).*

What remains open is stated plainly: the analyzer is still a line- and
brace-oriented scanner rather than the full `gen2` front end. Shadowing inside
nested `when`/`while` blocks of the same function body is not distinguished
from the body's own binding, multi-line call expressions are not parsed by
`signatureHelp`, code actions offer formatting only, and there is no
workspace-wide diagnostic push beyond watched-file notifications (up to 32 per
notification). Six open-buffer slots and the 128-file / 256 KiB folder cap
remain. These improvements do not establish IDE completeness.

## Semantic resolution, folder rename and file watching (2026-10-22)

Three gaps closed in one increment, all in `tools/sayanox_lsp.sa`, all checked
by `./sx target test-lsp-semantic` (required by `test-lsp` and `test-lsp-robust`).

**Scope.** Five helpers do the work: `brace_delta` reads one line's brace
balance the way the formatter does (quotes and `//` excluded), `fn_open_line`
finds the `make` whose body contains a line, `fn_close_line` finds where that
body ends, `sig_param` tells whether a signature declares a given parameter,
and `local_decl_line` finds the `hold`/`for`/parameter that binds a name
inside a body. `top_decl_line` is the other half: the first `make`, `struct`
or `hold` written at depth 0. Definition answers the local binder when there
is one and the top-level binder otherwise; references and rename pass the
body's line range to the scanner, which now also skips words inside string
literals and comments.

The fixture that pins it declares `total` three times (two function bodies and
the top level) and `count` twice, and puts both names inside a string and a
comment. The checks are exact: definition from inside the second body answers
*its* `hold`, not the first body's; a reference search on a parameter answers
exactly two locations; a reference search on the local `total` answers exactly
four, skipping the string, the comment, the other body and the global.

**Folder-wide rename.** `workspace_rename` walks the same bounded folder index
`workspace/symbol` and `references` use, and adds one `"uri":[edits]` entry per
indexed file the client does not have open. The gate renames a function
declared in an open buffer and used twice in a file that was never opened, and
requires both URIs and all four edits in the one `WorkspaceEdit`.

**File watching.** On `initialized`, when the client's capabilities mention
`didChangeWatchedFiles`, the server sends `client/registerCapability` for
`**/*.sa` (kind 7: create, change, delete). A client that does not offer
dynamic registration is sent nothing, and its session is byte-for-byte what it
was before. Each `workspace/didChangeWatchedFiles` notification refreshes the
folder index and publishes diagnostics per changed file: the file is re-read
from disk, a `type: 3` (deleted) or unreadable file publishes `[]` to clear
its diagnostics, and a file the client has open is skipped because `didChange`
already owns it. At most 32 changes are answered per notification, so a branch
checkout cannot make the server write an unbounded burst of frames. The
client's reply to the registration request — a body with an `id`, a `result`
and no `method` — is now ignored instead of answered with `-32600`.

The test client is `tools/lsp_semantic_test.sa`, Sayanox like the folder one,
driving real framed sessions through `spawn`/`child_send`/`child_line`/`child_recv`. Run
against the previous server binary it fails on its first check, which is how
the gate was confirmed to be discriminating rather than decorative.

For compiler-backed/incremental analysis work beyond these limits, see
[REMAINING_WORK](REMAINING_WORK.md). This server is not IDE-complete.

## Module Import Matrix (R05 Gap)

The LSP implementation (`tools/sayanox_lsp.sa`) currently supports:
- `initialize`, `didOpen`, `didChange`, `didClose`, `publishDiagnostics`,
  `diagnostic`, `documentSymbol`, `completion`, `hover`, `definition`,
  `references`, `formatting`, `rename`, `signatureHelp`, `codeAction`,
  `workspace/symbol`, `workspace/didChangeWatchedFiles`.

**Missing Module Import Matrix Documentation:**
- Explicit matrix for `module ... from` request support across different
  backends (C-output vs Native AOT) and IDE plugin reliability.
- Documentation preview for `docs/LSP.md` changes, published by
  `.github/workflows/docs.yml`.
- Verification that `tools/sayanox_lsp.sa` handles `module ... from` imports
  in the `workspace/symbol` and `references` queries (currently limited to
  six open buffers and 128-file folder index).

**CI/CD Integration:**
- The LSP module import matrix belongs to the acceptance chain
  (`./sx target test-lsp-module-matrix`), never to a deployment recipe.
- Documentation previews are published by `.github/workflows/docs.yml` on
  `pull_request` and on `main`; the deployment lives there because an armed
  `ci.yml` job forbids `node` and `curl` after `./sx ci-guard` runs. See [CI](CI.md).

See [REMAINING_WORK.md](REMAINING_WORK.md) for the R05 gap register and
[STATUS.md](STATUS.md) for the 2026-11-12 decimal negative controls update.

## References, workspace symbols and formatting (2026-10-13)

Three more methods, all answered from the buffers the server already keeps, so
nothing about the six-slot table or the framing loop changed.

### `textDocument/references`

`refs_for(w, text, uri, incl, first)` walks one document line by line, collects
whole-word occurrences of `w` (an identifier run compared with `string_eq`, so
`zz` does not match inside `fuzzy`), and turns each into a `Location`. The
columns go through the existing `utf16_span` helper twice — once for the byte
offset of the word and once for the offset just past its last byte — so a range
covers the whole word and stays correct on a line with accented Latin, Bengali
or emoji in front of it.

`incl` is `context.includeDeclaration`. When it is false, a line whose first
non-blank text is `make w`, `hold w` or `struct w` is skipped, which is the
difference between "find references" and "find references including the
definition" in an editor. Both spellings of the flag are recognised
(`"includeDeclaration":false` and `"includeDeclaration": false`).

The open-buffer part of the request scans all four slots: a helper cannot read the six-slot table
(a function cannot capture globals in this dialect), so the dispatch site calls
`refs_for` once per slot and concatenates. The comma rule lives in the helper —
`first` is the number of items the caller already has, and `len(res)` is exactly
that at each step — so the four scans join into one array without the caller
counting anything.

### `workspace/symbol`

`symbols(text, uri)` became `sym_scan(text, uri, query, first)` with the same
comma rule, and `symbols` now delegates to it with an empty query, so
`documentSymbol` answers byte-for-byte what it always did. `query` filters by
case-insensitive substring (the new `lower` helper is ASCII-only, which is all
a symbol name can be). The dispatch site scans the four slots the same way
references does.

Rename used to retain the old open-buffer limit (open documents only); it
spans the folder index since 2026-10-22, see below.
Signature help is narrower still: the declaration must be in the **same**
document and the call must enclose the cursor on the **same line** (a call
that spans lines, or a declaration in another open document, answers
`null`). The one code action is formatting; there are no quick-fixes for the
SX1001–SX1005 diagnostics yet.

Historical boundary, superseded for symbols/references by the 2026-10-16
folder snapshot below, and for rename and scope by the 2026-10-22 section at
the end: the original implementation searched open documents only, lexically.

### `textDocument/formatting`

`format_text(text)` is a port of `tools/sxfmt.sa`, rule for rule: rebuild the
indentation from brace depth at two spaces per level, strip leading and
trailing whitespace, keep a blank line blank, add a final newline, and count
braces only outside a quoted string (with `\\` escapes) and outside a `//`
comment. A line that starts with closing braces is indented at the depth those
braces return to. Tokens and comments are never rewritten.

`format_edit(text)` answers `[]` when `format_text` gives back the same text —
so a client leaves an already-formatted buffer alone — and otherwise one
`TextEdit` whose range is the whole document: `{0,0}` to one past the last
newline when the text ends with one, else to the UTF-16 width of the last line.
`newText` goes through the existing `json_esc`, so newlines, quotes and
backslashes are escaped.

The probe feeds it the same badly indented source that `./sx target test-sxfmt` feeds
the formatter program (`hold x = 1  ` with trailing spaces, a `}` and a `//`
inside a string literal, a nested block) and asserts the indentation, the
stripped trailing whitespace and the whole-buffer range, which is what makes
"the LSP formats like `sxfmt`" a checked claim rather than a comment.

## Bounded local workspace folder index (2026-10-16)

The built server now finds declarations and references in `.sa` files that
were **never opened**, including subdirectories and more than four disk files.
This is an on-demand filesystem snapshot index, not a persistent/incremental
symbol database. Each `workspace/symbol` or `textDocument/references` refreshes
the manifest and reads eligible disk files. No shell command or external
indexing service runs.

### Root, overlay and refresh behavior

* `initialize.params.rootUri` selects one local folder. If absent/null/empty,
  the first `workspaceFolders` URI is used. Only `file:///...` and
  `file://localhost/...` are accepted; percent escapes are decoded and the
  root is canonicalized with `realpath`. Invalid escapes, encoded NUL,
  nonexistent roots and nonlocal/HTTP roots give an empty disk index, without
  breaking later requests. No root means the prior open-buffer behavior.
* `workspace/symbol` merges the six open buffers with eligible disk symbols.
  An exactly matching open URI suppresses its disk copy, so unsaved text wins
  and a declaration is not duplicated. Matching uses canonical percent-encoded
  file URIs; alternate URI aliases/symlink spellings are not unified.
* `references` can take its cursor word from an unopened eligible disk file
  and search all open buffers plus eligible disk files. Existing UTF-16 range
  generation and `includeDeclaration` filtering are reused. Closed files are
  read only—no workspace file edits are made.
* Closing a buffer restores its disk view for these two methods. A fifth open
  buffer still evicts one of the four unsaved overlays; its eligible disk copy
  can then be searched, but unsaved evicted text is not retained.
* Edits, new files and deletion on disk are observed on the next query, and
  since 2026-10-22 a client that supports `workspace/didChangeWatchedFiles`
  also gets diagnostics for a changed file without querying. There is still no
  background worker and no cancellation. Queries are synchronous and a large
  folder can be slow.
* Folder changes after initialization, multiple workspace roots, `rootPath`,
  remote/virtual filesystems and scanning dependencies outside the selected
  root are not implemented.

### Actual scan limits

`workspace_manifest` in `tools/sayanox_lsp.sa` walks the folder with the
Sayanox directory builtins (`read_dir`, `path_kind`, `path_size`,
`path_real`). The limits are:

* 128 regular `.sa` files; 256 KiB per file; a 2 MiB manifest;
* depth 16 below the selected root and at most 4,096 names per directory
  (the `read_dir` cap);
* no symlink traversal (`lstat`, so kind 3 is skipped); hidden entries and
  `node_modules`, `build`, `dist`, `target`, `vendor` are skipped; filenames
  containing CR/LF are skipped by `read_dir`.

Traversal delegates directory ordering to the runtime's `read_dir`; the first
128 eligible files in the resulting walk form the index. Beyond directory
collection limits, the subset can depend on filesystem enumeration order.
Do not rely on a stable cross-platform choice of files in an oversized tree.
The current Sayanox walk applies the 128-file and 2 MiB manifest caps to the
finished listing; these are index-size limits, not a total traversal-memory
or hostile-filesystem guarantee. The 128-file cap test pins the index bound.

Unreadable/oversized/skipped files and files beyond a cap simply do not
contribute. There is **no truncation/progress notification** yet. These filters are not a total
process-memory bound, hostile-filesystem sandbox, race-proof symlink defense
or stable cross-query snapshot: files can change while a query runs.

### Build and test boundary

The current build is `./sx target lsp`: the driver compiles
`tools/sayanox_lsp.sa` with the source-built native Sayanox compiler, with no
legacy C-emitter fallback. The folder index and binder are ordinary Sayanox.
The retired header and generated binder are historical implementation details,
not current build dependencies. Use the supported driver rather than a deleted
Makefile or old shell wrapper.

Both `test-lsp` and `test-lsp-robust` now require `test-lsp-workspace`.
The test client `tools/lsp_workspace_test.sa` is Sayanox too: it spawns the
server with the language's own `spawn`/`child_send`/`child_line`/`child_recv`/
`child_close` builtins and reads actual `Content-Length` frames with
handshakes (no timing sleeps or interpreter). It checks unopened/nested file
symbols, case-insensitive query, references with/without declarations, URI
encoding for spaces, more than four disk files, open overlay precedence and
no duplicates, close fallback, disk edit/delete refresh, first workspace
folder, invalid/nonlocal roots, symlink/hidden/oversized filtering and the
128-file cap. Existing protocol, Unicode and four-buffer probes remain.
Logs: [2026-10-16 workspace LSP](gate-logs/2026-10-16-lsp-workspace/).

### Remaining IDE gaps — still not IDE-complete

*Updated 2026-10-24: `hover`, `definition`, and `signatureHelp` now perform
static type inference and cross-file resolution across `use "..."` imports,
open overlays, and unopened indexed workspace `.sa` files (`./sx target test-lsp-types`,
`tools/lsp_types_test.sa`), including parameter types, cross-file call return
types, struct field hover/definition (`p.x`), and single-parameter generic
struct field substitution (`Box<num>.val -> num`).*

What remains open is stated plainly: the analyzer is still a line- and
brace-oriented scanner rather than the full `gen2` front end. Shadowing inside
nested `when`/`while` blocks of the same function body is not distinguished
from the body's own binding, multi-line call expressions are not parsed by
`signatureHelp`, code actions offer formatting only, and there is no
workspace-wide diagnostic push beyond watched-file notifications (up to 32 per
notification). Six open-buffer slots and the 128-file / 256 KiB folder cap
remain. These improvements do not establish IDE completeness.

## Semantic resolution, folder rename and file watching (2026-10-22)

Three gaps closed in one increment, all in `tools/sayanox_lsp.sa`, all checked
by `./sx target test-lsp-semantic` (required by `test-lsp` and `test-lsp-robust`).

**Scope.** Five helpers do the work: `brace_delta` reads one line's brace
balance the way the formatter does (quotes and `//` excluded), `fn_open_line`
finds the `make` whose body contains a line, `fn_close_line` finds where that
body ends, `sig_param` tells whether a signature declares a given parameter,
and `local_decl_line` finds the `hold`/`for`/parameter that binds a name
inside a body. `top_decl_line` is the other half: the first `make`, `struct`
or `hold` written at depth 0. Definition answers the local binder when there
is one and the top-level binder otherwise; references and rename pass the
body's line range to the scanner, which now also skips words inside string
literals and comments.

The fixture that pins it declares `total` three times (two function bodies and
the top level) and `count` twice, and puts both names inside a string and a
comment. The checks are exact: definition from inside the second body answers
*its* `hold`, not the first body's; a reference search on a parameter answers
exactly two locations; a reference search on the local `total` answers exactly
four, skipping the string, the comment, the other body and the global.

**Folder-wide rename.** `workspace_rename` walks the same bounded folder index
`workspace/symbol` and `references` use, and adds one `"uri":[edits]` entry per
indexed file the client does not have open. The gate renames a function
declared in an open buffer and used twice in a file that was never opened, and
requires both URIs and all four edits in the one `WorkspaceEdit`.

**File watching.** On `initialized`, when the client's capabilities mention
`didChangeWatchedFiles`, the server sends `client/registerCapability` for
`**/*.sa` (kind 7: create, change, delete). A client that does not offer
dynamic registration is sent nothing, and its session is byte-for-byte what it
was before. Each `workspace/didChangeWatchedFiles` notification refreshes the
folder index and publishes diagnostics per changed file: the file is re-read
from disk, a `type: 3` (deleted) or unreadable file publishes `[]` to clear
its diagnostics, and a file the client has open is skipped because `didChange`
already owns it. At most 32 changes are answered per notification, so a branch
checkout cannot make the server write an unbounded burst of frames. The
client's reply to the registration request — a body with an `id`, a `result`
and no `method` — is now ignored instead of answered with `-32600`.

The test client is `tools/lsp_semantic_test.sa`, Sayanox like the folder one,
driving real framed sessions through `spawn`/`child_send`/`child_line`/`child_recv`. Run
against the previous server binary it fails on its first check, which is how
the gate was confirmed to be discriminating rather than decorative.

For compiler-backed/incremental analysis work beyond these limits, see
[REMAINING_WORK](REMAINING_WORK.md). This server is not IDE-complete.

## Module Import Matrix (R05 Gap)

The LSP implementation (`tools/sayanox_lsp.sa`) currently supports:
- `initialize`, `didOpen`, `didChange`, `didClose`, `publishDiagnostics`,
  `diagnostic`, `documentSymbol`, `completion`, `hover`, `definition`,
  `references`, `formatting`, `rename`, `signatureHelp`, `codeAction`,
  `workspace/symbol`, `workspace/didChangeWatchedFiles`.

**Missing Module Import Matrix Documentation:**
- Explicit matrix for `module ... from` request support across different
  backends (C-output vs Native AOT) and IDE plugin reliability.
- Documentation preview for `docs/LSP.md` changes, published by
  `.github/workflows/docs.yml`.
- Verification that `tools/sayanox_lsp.sa` handles `module ... from` imports
  in the `workspace/symbol` and `references` queries (currently limited to
  six open buffers and 128-file folder index).

**CI/CD Integration:**
- The LSP module import matrix belongs to the acceptance chain
  (`./sx target test-lsp-module-matrix`), never to a deployment recipe.
- Documentation previews are published by `.github/workflows/docs.yml` on
  `pull_request` and on `main`; the deployment lives there because an armed
  `ci.yml` job forbids `node` and `curl` after `./sx ci-guard` runs. See [CI](CI.md).

See [REMAINING_WORK.md](REMAINING_WORK.md) for the R05 gap register and
[STATUS.md](STATUS.md) for the 2026-11-12 decimal negative controls update.