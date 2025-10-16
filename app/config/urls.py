from debug_toolbar.toolbar import debug_toolbar_urls
from django.conf import settings
from django.contrib import admin
from django.urls import include, path
from src.task.views import UserTaskListView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("users/", include("src.users.urls")),
    path("", UserTaskListView.as_view(), name="home"),
    path("team/", include("src.team.urls")),
    path("projects/", include("src.project.urls")),
    path("tasks/", include("src.task.urls")),
    path('api-auth/', include('rest_framework.urls')),
    path('api/v1/', include('src.api.v1.urls')),
]

if settings.DEBUG:
    urlpatterns += debug_toolbar_urls()
