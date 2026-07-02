from django.urls import path

from policies.views import (
    EndorsementCreateView,
    EndorsementDeleteView,
    EndorsementDetailView,
    EndorsementListView,
    EndorsementUpdateView,
    GeneratePolicyFromProposalView,
    PolicyDetailView,
    PolicyListView,
    RenewalCreateView,
    RenewalListView,
    RenewalUpdateView,
)

urlpatterns = [
    path('', PolicyListView.as_view(), name='policy_list'),
    path('endossos/', EndorsementListView.as_view(), name='endorsement_list'),
    path('endossos/novo/', EndorsementCreateView.as_view(), name='endorsement_create'),
    path('endossos/<int:pk>/', EndorsementDetailView.as_view(), name='endorsement_detail'),
    path('endossos/<int:pk>/editar/', EndorsementUpdateView.as_view(), name='endorsement_update'),
    path('endossos/<int:pk>/excluir/', EndorsementDeleteView.as_view(), name='endorsement_delete'),
    path('renovacoes/', RenewalListView.as_view(), name='renewal_list'),
    path('renovacoes/nova/', RenewalCreateView.as_view(), name='renewal_create'),
    path('renovacoes/<int:pk>/editar/', RenewalUpdateView.as_view(), name='renewal_update'),
    path('<int:pk>/', PolicyDetailView.as_view(), name='policy_detail'),
    path('gerar-de-proposta/<int:pk>/', GeneratePolicyFromProposalView.as_view(), name='policy_generate_from_proposal'),
]
