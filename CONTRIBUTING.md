# Contributing

This file is for whoever changes this template. The
[README](README.md) is for whoever stamps a project out of it.

## Getting set up

- **Python 3.13 or newer.**
- **[uv](https://docs.astral.sh/uv/)**. Not installed by default — one-time
  setup:

  ```sh
  curl -LsSf https://astral.sh/uv/install.sh | sh
  ```

  Confirm it worked with `uv --version`. `uv sync` then creates `.venv`
  and installs everything pinned in `uv.lock`.

- **[bun](https://bun.sh)** for the tooling that isn't Python —
  commitlint, Biome, markdownlint, and the
  [lefthook](https://lefthook.dev) that runs the git hooks. There's a
  `package.json`, but nothing here is JavaScript; it exists only so those
  tools resolve and stay pinned.
- **[Vale](https://vale.sh)** needs nothing installed: `scripts/vale.sh` runs
  it under docker from a
  [container image](https://github.com/alrayyes/vale) that carries both style
  packages. `docker/vale/Dockerfile` is the one place the image is pinned, and
  Dependabot bumps it there.

  `ltex-cli-plus` needs nothing installed: the hook runs its pinned image with
  docker. The pre-push hook checks only the Markdown in your push, and all of
  it when `.ltex.json`, `scripts/lint-mechanics.sh` or the image pin in
  `docker/ltex/Dockerfile` changed. CI, and `bun run lint:mechanics` by hand,
  check every document.

- **[gitleaks](https://github.com/gitleaks/gitleaks)** needs nothing installed:
  the pre-commit and pre-push hooks scan for secrets with its pinned image, the
  one CI runs, under docker. A hit is a leaked credential: rotate it first.

Two commands install the linters and the git hooks:

```sh
uv sync
bun install
```

An uninstalled hook silently does nothing, which is worse than not having
one, so `bun install`'s `prepare` script runs `lefthook install` for you.
You find out at the pipeline otherwise, not at the commit.

## Everyday commands

Every one of these is what a hook or CI runs — see `lefthook.yml` and
`.github/workflows/*.yml` for exactly which.

```sh
uv run pytest
uv run pytest --cov=scaffold_python_cli --cov-report=term-missing
uv run ruff check          # the linter
uv run ruff check --fix    # its fixer
uv run ruff format         # the formatter; add --check for the check-only form
uv run vulture             # functions and names nothing uses, report only

bun run format:check       # biome format, add --write to fix
bun run lint:md
bun run lint:prose         # vale
bun run lint:mechanics     # ltex-cli-plus, every document
./scripts/test-lint-mechanics.sh  # the mechanics script's cases, fake ltex
```

## How it fits together

`src/scaffold_python_cli/` holds everything importable —
`cli.py` is the [Typer](https://typer.tiangolo.com) app and its one
example command, `__init__.py` exposes it. No `src/scaffold_python_cli/commands/`
tree: that shape earns its keep the day a second command needs its own
file, not on day one of a template nobody's used yet. Tests live in
`tests/test_cli.py`, driven through `typer.testing.CliRunner` — Typer's
wrapper over Click's own test runner, invoking the command in-process
rather than shelling out.

## Dead code

ruff finds unused imports and variables, not a function nothing calls.
[vulture](https://github.com/jendrikseipp/vulture) does. It runs in CI only,
over `src` and never `tests`, so code only a test calls still shows up. A
finding never fails the build. A broken run does. Its settings are under
`[tool.vulture]` in `pyproject.toml`. There is no whitelist yet. To keep quiet
about false findings, write one and add it to `paths`. Entries match by name, so
one `init` entry hides every unused `init`, and ruff needs `B018` and `F821`
ignored for the file:

```sh
uv run vulture src --make-whitelist > vulture_whitelist.py
```

vulture still reads `ignore_decorators` from `pyproject.toml` here.

## Commit messages

[Conventional Commits](https://www.conventionalcommits.org/):
`type(scope): description`, types `feat`/`fix`/`docs`/`style`/`refactor`/
`perf`/`test`/`build`/`ci`/`chore`/`revert`. Subject under 50 characters,
lowercase, no trailing full stop. commitlint enforces the shape at
commit-msg and again in CI; the length and case rules are tighter than
what it checks, so hold to them anyway.

## Branching, review, and release

Every change goes through a pull request — nothing is pushed straight to
`main`, including the bootstrapping that built this repo. GitHub's branch
protection needs a paid plan this account doesn't have, so nothing enforces
that mechanically here; it's discipline, not a gate.

The pull request **title** has to be a valid Conventional Commit too —
`pr-title.yml` checks it. commitlint only ever reads commit objects, and a
squash merge defaults its commit message to the pull request title, so this
is the only check standing between a badly titled pull request and a bad
message on `main`.

Dependabot's pull requests merge themselves. It titles a bump of a transitive
development dependency `fix:`, which would cut a release, so
`scripts/squash-subject.py` reads `uv.lock` and merges such a bump as `chore:`,
and a development bump that changes a shipped package as `fix:`.
`pyinstaller` and `pyinstaller-hooks-contrib` count as shipped, because their
code is inside the binary.

The binary is built from the runtime dependencies plus the `binary` dependency
group, because `pyinstaller` picks up whatever else is installed.
`scripts/check-binary.sh` fails the build if a development tool gets in.

Once a pull request's checks are green, squash-merge it and delete the
branch. [release-please](https://github.com/googleapis/release-please)
reads the Conventional Commits on `main` and keeps a release pull request
open with the next version and changelog entry, read from `pyproject.toml`;
merging that one tags the release. Nobody picks a version by hand.
