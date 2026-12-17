# CI/CD

Four workflows live in `.github/workflows/`. Three of them protect the
bootstrap and one publishes documentation.

| Workflow | Trigger | Job(s) | Purpose |
| --- | --- | --- | --- |
| `ci.yml` | push/PR to `main` | `migrated-gates`, `full-acceptance-blocker` | Fast migrated gates, then the complete original acceptance chain |
| `full-bootstrap.yml` | weekly cron, manual | `full-bootstrap` | Clean checkout, native reconstruction, full acceptance |
| `release.yml` | `v*` tag, manual | `release` | Acceptance, evidence, package, publish |
| `docs.yml` | docs changes, manual | `docs-site` | Render `docs/` and publish a Vercel preview |

## The entry pin is the first gate, on purpose

Every job starts with:

```sh
sha256sum -c bootstrap/sx.sha256
./sx ci-guard
./sx verify-entry
```

`bootstrap/sx.sha256` pins the reviewed entry (`sx`) and every source that
feeds it. `verify-entry` then rebuilds `tools/sxbuild.sa` with the pinned
native anchor and compares the result byte for byte with `sx`.

The two checks fail closed in different ways:

* A changed source that was never re-pinned fails `sha256sum -c` with a single
  `FAILED` line.
* A re-pinned source whose checked-in `sx` was not rebuilt fails
  `verify-entry` with `sx does not match current Sayanox driver sources`.

**Rule for changing driver sources.** If you edit any file in the
`bootstrap/sx.sha256` manifest - including `tools/sxbuild.sa` - you must either
revert the edit or do all three of:

```sh
./sx tool sxbuild /tmp/sx.review     # rebuild the entry from the sources
cmp /tmp/sx.review sx                # review what changed, byte for byte
# then install the reviewed binary over sx and re-pin both sx and the source
```

Nothing in CI rewrites `sx` or the manifest for you. An unreviewed source edit
that skips this step is exactly what broke `main` on 2026-11-12: the driver was
modified, the entry and its pin were not, and both jobs died at the first step.

## The CI guard forbids unreviewed host runtimes

`./sx ci-guard` installs failing shims for `make`, `python`, `python3`, `node`,
`ruby`, `perl`, `curl` and `wget` into `$RUNNER_TEMP/sayanox-ci-guard/bin` and
prepends that directory to `GITHUB_PATH`. Every later step of that job inherits
them, so an invocation fails immediately and leaves evidence that
`ci-guard-check` reports - even when the failing gate is masked by `if: always()`.

The three R07 Python files are a narrow, audited exception, not a general
permission for Python. The full-acceptance workflow runs the TOML oracle gate
(`test-stdlib-r07-stage5`) and the real socket gate
(`test-stdlib-r07-sockets`) **before** arming the job-wide Python shims. The
socket gate is normally included in `test-stdlib-next`; the workflow sets
`SAYANOX_SKIP_R07_SOCKETS=1` only for its later guarded `./sx ci` invocation,
because the standalone focused gate has already passed in that same job. Local
`./sx ci` and `test-stdlib-next` run sockets by default. The TOML oracle uses
Python 3.11+; the socket relay uses Python 3.9+ on its Linux profile. The
`all-sayanox` audit separately refuses any fourth Python support path.

Consequences:

* After the focused R07 steps, no armed job may call `python`, `python3`, `node`,
  `npx`, a shell recipe or a host network client. That is why documentation
  deployment is **not** part of `ci.yml`.
* Guarded HTTP acceptance does not disable or replace the outer shims. Its
  curl-backed runtimes prepend a harness-private Sayanox IPv4 loopback client
  and fetch from an ephemeral-port Sayanox server; any fall through to the
  inherited poisoned `curl`/`wget` still records evidence and fails
  `ci-guard-check`. No external HTTP service is used.
* `actions/checkout` and `gh` are leaf host boundaries; guards arm after checkout
  and after the two explicit R07 Python-dependent steps in the full job.

## Documentation previews (`docs.yml`)

`tools/docsite.sa` renders `docs/*.md` into a static site. It is Sayanox, built
by the same compiler as everything else, so rendering needs no host runtime:

```sh
./sx tool docsite          # build the renderer with the Sayanox toolchain
./tools/docsite docs site  # every docs/*.md -> site/
```

The Markdown engine lives in `tools/sxdoc_lib.sa` and is checked against frozen
helper/Markdown oracles (`selfhost/docsite_helpers.want`,
`selfhost/docsite_markdown.want`) produced by the retired Node renderer before
it was deleted. `./sx target test-docsite` runs those fixtures on gen2, seed-min
and native_aot, rebuilds the real site, and requires an indexed nonempty page
for every current guide (**52 current documents** at the current R07 checkpoint), its
stylesheet and generator credit, plus a byte-identical second index render. It
does not rerun the retired Node renderer against the growing site.

`docs.yml` renders that site and publishes it with the Vercel CLI. It skips the
deploy - without failing the workflow - when the token is absent, so a fork or a
fresh clone never turns the pipeline red. The Vercel CLI is an external
publishing boundary, not tracked source: it is the one host tool left in this
workflow, and it never runs inside a `ci-guard`-armed acceptance job.

To enable real deployments, configure the repository:

| Kind | Name | Value |
| --- | --- | --- |
| Secret | `VERCEL_TOKEN` | A Vercel token with deploy rights |
| Variable (optional) | `VERCEL_ORG_ID` | Team/user id, pins the target account |
| Variable (optional) | `VERCEL_PROJECT_ID` | Existing project id, avoids creating one |

Without `VERCEL_ORG_ID`/`VERCEL_PROJECT_ID` the CLI creates (or reuses) a
project named after the deployed directory and prints its preview URL, which the
workflow comments on the pull request.

A token is optional too. If you would rather let Vercel build on push, connect
this repository to a project in the Vercel dashboard and set:

| Setting | Value |
| --- | --- |
| Framework preset | `Other` |
| Build command | `./sx tool docsite && ./tools/docsite docs site` |
| Output directory | `site` |
| Install command | *(empty)* |

Both routes produce the same site; `docs.yml` simply skips its own deploy when
`VERCEL_TOKEN` is absent, so the two never fight over one project.

`.vercel/` and `site/` are ignored by git; the site is a build artifact.

## Permissions

`ci.yml`, `full-bootstrap.yml` and `docs.yml` request `contents: read`.
Only `release.yml` asks for `contents: write`, because publishing a release
writes to this repository. A documentation preview never needs write access to
anything but the pull request it comments on, which is scoped separately in
`docs.yml`.
