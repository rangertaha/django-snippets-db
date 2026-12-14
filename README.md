# django-snippets-db

[![CI](https://github.com/rangertaha/django-snippets-db/actions/workflows/ci.yml/badge.svg)](https://github.com/rangertaha/django-snippets-db/actions/workflows/ci.yml)
[![Coverage](https://img.shields.io/endpoint?url=https://rangertaha.github.io/django-snippets-db/coverage.json)](https://github.com/rangertaha/django-snippets-db/actions/workflows/pages.yml)
[![PyPI](https://img.shields.io/pypi/v/django-snippets-db)](https://pypi.org/project/django-snippets-db/)
[![Python](https://img.shields.io/pypi/pyversions/django-snippets-db)](https://pypi.org/project/django-snippets-db/)
[![Docs](https://img.shields.io/badge/docs-github%20pages-blue)](https://rangertaha.github.io/django-snippets-db/)
[![License](https://img.shields.io/github/license/rangertaha/django-snippets-db)](https://github.com/rangertaha/django-snippets-db/blob/master/LICENSE)

A reusable Django app for storing and searching code snippets.

* `Snippet` and `Category` models, with slugs made from the title or name
* Paginated snippet list with title search (`?q=...`) and a detail page
* REST API for snippets and categories, built on Django REST Framework
* Admin pages for both models

## Requirements

* Python 3.12+
* [Django](https://www.djangoproject.com/) 5.2
* [Django REST Framework](https://www.django-rest-framework.org/) 3.18+

## Installation

```bash
pip install django-snippets-db
```

## Usage

Add the app and Django REST Framework to `INSTALLED_APPS` in `settings.py`:

```python
INSTALLED_APPS = [
    # ...
    "rest_framework",
    "snippets",
]
```

Include the URLs in your project's `urls.py`:

```python
from django.urls import include, path

urlpatterns = [
    # ...
    path("snippets/", include("snippets.urls")),
]
```

Create the tables:

```bash
python manage.py migrate snippets
```

That gives you:

* `snippets/` snippet list, search with `?q=<title>`
* `snippets/<slug>` snippet detail
* `snippets/api/snippets/` snippets API
* `snippets/api/categories/` categories API

Add a snippet through the API:

```bash
curl -X POST -H 'Content-Type: application/json' \
    -d '{"title": "List files", "code": "ls -la"}' \
    http://127.0.0.1:8000/snippets/api/snippets/
```

## Configuration

The list and detail templates extend your project's `base.html` and fill the
`breadcrumb`, `lsidebar`, `rsidebar` and `content` blocks. Override
`snippets/snippet_list.html`, `snippets/snippet_detail.html`,
`snippets/snippets/search.html` or `snippets/pagination.html` in your project
to change them.

The API follows your `REST_FRAMEWORK` settings. Django REST Framework lets
anyone write by default, so set a permission class on a public site:

```python
REST_FRAMEWORK = {
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticatedOrReadOnly",
    ],
}
```

## Docs

Full docs, including the API reference, are at
<https://rangertaha.github.io/django-snippets-db/>.

## Development

You need [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/rangertaha/django-snippets-db.git
cd django-snippets-db
uv sync --dev --extra docs

uv run pytest
uv run ruff check .
uv run ruff format --check .
uv run mypy
uv run sphinx-build -W -b html docs docs/_build/html
```

Try the example project at <http://127.0.0.1:8000/>:

```bash
uv run example/manage.py migrate
uv run example/manage.py runserver
```

See [CHANGELOG.md](https://github.com/rangertaha/django-snippets-db/blob/master/CHANGELOG.md) for release history. Licensed under the
[MIT license](https://github.com/rangertaha/django-snippets-db/blob/master/LICENSE).
