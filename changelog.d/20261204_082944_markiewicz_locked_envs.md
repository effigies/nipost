### Removed

- Support for Python 3.12, following SPEC 0.

### Infrastructure

- Tests run in tox environments locked by `uv.lock`, configured in `pyproject.toml`;
  pre-release dependencies are tested weekly; style checks run through pre-commit;
  Dependabot updates dependencies quarterly.
