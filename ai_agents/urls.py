from django.urls import path

from ai_agents.views import EntitySummaryRequestView


urlpatterns = [
    path('<str:entity_type>/<int:pk>/resumir/', EntitySummaryRequestView.as_view(), name='ai_entity_summary'),
]
