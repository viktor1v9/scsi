from django.urls import path

from proposals.views import ProposalCreateView, ProposalDetailView, ProposalListView, ProposalUpdateView

urlpatterns = [
    path('', ProposalListView.as_view(), name='proposal_list'),
    path('nova/', ProposalCreateView.as_view(), name='proposal_create'),
    path('<int:pk>/', ProposalDetailView.as_view(), name='proposal_detail'),
    path('<int:pk>/editar/', ProposalUpdateView.as_view(), name='proposal_update'),
]
