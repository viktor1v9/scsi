from django.http import JsonResponse
from django.views.generic import TemplateView


class LandingView(TemplateView):
    template_name = 'core/landing.html'


class DashboardView(TemplateView):
    template_name = 'core/dashboard.html'


def health_check(request):
    return JsonResponse({'status': 'ok'})
