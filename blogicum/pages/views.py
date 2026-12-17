from django.shortcuts import render
from django.views.generic import TemplateView


class AboutView(TemplateView):
    """Показывает информацию о проекте."""

    template_name = 'pages/about.html'


class RulesView(TemplateView):
    """Показывает правила проекта."""

    template_name = 'pages/rules.html'


def csrf_failure(request, reason=''):
    """Сообщает об ошибке проверки CSRF."""
    return render(request, 'pages/403csrf.html', status=403)


def page_not_found(request, exception):
    """Показывает страницу для несуществующего адреса."""
    return render(request, 'pages/404.html', status=404)


def server_error(request):
    """Сообщает о внутренней ошибке сервера."""
    return render(request, 'pages/500.html', status=500)
