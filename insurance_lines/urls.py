from django.urls import path

from insurance_lines.views import (
    CoverageCreateView,
    CoverageDeleteView,
    CoverageDetailView,
    CoverageListView,
    CoverageUpdateView,
    InsuranceLineCreateView,
    InsuranceLineDeleteView,
    InsuranceLineDetailView,
    InsuranceLineListView,
    InsuranceLineUpdateView,
)

urlpatterns = [
    path('', InsuranceLineListView.as_view(), name='insurance_line_list'),
    path('novo/', InsuranceLineCreateView.as_view(), name='insurance_line_create'),
    path('<int:pk>/', InsuranceLineDetailView.as_view(), name='insurance_line_detail'),
    path('<int:pk>/editar/', InsuranceLineUpdateView.as_view(), name='insurance_line_update'),
    path('<int:pk>/excluir/', InsuranceLineDeleteView.as_view(), name='insurance_line_delete'),
    path('coberturas/', CoverageListView.as_view(), name='coverage_list'),
    path('coberturas/nova/', CoverageCreateView.as_view(), name='coverage_create'),
    path('coberturas/<int:pk>/', CoverageDetailView.as_view(), name='coverage_detail'),
    path('coberturas/<int:pk>/editar/', CoverageUpdateView.as_view(), name='coverage_update'),
    path('coberturas/<int:pk>/excluir/', CoverageDeleteView.as_view(), name='coverage_delete'),
]
