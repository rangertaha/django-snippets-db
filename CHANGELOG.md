# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

Entries for 2016 were reconstructed from git history after the fact.

## [Unreleased]

## [0.2.0] - 2026-12-13

### Changed

- The bundled templates no longer override the `navbar` block, so the
  project's `base.html` decides the navbar. The Systems and Applications
  sidebars and the add-snippet modal were removed from them, and
  `django-bootstrap3` is no longer needed.
- Searching the snippet list (`?q=`) now matches every snippet the list shows,
  not only snippets with `active` set.
- Raised the minimum versions to Django 5.2.20 and Django REST Framework
  3.18.3.

### Added

- `snippets/pagination.html` ships with the app. Page links keep the search
  query, and the search box shows it.
- The list and detail views annotate each category with `snippet_count`,
  shown in the sidebar.
- Docs site (Sphinx, Furo) with a usage guide and API reference.
- pytest test suite with an 80% coverage gate, pip-audit, CodeQL and
  Dependabot.

### Fixed

- The list and detail views raised `TemplateSyntaxError` or
  `TemplateDoesNotExist` outside the example project, because the templates
  loaded `bootstrap3` and included files that only existed in `example/`.
- A second snippet or category with the same title or name raised
  `IntegrityError` (a 500 from the API). Slugs now get a numeric suffix, and
  untitled snippets no longer all get the slug `none`.
- `str()` on a snippet without a title or a category without a name raised
  `TypeError`.
- The category counts in the sidebar were always 0.

### Removed

- The `example` extra.

## [0.1.0] - 2026-12-13
### Added

- `pyproject.toml` packaging (hatchling, PEP 621 metadata) with the version
  read dynamically from `snippets/__init__.py`.
- Initial database migration (`0001_initial`) for the `Snippet` and
  `Category` models.
- Test suite (41 tests) covering models (including the created/updated
  timestamp behavior), forms, serializers, the REST API, the list/detail
  views, and the admin.
- GitHub Actions CI workflow running the test suite, Ruff, and mypy on
  Python 3.12, 3.13, and 3.14.
- GitHub Actions publish workflow releasing to PyPI via Trusted Publishing
  (OIDC) when a GitHub release is published.
- Ruff (lint + format) and mypy configuration, plus a `dev` dependency
  group with coverage, Ruff, and mypy.
- This changelog and a full README (what/install/usage/configuration/
  development).

### Changed

- Target Python raised to >=3.12 (tested on 3.12–3.14).
- Django pinned to the 5.2 LTS series (`>=5.2,<5.3`); Django REST Framework
  raised to `>=3.17`.
- Package source moved to a `src/` layout (`src/snippets/`); the installed
  import path (`snippets`) is unchanged.
- Code modernized for Django 5.2: `django.conf.urls.url` replaced with
  `path()`/`re_path()`, `ugettext_lazy` with `gettext_lazy`,
  `__unicode__` with `__str__`, and modules reformatted/linted with Ruff.

### Fixed

- `Snippet.created` and `Snippet.updated` had swapped semantics
  (`created` used `auto_now=True`, `updated` used `auto_now_add=True`).
  `created` now uses `auto_now_add=True` (set once at insert) and
  `updated` uses `auto_now=True` (refreshed on every save), with a
  migration (`0002_fix_snippet_timestamps`) and tests updated to assert
  the correct behavior.

### Removed

- Legacy `setup.py`, `MANIFEST.in`, and `requirements.txt` (superseded by
  `pyproject.toml`).

## [0.0.1] - 2016-05-30

Initial development version; never published to PyPI.

### Added

- `snippets` reusable Django app with `Snippet` and `Category` models:
  rank-based ordering, slug auto-generation via `pre_save` signals,
  category relations, and non-symmetrical snippet-to-snippet relations.
- Django admin registration for snippets and categories with list displays
  and search.
- Snippet list view with title search (`?q=`), pagination, and a
  slug-based detail view, styled with Bootstrap 3 templates.
- REST API built on Django REST Framework: router-based
  `/api/snippets/` and `/api/categories/` endpoints with serializers.
- Example Django project (`example/`) demonstrating installation, base
  templates, and navigation.
- MIT license.

### Removed

- Early `Subscriber` model and file-database leftovers (`fsdb` templates,
  file-type/extension choices) were dropped during initial development as
  the app was refocused on code snippets.

[Unreleased]: https://github.com/rangertaha/django-snippets-db/compare/v0.2.0...HEAD
[0.2.0]: https://github.com/rangertaha/django-snippets-db/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/rangertaha/django-snippets-db/releases/tag/v0.1.0
[0.0.1]: https://github.com/rangertaha/django-snippets-db/commits/4796e48
