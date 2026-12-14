from django.contrib import admin

from .models import Category, Snippet


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "description")
    search_fields = ("name", "description")


@admin.register(Snippet)
class SnippetAdmin(admin.ModelAdmin):
    list_display = ("rank", "code", "title", "description")
    search_fields = ("rank", "title", "code", "description")
