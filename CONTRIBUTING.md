# Contributing

Thank you for your interest in the Drug Concentration Calculator! This project is maintained by Stefanie Strasser ([@steffiAI](https://github.com/steffiAI)).

## Report a bug or request a feature

Open an [issue](https://github.com/steffiAI/drug-dosage-calculator/issues). Please describe what you did, what you expected and what happened, and add your operating system and app version (shown under **About**).

## Tell us you use it

If your lab uses the calculator, please fill in the short [**We use this in our lab**](https://github.com/steffiAI/drug-dosage-calculator/issues/new?template=we-use-this.yml) form. It helps to keep the tool maintained.

## Contribute code

1. Fork the repository and create a branch from `main`.
2. Set up the environment with [uv](https://docs.astral.sh/uv/): `uv sync`
3. Make your change. Calculation logic belongs in `src/calculators.py`, which has no GUI dependencies.
4. Add or update tests in `tests/` and run them: `uv run pytest`
5. Open a pull request that explains what you changed and why.

All tests run automatically on Windows, macOS and Linux for every pull request.

## Support

Questions are answered through GitHub issues, usually within a week. The maintainer decides which changes are merged and keeps a record of releases in [CHANGELOG.md](CHANGELOG.md).

## License

By contributing, you agree that your contributions are licensed under the [MIT License](LICENSE).
