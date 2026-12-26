[![Python](https://img.shields.io/badge/Python-3.13-3776AB.svg?style=flat&logo=python&logoColor=ffd343)](https://docs.python.org/3.13/)
[![Node.js](https://img.shields.io/badge/Node.js-25+-339933?style=flat-square&logo=node.js&logoColor=white)](https://nodejs.org/)
[![CI](https://img.shields.io/github/actions/workflow/status/javidahmed64592/actions-template-python/ci.yml?branch=main&style=flat-square&label=CI&logo=github)](https://github.com/javidahmed64592/actions-template-python/actions/workflows/ci.yml)
[![Docs](https://img.shields.io/github/actions/workflow/status/javidahmed64592/actions-template-python/docs.yml?branch=main&style=flat-square&label=Docs&logo=github)](https://github.com/javidahmed64592/actions-template-python/actions/workflows/docs.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

# Actions - Template Python

This repository provides reusable Github Actions for use by repositories deriving from:

- `template-python`: https://github.com/javidahmed64592/template-python
- `python-template-server`: https://github.com/javidahmed64592/python-template-server

See `./github/workflows/` or the linked Github Pages for example usage of these actions in CI workflows.

## Security Exceptions

`python-security-check` runs Bandit on the code and pip-audit on the dependencies, and fails on anything that either finds.

### In the Code

When something that Bandit reports is fine, say so on the line itself, with the rule and the reason:

```python
import subprocess  # nosec B404 - runs git with fixed arguments, no shell
```

A `# nosec` without a rule or a reason fails, and so does one with a rule that doesn't exist, because Bandit would then ignore everything on the line.

Bandit checks the package's folder. If the code is somewhere else, set the action's `path` input.

### In a Dependency

When a vulnerability in a dependency doesn't affect your project and you can't update yet, ignore it for a while in your `pyproject.toml`:

```toml
[[tool.security-check.ignore]]
id = "CVE-2026-12345"
reason = "Why it doesn't affect this project, and when the fix is expected."
until = 2027-01-31
```

All three fields are required. After the `until` date the vulnerability counts again, so give the fix a little time to come out. The entry only affects CI: `uv run pip-audit` on your computer still reports the vulnerability.

## Rulesets

[rulesets/](rulesets/) has the rulesets that protect the `main` branches of these repositories. They only allow squashed pull requests with passing checks and resolved conversations.

| Ruleset | Workflow | Required jobs | Add it to |
| --- | --- | --- | --- |
| `CI - Python` | `ci.yml` | `python-validate`, `python-code-check`, `python-tests`, `python-security-check` | Every repository |
| `CI - NPM` | `ci.yml` | `npm-code-check`, `npm-tests` | Every repository |
| `Docs` | `docs.yml` | `build-docs`, `publish-docs` | Every repository |
| `Build` | `build.yml` | `build-frontend`, `build-wheel`, `verify-structure` | Repositories with that workflow |
| `Template Docker Rules` | `docker.yml` | `build-docker`, `prepare-release`, `publish-release` | Repositories with that workflow |

`CI - NPM` and `Docs` are the same as in [actions-template-rust](https://github.com/javidahmed64592/actions-template-rust), which has the rulesets for the Rust repositories.

Add them in **Settings > Rules > Rulesets > New ruleset > Import a ruleset**, or with the [GitHub CLI](https://cli.github.com/):

```sh
gh api repos/<owner>/<repository>/rulesets --input "rulesets/CI - Python.json"
```

**Only add a ruleset to a repository that has its workflow.** GitHub waits forever for a check that no job reports, which blocks every pull request.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
