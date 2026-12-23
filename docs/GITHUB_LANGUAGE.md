# GitHub language recognition

For the full plan, the prepared samples and grammar, the exact `languages.yml`
snippet, the upstream PR checklist and the draft PR text, see
**[`LINGUIST.md`](LINGUIST.md)**. This page is the short version.

## Current state

Checked **2026-12-12**: the published repository's languages API returned
`{}` and upstream GitHub Linguist still has neither a `Sayanox` language entry
nor an exact `.sa` extension mapping. This remote-head result predates the
active R07 worktree. The worktree now includes three explicit Python support
sources; if merged before Sayanox is registered, Python is expected to appear
in the repository language totals. A project-local `.gitattributes` cannot
create a new Linguist language, so `*.sa linguist-language=Sayanox` stays inert
until an upstream entry lands.

| Current R07 support file | Scope |
| --- | --- |
| `selfhost/stdlib_store_sql_oracle.py` | test-only SQLite oracle for the bounded SQL subset |
| `selfhost/stdlib_toml_oracle.py` | test-only `tomllib` oracle and canonical-writer expectation generator (Python 3.11+) |
| `tools/sxnet_socket_relay.py` | runtime AF_INET socket helper for the public API on Linux x86-64 (Python 3.9+) |

These are documented support exceptions, not replacements for the Sayanox
compiler or library implementation. The all-sayanox inventory permits only
these exact three paths; any additional foreign-language source is refused.

**Historical retirement:** the last foreign-language implementation sources
from the 2026-11-13 checkpoint were:

| Retired file | Replacement |
| --- | --- |
| `tools/docsite.mjs` (JavaScript, 354 lines) | `tools/docsite.sa` + `tools/sxdoc_lib.sa` |
| `selfhost/stdlib_library_pack_oracle.py` (Python, 832 lines) | frozen `.want` oracles, computed outside Sayanox before retirement |

At the historical 2026-11 checkpoint, GitHub's language API had reported
exactly one language — `JavaScript`, 12,741 bytes — because the Sayanox source
was invisible to Linguist and the docsite generator was the only detectable
file. The later R07 worktree changes the current source census as listed above;
if merged before Sayanox is registered, Python will be credited for those three
support files. The repository still will not mislabel `.sa` as Python, C, Rust
or SAS to fill the Sayanox bar.

`./sx target all-sayanox` walks *every* tracked path rather than globbing
`*.c *.h *.sh *.sa`, classifies it against a suffix table covering JavaScript,
TypeScript, Python, Ruby, Perl, PHP, Lua, shell, C/C++, Go, Rust, JVM and .NET
languages, and allows only the exact three R07 support paths in the table above;
any additional foreign-language source is refused. The old glob is exactly why
the retired 2026-11 files went unnoticed: they were never in its field of view.

## What this repository has done

- Added a root `.gitattributes` that marks `.sa` as `linguist-detectable` and
  pre-declares `linguist-language=Sayanox`. Both are inert until Linguist learns
  the language; neither mislabels anything today.
- Marked generated artifacts as `linguist-generated`. Generated-C rules remain
  as guards for future artifacts, but no generated or hand-written C is tracked.
  Hand-written READMEs beside generated chunks stay visible. The generated-
  attribute census below is checked against `git check-attr` by `test-doc-claims`
  using a prospective temporary index containing the pending worktree snapshot;
  rerun it against the final index before submission:

  | Generated class | Paths in the prospective tracked snapshot |
  | --- | ---: |
  | `.log` | 310 |
  | `.b64` | 157 |
  | `selfhost/compiler_min_gz/*.b64` | 156 |
  | `.elf` | 102 |
  | `/sx` | 1 |
  | **Total** | **570** |

  The other `.b64` file is `selfhost/modules/compiler_text.sa.gz.b64`, a package
  fixture, not a second bootstrap bundle.
- Added `samples/Sayanox/` with six sample programs in the layout Linguist
  expects, verified by compiling and running them on seed-min, gen2 and
  native AOT.
- Added `grammars/sayanox.tmLanguage.json`, a `source.sayanox` TextMate grammar
  validated with a real TextMate tokenizer against the samples and against
  14,000 lines of the self-hosted compiler.

## Repository presentation

Separately from the language bar, the repository's own presentation is in the
tree and needs no upstream change:

- [`assets/sayanox-banner.png`](../assets/sayanox-banner.png) (1280x640) is the
  social-preview card: mark, wordmark and tagline on the navy ground. Set it in
  the repository's *Settings → General → Social preview*; GitHub does not read
  it from the working tree, so uploading it is a manual step.
- [`assets/sayanox-logo-256.png`](../assets/sayanox-logo-256.png) is the mark the
  README header embeds, and [`assets/favicon.svg`](../assets/favicon.svg) is the
  same geometry for a browser tab.
- [`assets/README.md`](../assets/README.md) has the palette, the exact geometry
  and the usage notes for every file in the set.

## What is still required for a real fix

1. Add Sayanox to [`github-linguist/linguist`'s language registry](https://github.com/github-linguist/linguist/blob/main/lib/linguist/languages.yml),
   with `.sa` as its extension and a stable TextMate scope such as
   `source.sayanox`. The exact snippet is in [`LINGUIST.md`](LINGUIST.md#3-the-exact-languagesyml-snippet).
2. Publish the TextMate grammar as its own public repository, because Linguist
   vendors grammars as git submodules with `script/add-grammar <repo url>`.
3. Add real-world samples and a `.sa` disambiguation heuristic — about 24,000
   indexed `.sa` files on GitHub are assembly or BASIC, so claiming the
   extension without one would misclassify them.
4. Have the upstream change reviewed and merged, then allow GitHub to refresh
   the repository's language statistics.
5. Once the language exists upstream, the `*.sa linguist-language=Sayanox` line
   already in `.gitattributes` keeps detection pinned.

This repository can prepare and test its syntax description, but only the
Linguist project can register a new key for GitHub.com. Its contribution policy
also requires sufficient widespread public GitHub usage and says very new or
hobby languages will not be accepted. Measured on 2026-10-09, every search that
actually identifies Sayanox source resolves to this one repository, so an
upstream request is not eligible yet and **no pull request has been opened**.
[`LINGUIST.md`](LINGUIST.md#4-the-blocking-problem-in-the-wild-usage) has the
queries, the numbers and what would change them.

Nothing here claims that GitHub's language bar already shows Sayanox.

References:

- [`LINGUIST.md`](LINGUIST.md) — the full plan, checklist and draft PR text
- [Linguist overrides](https://github.com/github-linguist/linguist/blob/main/docs/overrides.md)
- [Linguist language registry](https://github.com/github-linguist/linguist/blob/main/lib/linguist/languages.yml)
- [Linguist contribution guide](https://github.com/github-linguist/linguist/blob/main/CONTRIBUTING.md#adding-a-language)

## Verification boundary

The empty `{}` result was checked through the GitHub API on 2026-12-12. Local
`.sa` growth does not satisfy Linguist's independent-adoption requirement; see
[R11](REMAINING_WORK.md) and the dated census in [LINGUIST](LINGUIST.md).
