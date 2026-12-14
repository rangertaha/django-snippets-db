# Usage

## Settings

Add the app and Django REST Framework to `INSTALLED_APPS`:

```python
INSTALLED_APPS = [
    # ...
    "rest_framework",
    "snippets",
]
```

## URLs

Include the app's URLs in your project's `urls.py`:

```python
from django.urls import include, path

urlpatterns = [
    # ...
    path("snippets/", include("snippets.urls")),
]
```

Then create the tables:

```bash
python manage.py migrate snippets
```

With the prefix above you get:

* `snippets/` paginated snippet list (10 per page), search by title with `?q=<text>`
* `snippets/<slug>` snippet detail
* `snippets/api/` browsable API root
* `snippets/api/snippets/` snippets API (list, create, retrieve, update, delete)
* `snippets/api/categories/` categories API

The list and detail views have the URL names `snippet-list` and
`snippet-detail`.

## Slugs

A snippet's slug is made from its title, and a category's from its name, the
first time it's saved without one. If the slug is already taken a number is
added (`list-files`, `list-files-2`, ...). A snippet without a title gets
`snippet`, `snippet-2` and so on. A slug you set yourself is kept.

## Templates

`snippets/snippet_list.html` and `snippets/snippet_detail.html` extend your
project's `base.html` and fill these blocks:

* `breadcrumb`
* `lsidebar`, with the categories and how many snippets each has
* `rsidebar` (left empty)
* `content`

They use Bootstrap 3 class names but don't load Bootstrap themselves; your
`base.html` decides the look. The search box is in
`snippets/snippets/search.html` and the page links are in
`snippets/pagination.html`. To change any of them, put a template with the
same path in your project's templates directory.

Both views add these to the template context:

* `categories`: every category, each with a `snippet_count`
* `form`: an unbound `SnippetForm`

The list view also adds `query`, the current search text.

## REST API

The API views don't set permission or pagination classes, so they follow your
project's `REST_FRAMEWORK` settings. Django REST Framework allows anyone to
write by default, so set a permission class if the site is public:

```python
REST_FRAMEWORK = {
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticatedOrReadOnly",
    ],
}
```

Create a snippet:

```bash
curl -X POST -H 'Content-Type: application/json' \
    -d '{"title": "List files", "code": "ls -la"}' \
    http://127.0.0.1:8000/snippets/api/snippets/
```

## Example project

The repository has an example project in `example/` that serves the app at the
site root:

```bash
git clone https://github.com/rangertaha/django-snippets-db.git
cd django-snippets-db
uv sync
uv run example/manage.py migrate
uv run example/manage.py runserver
```

Then open <http://127.0.0.1:8000/>, or <http://127.0.0.1:8000/admin/> after
`uv run example/manage.py createsuperuser`.
