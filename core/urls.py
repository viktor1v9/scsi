"""
URL configuration for core project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import include, path

from core.views import LandingView, health_check

urlpatterns = [
    path('', LandingView.as_view(), name='landing'),
    path('dashboard/', include('dashboard.urls')),
    path('accounts/', include('accounts.urls')),
    path('clientes/', include('clients.urls')),
    path('seguradoras/', include('insurers.urls')),
    path('ramos/', include('insurance_lines.urls')),
    path('propostas/', include('proposals.urls')),
    path('apolices/', include('policies.urls')),
    path('sinistros/', include('claims.urls')),
    path('attachments/', include('attachments.urls')),
    path('crm/', include('crm.urls')),
    path('comissoes/', include('commissions.urls')),
    path('relatorios/', include('reports.urls')),
    path('ia/', include('ai_agents.urls')),
    path('notificacoes/', include('notifications.urls')),
    path('celery-panel/', include('dj_celery_panel.urls')),
    path('health/', health_check, name='health'),
    path('admin/', admin.site.urls),
]
