from importlib.metadata import version

from django.contrib import admin
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

import snippets
from snippets.admin import CategoryAdmin, SnippetAdmin
from snippets.forms import SnippetForm
from snippets.models import Category, Snippet
from snippets.serializers import CategorySerializer, SnippetSerializer


class CategoryModelTests(TestCase):
    def test_str_returns_name(self):
        category = Category.objects.create(name="Linux")
        self.assertEqual(str(category), "Linux")

    def test_slug_is_autofilled_from_name_on_save(self):
        category = Category.objects.create(name="Version Control")
        self.assertEqual(category.slug, "version-control")

    def test_explicit_slug_is_preserved(self):
        category = Category.objects.create(name="Linux", slug="custom-slug")
        self.assertEqual(category.slug, "custom-slug")

    def test_str_without_name(self):
        self.assertEqual(str(Category.objects.create()), "")

    def test_duplicate_names_get_unique_slugs(self):
        Category.objects.create(name="Shell")
        self.assertEqual(Category.objects.create(name="Shell").slug, "shell-2")

    def test_default_count_is_zero(self):
        self.assertEqual(Category.objects.create(name="Empty").count, 0)

    def test_ordering_is_by_rank(self):
        low = Category.objects.create(name="Low", rank=1)
        high = Category.objects.create(name="High", rank=5)
        self.assertEqual(list(Category.objects.all()), [low, high])

    def test_verbose_name_plural(self):
        self.assertEqual(str(Category._meta.verbose_name_plural), "Categories")


class SnippetModelTests(TestCase):
    def test_str_returns_title(self):
        snippet = Snippet.objects.create(title="List files", code="ls -la")
        self.assertEqual(str(snippet), "List files")

    def test_str_without_title(self):
        self.assertEqual(str(Snippet.objects.create(code="ls")), "")

    def test_slug_is_autofilled_from_title_on_save(self):
        snippet = Snippet.objects.create(title="List All Files", code="ls -la")
        self.assertEqual(snippet.slug, "list-all-files")

    def test_duplicate_titles_get_unique_slugs(self):
        first = Snippet.objects.create(title="List files", code="ls")
        second = Snippet.objects.create(title="List files", code="ls -la")
        third = Snippet.objects.create(title="List files", code="ls -1")
        self.assertEqual(
            [first.slug, second.slug, third.slug],
            ["list-files", "list-files-2", "list-files-3"],
        )

    def test_untitled_snippets_get_unique_slugs(self):
        first = Snippet.objects.create(code="ls")
        second = Snippet.objects.create(code="pwd")
        self.assertEqual([first.slug, second.slug], ["snippet", "snippet-2"])

    def test_unique_slug_fits_max_length(self):
        title = "x" * 600
        Snippet.objects.create(title=title, code="a")
        snippet = Snippet.objects.create(title=title, code="b")
        assert snippet.slug is not None
        self.assertEqual(len(snippet.slug), 512)
        self.assertTrue(snippet.slug.endswith("-2"))

    def test_explicit_slug_is_preserved(self):
        snippet = Snippet.objects.create(title="List files", slug="ls", code="ls -la")
        self.assertEqual(snippet.slug, "ls")

    def test_ordering_is_by_rank(self):
        first = Snippet.objects.create(title="First", code="a", rank=1)
        second = Snippet.objects.create(title="Second", code="b", rank=2)
        self.assertEqual(list(Snippet.objects.all()), [first, second])

    def test_categories_relation(self):
        category = Category.objects.create(name="Shell")
        snippet = Snippet.objects.create(title="List files", code="ls -la")
        snippet.categories.add(category)
        self.assertIn(snippet, category.snippets.all())
        self.assertIn(category, snippet.categories.all())

    def test_self_relation_is_not_symmetrical(self):
        parent = Snippet.objects.create(title="Parent", code="p")
        child = Snippet.objects.create(title="Child", code="c")
        child.snippets.add(parent)
        # related_name='parent' is the reverse side and only exists because the
        # relation is non-symmetrical.
        self.assertIn(parent, child.snippets.all())
        self.assertIn(child, parent.parent.all())
        self.assertNotIn(child, parent.snippets.all())


class SnippetFormTests(TestCase):
    def test_valid_form(self):
        form = SnippetForm(
            data={"title": "List files", "code": "ls -la", "description": ""}
        )
        self.assertTrue(form.is_valid())

    def test_exposes_expected_fields(self):
        form = SnippetForm()
        self.assertEqual(
            list(form.fields), ["title", "code", "description", "categories"]
        )


class SerializerTests(TestCase):
    def test_snippet_serializer_fields_and_categories(self):
        category = Category.objects.create(name="Shell")
        snippet = Snippet.objects.create(
            title="List files", code="ls -la", rank=3, description="lists files"
        )
        snippet.categories.add(category)

        data = SnippetSerializer(snippet).data

        self.assertEqual(
            set(data),
            {
                "rank",
                "categories",
                "title",
                "code",
                "description",
                "created",
                "updated",
            },
        )
        # categories is a StringRelatedField -> str(Category) == name
        self.assertEqual(data["categories"], ["Shell"])
        self.assertEqual(data["title"], "List files")

    def test_category_serializer_fields(self):
        category = Category.objects.create(name="Shell", rank=2)
        data = CategorySerializer(category).data
        self.assertEqual(set(data), {"rank", "slug", "name", "description"})
        self.assertEqual(data["name"], "Shell")
        self.assertEqual(data["slug"], "shell")


class SnippetAPITests(APITestCase):
    def test_list_snippets(self):
        Snippet.objects.create(title="List files", code="ls -la")
        response = self.client.get("/api/snippets/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_create_snippet(self):
        response = self.client.post(
            "/api/snippets/",
            {"title": "Print working dir", "code": "pwd"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Snippet.objects.count(), 1)
        self.assertEqual(Snippet.objects.get().title, "Print working dir")

    def test_create_snippets_with_same_title(self):
        for code in ("ls", "ls -la"):
            response = self.client.post(
                "/api/snippets/", {"title": "List files", "code": code}, format="json"
            )
            self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Snippet.objects.count(), 2)

    def test_snippets_ordered_by_rank_descending(self):
        Snippet.objects.create(title="Low", code="a", rank=1)
        Snippet.objects.create(title="High", code="b", rank=9)
        response = self.client.get("/api/snippets/")
        ranks = [row["rank"] for row in response.data]
        self.assertEqual(ranks, [9, 1])

    def test_list_categories(self):
        Category.objects.create(name="Shell")
        response = self.client.get("/api/categories/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)


class SnippetViewTests(TestCase):
    def test_list_view_renders(self):
        Snippet.objects.create(title="List files", code="ls -la")
        response = self.client.get(reverse("snippet-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTemplateUsed(response, "snippets/snippet_list.html")
        self.assertIn("categories", response.context)
        self.assertIsInstance(response.context["form"], SnippetForm)

    def test_sidebar_counts_snippets_per_category(self):
        shell = Category.objects.create(name="Shell")
        Category.objects.create(name="Empty")
        for code in ("ls", "pwd"):
            Snippet.objects.create(title=code, code=code).categories.add(shell)

        for url in (
            reverse("snippet-list"),
            reverse("snippet-detail", args=["ls"]),
        ):
            response = self.client.get(url)
            counts = {c.name: c.snippet_count for c in response.context["categories"]}
            self.assertEqual(counts, {"Shell": 2, "Empty": 0})
            self.assertContains(response, '<span class="badge">2</span>&nbsp;Shell')

    def test_list_view_search_filters_by_title(self):
        match = Snippet.objects.create(title="List files", code="ls -la", rank=1)
        Snippet.objects.create(title="Print dir", code="pwd", rank=2)

        response = self.client.get(reverse("snippet-list"), {"q": "list"})

        self.assertEqual(list(response.context["object_list"]), [match])

    def test_list_view_search_finds_snippets_shown_in_list(self):
        # active defaults to False and the API can't set it, so search must
        # not hide what the unfiltered list shows.
        snippet = Snippet.objects.create(title="List files", code="ls -la")
        self.assertFalse(snippet.active)

        response = self.client.get(reverse("snippet-list"), {"q": "list"})

        self.assertEqual(list(response.context["object_list"]), [snippet])

    def test_list_view_without_query_returns_all(self):
        Snippet.objects.create(title="One", code="a")
        Snippet.objects.create(title="Two", code="b")
        response = self.client.get(reverse("snippet-list"))
        self.assertEqual(len(response.context["object_list"]), 2)

    def test_detail_view_renders(self):
        snippet = Snippet.objects.create(title="List files", code="ls -la")
        response = self.client.get(reverse("snippet-detail", args=[snippet.slug]))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTemplateUsed(response, "snippets/snippet_detail.html")
        self.assertEqual(response.context["object"], snippet)


class SnippetTimestampTests(TestCase):
    """Verify the timestamp semantics of Snippet.

    ``created`` uses ``auto_now_add=True`` (set once at insert) and
    ``updated`` uses ``auto_now=True`` (refreshed on every save).
    """

    def test_both_timestamps_set_on_create(self):
        snippet = Snippet.objects.create(title="List files", code="ls -la")
        self.assertIsNotNone(snippet.created)
        self.assertIsNotNone(snippet.updated)

    def test_created_is_set_only_at_creation(self):
        snippet = Snippet.objects.create(title="List files", code="ls -la")
        first_created = snippet.created
        snippet.title = "List files verbosely"
        snippet.save()
        snippet.refresh_from_db()
        self.assertEqual(snippet.created, first_created)

    def test_updated_is_refreshed_on_every_save(self):
        snippet = Snippet.objects.create(title="List files", code="ls -la")
        first_updated = snippet.updated
        snippet.title = "List files verbosely"
        snippet.save()
        snippet.refresh_from_db()
        self.assertGreater(snippet.updated, first_updated)


class AdminTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_superuser(
            username="admin", email="admin@example.com", password="secret"
        )
        self.client.force_login(self.user)

    def test_models_are_registered(self):
        self.assertIn(Snippet, admin.site._registry)
        self.assertIn(Category, admin.site._registry)
        self.assertIsInstance(admin.site._registry[Snippet], SnippetAdmin)
        self.assertIsInstance(admin.site._registry[Category], CategoryAdmin)

    def test_snippet_admin_config(self):
        self.assertEqual(
            SnippetAdmin.list_display, ("rank", "code", "title", "description")
        )

    def test_category_admin_config(self):
        self.assertEqual(CategoryAdmin.list_display, ("name", "description"))
        self.assertEqual(CategoryAdmin.search_fields, ("name", "description"))

    def test_snippet_changelist_renders(self):
        Snippet.objects.create(title="List files", code="ls -la")
        response = self.client.get(reverse("admin:snippets_snippet_changelist"))
        self.assertEqual(response.status_code, 200)

    def test_category_changelist_renders(self):
        Category.objects.create(name="Shell")
        response = self.client.get(reverse("admin:snippets_category_changelist"))
        self.assertEqual(response.status_code, 200)

    def test_category_changelist_search(self):
        Category.objects.create(name="Shell")
        Category.objects.create(name="Python")
        response = self.client.get(
            reverse("admin:snippets_category_changelist"), {"q": "shell"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["cl"].result_count, 1)


class SnippetAPIDetailTests(APITestCase):
    def setUp(self):
        self.snippet = Snippet.objects.create(title="List files", code="ls -la", rank=1)

    def test_retrieve_snippet(self):
        response = self.client.get(f"/api/snippets/{self.snippet.pk}/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["title"], "List files")

    def test_update_snippet(self):
        response = self.client.patch(
            f"/api/snippets/{self.snippet.pk}/",
            {"title": "List all files"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.snippet.refresh_from_db()
        self.assertEqual(self.snippet.title, "List all files")

    def test_delete_snippet(self):
        response = self.client.delete(f"/api/snippets/{self.snippet.pk}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Snippet.objects.count(), 0)

    def test_retrieve_category(self):
        category = Category.objects.create(name="Shell")
        response = self.client.get(f"/api/categories/{category.pk}/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], "Shell")

    def test_api_root_lists_endpoints(self):
        response = self.client.get("/api/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("snippets", response.data)
        self.assertIn("categories", response.data)


class SnippetViewEdgeTests(TestCase):
    def test_detail_view_unknown_slug_returns_404(self):
        response = self.client.get(reverse("snippet-detail", args=["no-such-snippet"]))
        self.assertEqual(response.status_code, 404)

    def test_list_view_is_paginated_by_ten(self):
        for i in range(12):
            Snippet.objects.create(title=f"Snippet {i}", code=f"cmd {i}")
        response = self.client.get(reverse("snippet-list"))
        self.assertEqual(len(response.context["object_list"]), 10)
        self.assertTrue(response.context["page_obj"].has_next())

    def test_list_view_renders_pagination_links(self):
        for i in range(12):
            Snippet.objects.create(title=f"Snippet {i}", code=f"cmd {i}")
        response = self.client.get(reverse("snippet-list"))
        self.assertTemplateUsed(response, "snippets/pagination.html")
        self.assertContains(response, 'href="?page=2"')

    def test_pagination_links_keep_search_query(self):
        for i in range(12):
            Snippet.objects.create(title=f"Snippet {i}", code=f"cmd {i}")
        Snippet.objects.create(title="Other", code="other")

        response = self.client.get(reverse("snippet-list"), {"q": "snippet"})
        self.assertContains(response, 'href="?q=snippet&amp;page=2"')
        self.assertContains(response, 'value="snippet"')

        response = self.client.get(
            reverse("snippet-list"), {"q": "snippet", "page": "2"}
        )
        self.assertEqual(len(response.context["object_list"]), 2)

    def test_list_view_second_page(self):
        for i in range(12):
            Snippet.objects.create(title=f"Snippet {i}", code=f"cmd {i}")
        response = self.client.get(reverse("snippet-list"), {"page": 2})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["object_list"]), 2)


def test_version_matches_package_metadata():
    assert snippets.__version__ == version("django-snippets-db")
