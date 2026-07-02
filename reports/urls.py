from django.urls import path

from reports.views import ReportDownloadView, ReportListView


urlpatterns = [
    path('', ReportListView.as_view(), name='report_list'),
    path('<int:pk>/download/', ReportDownloadView.as_view(), name='report_download'),
]
