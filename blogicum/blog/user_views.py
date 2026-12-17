from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.forms import ModelForm
from django.shortcuts import get_object_or_404, redirect, render

from .models import Post
from .views import POSTS_PER_PAGE, posts_with_details, visible_posts


class ProfileForm(ModelForm):
    """Форма редактирования данных своего профиля."""

    class Meta:
        model = get_user_model()
        fields = ('first_name', 'last_name', 'username', 'email')


def profile(request, username):
    """Показывает профиль и публикации, доступные посетителю.

    Args:
        request: Запрос к странице профиля.
        username: Имя пользователя из адреса страницы.

    Returns:
        Страница профиля со списком публикаций.
    """
    profile_user = get_object_or_404(get_user_model(), username=username)
    author_posts = Post.objects.filter(author=profile_user)
    if request.user == profile_user:
        posts = posts_with_details(author_posts)
    else:
        posts = visible_posts(author_posts)
    page_obj = Paginator(posts, POSTS_PER_PAGE).get_page(
        request.GET.get('page')
    )
    return render(
        request,
        'blog/profile.html',
        {'profile': profile_user, 'page_obj': page_obj},
    )


@login_required
def edit_profile(request):
    """Показывает форму профиля или сохраняет изменения владельца.

    Args:
        request: Запрос авторизованного владельца профиля.

    Returns:
        Форма профиля или перенаправление после сохранения.
    """
    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            user = form.save()
            return redirect('blog:profile', username=user.username)
    else:
        form = ProfileForm(instance=request.user)
    return render(request, 'blog/user.html', {'form': form})
