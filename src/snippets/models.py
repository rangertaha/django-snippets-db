from typing import Any

from django.db import models
from django.db.models.signals import pre_save
from django.dispatch import receiver
from django.template.defaultfilters import slugify
from django.utils.translation import gettext_lazy as _

ICONS = (
    ("fa-linux", "Linux"),
    ("fa-windows ", "Windows"),
    ("fa-apple", "Apple"),
    ("fa-firefox", "Firefox"),
    ("fa-chrome ", "Chrome"),
    ("fa-internet-explorer", "Internet Explorer"),
    ("fa-file", "Physical File"),
    ("fa-file-o", "Virtual File"),
    ("fa-folder", "Folder"),
    ("fa-folder-o", "Folder White"),
)


class Category(models.Model):
    rank = models.IntegerField(blank=True, null=True, default=0)
    slug = models.SlugField(max_length=32, unique=True, blank=True, null=True)
    name = models.CharField(max_length=32, blank=True, null=True)
    icon = models.CharField(max_length=32, choices=ICONS, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    count = models.IntegerField(default=0)

    # category =

    class Meta:
        ordering = ("rank",)
        verbose_name_plural = "Categories"

    def __str__(self) -> str:
        return self.name or ""


class Snippet(models.Model):
    order = models.IntegerField(blank=True, null=True, default=0)
    rank = models.IntegerField(blank=True, null=True, default=0)
    slug = models.SlugField(max_length=512, unique=True, blank=True, null=True)
    title = models.CharField(max_length=512, blank=True, null=True, db_index=True)
    usage = models.TextField(blank=True, null=True, unique=True)
    code = models.TextField(blank=True, null=True, unique=True)
    example = models.TextField(blank=True, null=True, unique=True)
    description = models.TextField(blank=True, null=True)

    snippets = models.ManyToManyField(
        "self", blank=True, symmetrical=False, related_name="parent"
    )
    categories = models.ManyToManyField(Category, blank=True, related_name="snippets")

    # Metadata
    created = models.DateTimeField(_("Created"), auto_now=False, auto_now_add=True)
    updated = models.DateTimeField(_("Updated"), auto_now=True, auto_now_add=False)
    active = models.BooleanField(_("Active"), default=False)

    class Meta:
        ordering = ("rank",)

    def __str__(self) -> str:
        return self.title or ""


def unique_slug(instance: Snippet | Category, value: str | None) -> str:
    """Slugify ``value``, adding -2, -3, ... until no other row uses it."""
    max_length = instance._meta.get_field("slug").max_length or 50
    base = slugify(value or "")[:max_length] or instance._meta.model_name or "item"
    others = type(instance)._default_manager.exclude(pk=instance.pk)
    slug, n = base, 2
    while others.filter(slug=slug).exists():
        suffix = f"-{n}"
        slug = base[: max_length - len(suffix)].rstrip("-") + suffix
        n += 1
    return slug


@receiver(pre_save, sender=Snippet)
def pre_snippet(sender: type[Snippet], **kwargs: Any) -> None:
    snippet = kwargs["instance"]
    if not snippet.slug:
        snippet.slug = unique_slug(snippet, snippet.title)


@receiver(pre_save, sender=Category)
def slugify_category_name(sender: type[Category], **kwargs: Any) -> None:
    category = kwargs["instance"]
    if not category.slug:
        category.slug = unique_slug(category, category.name)
