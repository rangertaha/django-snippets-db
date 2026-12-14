from typing import Any

from django.db.models import Count, QuerySet
from django.views.generic import DetailView, ListView
from rest_framework import viewsets

from .forms import SnippetForm
from .models import Category, Snippet
from .serializers import CategorySerializer, SnippetSerializer


class SnippetViewDetail(DetailView):
    model = Snippet

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        context["categories"] = Category.objects.annotate(
            snippet_count=Count("snippets")
        )
        context["form"] = SnippetForm()
        return context


class SnippetViewList(ListView):
    model = Snippet
    paginate_by = 10

    def get_queryset(self) -> QuerySet[Snippet]:
        queryset = super().get_queryset()
        query = self.request.GET.get("q")
        if query:
            queryset = queryset.filter(title__icontains=query)
        return queryset

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        context["categories"] = Category.objects.annotate(
            snippet_count=Count("snippets")
        )
        context["form"] = SnippetForm()
        context["query"] = self.request.GET.get("q", "")
        return context


class CategoryViewDetail(DetailView):
    model = Category


class CategoryViewList(ListView):
    model = Category


class SnippetAPIViewSet(viewsets.ModelViewSet):
    """API endpoint for listing, creating, updating and deleting snippets."""

    queryset = Snippet.objects.all().order_by("-rank")
    serializer_class = SnippetSerializer


class CategoryAPIViewSet(viewsets.ModelViewSet):
    """API endpoint for listing, creating, updating and deleting categories."""

    queryset = Category.objects.all()
    serializer_class = CategorySerializer
