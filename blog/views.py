from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)

from .forms import ArticleForm, CommentForm, SignUpForm
from .models import Article, Category

ARTICLES_PER_PAGE = 5


class ArticleListView(ListView):
    """Список опубликованных статей. Доступен всем, с пагинацией и фильтром по категории."""
    model = Article
    template_name = 'blog/article_list.html'
    context_object_name = 'articles'
    paginate_by = ARTICLES_PER_PAGE

    def get_queryset(self):
        qs = Article.objects.select_related('author', 'category')
        category_slug = self.request.GET.get('category')
        if category_slug:
            qs = qs.filter(category__slug=category_slug)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        context['current_category'] = self.request.GET.get('category', '')
        return context


class ArticleDetailView(DetailView):
    """Полный текст статьи + комментарии + форма добавления комментария."""
    model = Article
    template_name = 'blog/article_detail.html'
    context_object_name = 'article'

    def get_queryset(self):
        return Article.objects.select_related('author', 'category').prefetch_related('comments__author')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['comment_form'] = CommentForm()
        user = self.request.user
        context['user_has_liked'] = (
            user.is_authenticated and self.object.likes.filter(pk=user.pk).exists()
        )
        return context


class AuthorRequiredMixin(UserPassesTestMixin):
    """Разрешает доступ только автору статьи."""

    def test_func(self):
        article = self.get_object()
        return self.request.user == article.author

    def handle_no_permission(self):
        messages.error(self.request, 'Вы можете редактировать и удалять только свои статьи.')
        return redirect('article_detail', slug=self.get_object().slug)


class ArticleCreateView(LoginRequiredMixin, CreateView):
    model = Article
    form_class = ArticleForm
    template_name = 'blog/article_form.html'

    def form_valid(self, form):
        form.instance.author = self.request.user
        messages.success(self.request, 'Статья успешно опубликована.')
        return super().form_valid(form)


class ArticleUpdateView(LoginRequiredMixin, AuthorRequiredMixin, UpdateView):
    model = Article
    form_class = ArticleForm
    template_name = 'blog/article_form.html'

    def form_valid(self, form):
        messages.success(self.request, 'Статья успешно обновлена.')
        return super().form_valid(form)


class ArticleDeleteView(LoginRequiredMixin, AuthorRequiredMixin, DeleteView):
    model = Article
    template_name = 'blog/article_confirm_delete.html'
    success_url = reverse_lazy('article_list')

    def form_valid(self, form):
        messages.success(self.request, 'Статья удалена.')
        return super().form_valid(form)


@login_required
def add_comment(request, slug):
    article = get_object_or_404(Article, slug=slug)
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.article = article
            comment.author = request.user
            comment.save()
            messages.success(request, 'Комментарий добавлен.')
        else:
            messages.error(request, 'Не удалось добавить комментарий.')
    return redirect('article_detail', slug=article.slug)


@login_required
def toggle_like(request, slug):
    article = get_object_or_404(Article, slug=slug)
    user = request.user
    if article.likes.filter(pk=user.pk).exists():
        article.likes.remove(user)
    else:
        article.likes.add(user)
    return redirect('article_detail', slug=article.slug)


def signup(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Регистрация прошла успешно! Добро пожаловать.')
            return redirect('article_list')
    else:
        form = SignUpForm()
    return render(request, 'registration/signup.html', {'form': form})
