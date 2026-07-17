# Contributing to WhatsApp-Chat-Exporter

Thanks for taking the time to contribute! 🎉

## Ways to contribute

- ⭐ Star the repo and share it with someone whose WhatsApp history they
  want to archive.
- 🐛 Open an issue for bugs, parser failures (paste the problematic line
  with names redacted), or feature requests.
- 🌐 Translate the README or improve the WhatsApp locale parsing.
- 🔧 Pick an issue labelled `good first issue`.

## Development setup

```bash
git clone https://github.com/nuekkis/WhatsApp-Chat-Exporter.git
cd WhatsApp-Chat-Exporter
python -m venv .venv
source .venv/bin/activate      # Windows: . .venv\Scripts\activate
pip install -e ".[test,pdf]"
pytest
```

## Code style

- Format with [`black`](https://github.com/psf/black).
- Lint with [`ruff`](https://github.com/astral-sh/ruff).
- Public functions must have docstrings (Google style).
- Keep the public API stable. Breaking changes belong to a major bump.

Before pushing:

```bash
ruff check .
black .
pytest
```

## Pull requests

- Branch from `main`, name it `feature/<short>` or `fix/<short>`.
- Use [Conventional Commits](https://www.conventionalcommits.org/):
  `feat:`, `fix:`, `docs:`, `refactor:`, `test:`.
- Include tests for bug fixes and new features.
- Reference the issue the PR closes (`Closes #42`).

## Tests

Tests live in `tests/` and use `pytest`. Synthetic WhatsApp exports are
generated from fixtures inside `tests/conftest.py`.

```bash
pytest --cov=wa_exporter --cov-report=term-missing
```

## Code of conduct

Be kind. Assume good intent. We follow the
[GitHub community guidelines](https://docs.github.com/en/site-policy/github-terms/github-community-guidelines).
