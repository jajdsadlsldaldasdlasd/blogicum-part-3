from django import forms

from .models import Comment, Post


class PostForm(forms.ModelForm):
    """Форма создания и редактирования публикации."""

    class Meta:
        """Поля публикации, доступные автору."""

        model = Post
        fields = (
            'title', 'text', 'pub_date', 'location', 'category',
            'is_published', 'image',
        )
        widgets = {
            'pub_date': forms.DateTimeInput(
                format='%Y-%m-%dT%H:%M:%S',
                attrs={'type': 'datetime-local', 'step': '1'},
            ),
        }


class CommentForm(forms.ModelForm):
    """Форма создания и редактирования комментария."""

    class Meta:
        """Текст комментария без автора и публикации."""

        model = Comment
        fields = ('text',)
