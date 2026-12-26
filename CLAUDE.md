# Actions - Template Python

Shared GitHub Actions for repositories made from [template-python](https://github.com/javidahmed64592/template-python) and [python-template-server](https://github.com/javidahmed64592/python-template-server).
They use these actions at `@main`, so **a merge here changes CI in all of them straight away.**

## Layout

Each action is a composite action in `actions/<group>/<name>/action.yml`:

- `setup/` - Install Python, Node.js and dependencies, and check whether a frontend or tests exist
- `ci/` - Checks, tests and security scans for Python and npm
- `build/` - Build the frontend and wheel, and check the wheel's contents
- `docker/` - Start and check the containers, and prepare releases
- `docs/` - Build and publish Sphinx documentation

`rulesets/` has a file for each ruleset, to import on GitHub. The README says which repository needs which.

`.github/workflows/` runs the `setup`, `ci` and `docs` actions on this repository. **The `build` and `docker` actions aren't tested here,** so try changes to them in another repository by pointing its workflow at your branch.

## What the Actions Expect

- The Python package is named after the repository, in lowercase with underscores. `setup-uv-python` sets this as `PACKAGE_NAME`, so it has to run before the build actions.
- The frontend is in `<repository>-frontend/`. If that folder exists, its jobs run. It needs the `type-check`, `lint`, `format`, `test:coverage` and `build` scripts, and has to build to `out/`.
- `lint` and `format` only check. The fixing versions are `lint:fix` and `format:fix`.
- `npm-code-check` also runs `npm audit`, and fails on high or critical vulnerabilities. Set its `audit-level` input to change that.
- `python-security-check` fails on anything that Bandit or pip-audit finds. The README shows how a project declares its exceptions: `# nosec B404 - reason` on the line for Bandit, and `[[tool.security-check.ignore]]` in `pyproject.toml` for pip-audit.
- `scan.py` and `audit.py` next to that action do the work, and `tests/` tests them. They run with the project's own Python and Bandit, so only use the standard library and Bandit in them.
- The version matches in `pyproject.toml`, `uv.lock` and the frontend's `package.json`.
- The `ci-*` commands come from template-python, through the project's `dev` extra.
- Projects that need extra Docker Compose files set `COMPOSE_FILE` for the whole job.

## Conventions

- **Job names are the interface between the workflows and the rulesets.** Every repository uses the same ones. Renaming one blocks every pull request until the rulesets change too.
- Rulesets on GitHub don't update from the files here. Change both.
- Keep inputs optional with a default, so that existing workflows carry on working.
- Use `shell: bash` on every `run` step, and end each with a short `✅` message.
- Name actions after what they do, and fill in `name` and `description`.
