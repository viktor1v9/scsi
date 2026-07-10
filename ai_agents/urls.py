from django.urls import path

from ai_agents.views import (
    ChatSessionArchiveView,
    ChatSessionCreateView,
    ChatSessionRenameView,
    ChatView,
    EntitySummaryRequestView,
)


urlpatterns = [
    path('chat/', ChatView.as_view(), name='ai_chat'),
    path('chat/nova/', ChatSessionCreateView.as_view(), name='ai_chat_create'),
    path('chat/<int:session_id>/', ChatView.as_view(), name='ai_chat_session'),
    path('chat/<int:session_id>/renomear/', ChatSessionRenameView.as_view(), name='ai_chat_rename'),
    path('chat/<int:session_id>/arquivar/', ChatSessionArchiveView.as_view(), name='ai_chat_archive'),
    path('<str:entity_type>/<int:pk>/resumir/', EntitySummaryRequestView.as_view(), name='ai_entity_summary'),
]
