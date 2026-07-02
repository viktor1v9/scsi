from django.urls import path

from attachments.views import AttachmentDownloadView, AttachmentUploadView

urlpatterns = [
    path('<uuid:pk>/download/', AttachmentDownloadView.as_view(), name='attachment_download'),
    path('<str:entity_type>/<int:object_id>/upload/', AttachmentUploadView.as_view(), name='attachment_upload'),
]
