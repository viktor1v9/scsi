from django.urls import path

from commissions.views import (
    AgentCreateView,
    AgentDeleteView,
    AgentDetailView,
    AgentListView,
    AgentUpdateView,
    CommissionCreateView,
    CommissionDetailView,
    CommissionListView,
    CommissionUpdateView,
    ProducerCreateView,
    ProducerDeleteView,
    ProducerDetailView,
    ProducerListView,
    ProducerUpdateView,
)

urlpatterns = [
    path('agentes/', AgentListView.as_view(), name='agent_list'),
    path('agentes/novo/', AgentCreateView.as_view(), name='agent_create'),
    path('agentes/<int:pk>/', AgentDetailView.as_view(), name='agent_detail'),
    path('agentes/<int:pk>/editar/', AgentUpdateView.as_view(), name='agent_update'),
    path('agentes/<int:pk>/excluir/', AgentDeleteView.as_view(), name='agent_delete'),
    path('produtores/', ProducerListView.as_view(), name='producer_list'),
    path('produtores/novo/', ProducerCreateView.as_view(), name='producer_create'),
    path('produtores/<int:pk>/', ProducerDetailView.as_view(), name='producer_detail'),
    path('produtores/<int:pk>/editar/', ProducerUpdateView.as_view(), name='producer_update'),
    path('produtores/<int:pk>/excluir/', ProducerDeleteView.as_view(), name='producer_delete'),
    path('', CommissionListView.as_view(), name='commission_list'),
    path('nova/', CommissionCreateView.as_view(), name='commission_create'),
    path('<int:pk>/', CommissionDetailView.as_view(), name='commission_detail'),
    path('<int:pk>/editar/', CommissionUpdateView.as_view(), name='commission_update'),
]
