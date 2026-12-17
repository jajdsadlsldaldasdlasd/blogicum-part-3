from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import CommentForm, PostForm
from .models import Category, Comment, Post

POSTS_PER_PAGE = 10


def posts_with_details(queryset=None):
    """Добавляет к публикациям связанные данные и число комментариев."""
    if queryset is None:
        queryset = Post.objects.all()
    return (
        queryset.select_related('author', 'category', 'location')
        .annotate(comment_count=Count('comments'))
        .order_by('-pub_date', '-pk')
    )


def visible_posts(queryset=None):
    """Возвращает опубликованные записи из открытых категорий."""
    return posts_with_details(queryset).filter(_public_post())


def _public_post():
    """Описывает условия, при которых запись видна всем."""
    return Q(
        is_published=True,
        pub_date__lte=timezone.now(),
        category__is_published=True,
    )


def _post_for_reader(request, post_id):
    """Находит публичную запись или собственную запись читателя."""
    queryset = Post.objects.select_related('author', 'category', 'location')
    allowed = _public_post()
    if request.user.is_authenticated:
        allowed |= Q(author=request.user)
    return get_object_or_404(queryset.filter(allowed), pk=post_id)


def _page(request, posts):
    """Возвращает выбранную страницу списка публикаций."""
    return Paginator(posts, POSTS_PER_PAGE).get_page(request.GET.get('page'))


def index(request):
    """Показывает ленту опубликованных записей."""
    return render(request, 'blog/index.html', {
        'page_obj': _page(request, visible_posts()),
    })


def category_posts(request, category_slug):
    """Показывает публикации открытой категории."""
    category = get_object_or_404(
        Category, slug=category_slug, is_published=True
    )
    return render(request, 'blog/category.html', {
        'category': category,
        'page_obj': _page(request, visible_posts().filter(category=category)),
    })


def _render_post(request, post, form):
    """Показывает публикацию вместе с комментариями и формой."""
    return render(request, 'blog/detail.html', {
        'post': post,
        'comments': post.comments.select_related('author'),
        'form': form,
    })


def post_detail(request, post_id):
    """Показывает запись, если она доступна этому читателю."""
    post = _post_for_reader(request, post_id)
    return _render_post(request, post, CommentForm())


@login_required
def create_post(request):
    """Создаёт публикацию текущего пользователя."""
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            return redirect('blog:profile', username=request.user.username)
    else:
        form = PostForm()
    return render(request, 'blog/create.html', {'form': form})


@login_required
def edit_post(request, post_id):
    """Позволяет автору изменить публикацию."""
    post = _post_for_reader(request, post_id)
    if post.author != request.user:
        return redirect('blog:post_detail', post_id=post_id)
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            form.save()
            return redirect('blog:post_detail', post_id=post_id)
    else:
        form = PostForm(instance=post)
    return render(request, 'blog/create.html', {'form': form})


@login_required
def delete_post(request, post_id):
    """Удаляет собственную публикацию после подтверждения."""
    post = _post_for_reader(request, post_id)
    if post.author != request.user:
        return redirect('blog:post_detail', post_id=post_id)
    if request.method == 'POST':
        post.delete()
        return redirect('blog:profile', username=request.user.username)
    return render(request, 'blog/create.html', {
        'form': PostForm(instance=post),
    })


@login_required
@require_POST
def add_comment(request, post_id):
    """Добавляет комментарий к доступной записи."""
    post = _post_for_reader(request, post_id)
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.author = request.user
        comment.save()
        return redirect('blog:post_detail', post_id=post_id)
    return _render_post(request, post, form)


def _comment_for_reader(request, post_id, comment_id):
    """Находит комментарий именно к указанной доступной записи."""
    post = _post_for_reader(request, post_id)
    return get_object_or_404(Comment, pk=comment_id, post=post)


@login_required
def edit_comment(request, post_id, comment_id):
    """Позволяет автору изменить текст своего комментария."""
    comment = _comment_for_reader(request, post_id, comment_id)
    if comment.author_id != request.user.pk:
        return HttpResponseForbidden()
    if request.method == 'POST':
        form = CommentForm(request.POST, instance=comment)
        if form.is_valid():
            form.save()
            return redirect('blog:post_detail', post_id=post_id)
    else:
        form = CommentForm(instance=comment)
    return render(request, 'blog/comment.html', {
        'comment': comment,
        'form': form,
    })


@login_required
def delete_comment(request, post_id, comment_id):
    """Удаляет собственный комментарий после подтверждения."""
    comment = _comment_for_reader(request, post_id, comment_id)
    if comment.author_id != request.user.pk:
        return HttpResponseForbidden()
    if request.method == 'POST':
        comment.delete()
        return redirect('blog:post_detail', post_id=post_id)
    return render(request, 'blog/comment.html', {'comment': comment})
