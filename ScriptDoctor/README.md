# ScriptDoctor

Catch broken configs before starting your server. A lightweight, local-first command-line checker for FiveM and mixed-language projects.

## Quick start

Requires Python 3.10+. Node.js is optional for JavaScript syntax checks.

```sh
python -m pip install .
scriptdoctor /path/to/project
scriptdoctor /path/to/project --json
```

Or run directly with `python -m scriptdoctor.cli .`.

## Features

- JSON parsing and Python syntax checks
- JavaScript syntax checks when Node.js is installed
- FiveM manifest checks for common declarations and missing literal single-file references
- JSON diagnostics for CI integrations; nonzero exit code on errors
- No network calls or execution of scanned project code

## Limitations

Early release: manifest checks are heuristic, not a Lua parser. Table declarations, dependency resolution, wildcard expansion and Lua syntax are not validated. JavaScript checks depend on Node's module configuration. Warnings do not fail CI. The package is not yet published to PyPI.

## Contributing

Report reproducible bugs, propose checks, or submit a pull request with tests. Never include private server credentials in examples.

Run tests: `python -m unittest discover -s tests -v`.

## License

MIT. See LICENSE.
