from django.urls import path

from claims.views import ClaimCreateView, ClaimDeleteView, ClaimDetailView, ClaimListView, ClaimUpdateView

urlpatterns = [
    path('', ClaimListView.as_view(), name='claim_list'),
    path('novo/', ClaimCreateView.as_view(), name='claim_create'),
    path('<int:pk>/', ClaimDetailView.as_view(), name='claim_detail'),
    path('<int:pk>/editar/', ClaimUpdateView.as_view(), name='claim_update'),
    path('<int:pk>/excluir/', ClaimDeleteView.as_view(), name='claim_delete'),
]
