from django.urls import path
from . import views

app_name = "files"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("upload/", views.upload_file, name="upload"),
    path("share/<int:file_id>/", views.share_file, name="share"),
    path("download/<int:file_id>/", views.download_file, name="download_file"),
    path("shared/<uuid:token>/", views.access_shared_file, name="shared_file"),
]
