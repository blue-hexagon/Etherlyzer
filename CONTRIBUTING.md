# Contributing to EtherLyzer

Contributions to EtherLyzer are welcome, including bug fixes, documentation improvements, test cases and new
functionality.

## Getting started

EtherLyzer uses Python 3.12 or newer and Poetry for dependency management.

Fork the repository and clone your fork:

```console
git clone https://github.com/YOUR-USERNAME/EtherLyzer.git
cd EtherLyzer
git remote add upstream https://github.com/blue-hexagon/EtherLyzer.git
poetry install --with dev --without docs
poetry run pre-commit install
```

## Development workflow

Development takes place on short-lived branches. The `master`
branch is protected and receives changes through pull requests.

Create a development branch from the latest upstream changes:

```console
git fetch upstream
git switch -c feat/something-new upstream/master
```

Use a descriptive branch name, such as:

- `feat/mac-analysis`
- `fix/normalization`
- `docs/api-examples`
- `refactor/registry-loading`
- `chore/dependencies`

Keep pull requests focused on a single feature, fix or improvement.

## Code quality

Before submitting a pull request, run:

```console
poetry run pre-commit run --all-files
poetry run mypy src
poetry run pytest
```

Changes should:

- Follow the existing code style and architecture.
- Preserve supported Python version compatibility.
- Include type annotations where appropriate.
- Include tests for new functionality and bug fixes.
- Update documentation when public behaviour changes.

Prefer clear, maintainable implementations over unnecessary abstractions.

## Documentation

Documentation dependencies are maintained in a separate dependency group. Use the Python version specified in the
documentation CI workflow.

Install the documentation dependencies:

```console
poetry install --with docs
```

Build the documentation locally:

```console
poetry run sphinx -W --keep-going -b html docs/source docs/build/html
# or more simple if you have pwsh isntalled:
./dev.ps1 watch-sphinx
```

Documentation is particularly important for changes to public APIs, CLI commands, configuration and existing behaviour.

## Commits

Use concise, descriptive commit messages. Conventional Commit prefixes are preferred.

Examples:

- `feat(mac): add address classification`
- `fix(normalization): reject invalid internal characters`
- `test(extraction): cover mixed address formats`
- `docs(api): clarify normalization behaviour`
- `refactor(registry): simplify index construction`
- `ci: improve package validation`

## Submitting a pull request

Commit your changes and push your development branch:

```console
git push -u origin HEAD
```

Open a pull request targeting `master`.

If your branch needs to be synchronized with upstream:

```console
git fetch upstream
git rebase upstream/master
git push --force-with-lease
```

Pull requests are integrated using a rebase-based workflow.

Version bumps, release tags and package publication are managed by the project maintainer.

## Reporting issues

Use the repository's issue templates when reporting bugs or requesting functionality.

When including network-related data, use synthetic or sanitized examples. Do not disclose confidential network
information, credentials or production packet captures.

For security vulnerabilities, refer to [SECURITY.md](https://github.com/blue-hexagon/Etherlyzer?tab=security-ov-file#security-policy).

## License

Contributions are made under the project's [MIT License](https://github.com/blue-hexagon/Etherlyzer?tab=MIT-1-ov-file#).
