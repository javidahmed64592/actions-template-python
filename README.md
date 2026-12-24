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

## Ignoring a Vulnerability

`python-security-check` fails when a dependency has a known vulnerability. When one doesn't affect your project and you can't update yet, ignore it for a while in your `pyproject.toml`:

```toml
[[tool.security-check.ignore]]
id = "CVE-2026-12345"
reason = "Why it doesn't affect this project, and when the fix is expected."
until = 2027-01-31
```

All three fields are required. After the `until` date the vulnerability counts again, so give the fix a little time to come out. The entry only affects CI: `uv run pip-audit` on your computer still reports the vulnerability.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
