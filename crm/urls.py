from django.urls import path

from crm.views import (
    DealCreateView,
    DealDeleteView,
    DealDetailView,
    DealKanbanView,
    DealListView,
    DealMoveView,
    DealUpdateView,
    PipelineCreateView,
    PipelineDeleteView,
    PipelineListView,
    PipelineStageCreateView,
    PipelineStageDeleteView,
    PipelineStageListView,
    PipelineStageUpdateView,
    PipelineUpdateView,
)

urlpatterns = [
    path('', DealListView.as_view(), name='deal_list'),
    path('kanban/', DealKanbanView.as_view(), name='deal_kanban'),
    path('novo/', DealCreateView.as_view(), name='deal_create'),
    path('<int:pk>/', DealDetailView.as_view(), name='deal_detail'),
    path('<int:pk>/editar/', DealUpdateView.as_view(), name='deal_update'),
    path('<int:pk>/excluir/', DealDeleteView.as_view(), name='deal_delete'),
    path('<int:pk>/mover/', DealMoveView.as_view(), name='deal_move'),
    path('pipelines/', PipelineListView.as_view(), name='pipeline_list'),
    path('pipelines/novo/', PipelineCreateView.as_view(), name='pipeline_create'),
    path('pipelines/<int:pk>/editar/', PipelineUpdateView.as_view(), name='pipeline_update'),
    path('pipelines/<int:pk>/excluir/', PipelineDeleteView.as_view(), name='pipeline_delete'),
    path('etapas/', PipelineStageListView.as_view(), name='pipeline_stage_list'),
    path('etapas/nova/', PipelineStageCreateView.as_view(), name='pipeline_stage_create'),
    path('etapas/<int:pk>/editar/', PipelineStageUpdateView.as_view(), name='pipeline_stage_update'),
    path('etapas/<int:pk>/excluir/', PipelineStageDeleteView.as_view(), name='pipeline_stage_delete'),
]
