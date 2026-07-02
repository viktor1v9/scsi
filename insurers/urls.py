from django.urls import path

from insurers.views import (
    InsurerCreateView,
    InsurerDeleteView,
    InsurerDetailView,
    InsurerListView,
    InsurerUpdateView,
)

urlpatterns = [
    path('', InsurerListView.as_view(), name='insurer_list'),
    path('novo/', InsurerCreateView.as_view(), name='insurer_create'),
    path('<int:pk>/', InsurerDetailView.as_view(), name='insurer_detail'),
    path('<int:pk>/editar/', InsurerUpdateView.as_view(), name='insurer_update'),
    path('<int:pk>/excluir/', InsurerDeleteView.as_view(), name='insurer_delete'),
]
