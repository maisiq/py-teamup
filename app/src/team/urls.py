from django.urls import path

from . import views

app_name = "team"

urlpatterns = [
    path("", views.TeamListView.as_view(), name="list"),
    path("create/", views.TeamCreateView.as_view(), name="create"),
    path("<int:pk>/", views.TeamDetailView.as_view(), name="detail"),
    path("<int:pk>/edit", views.TeamUpdateView.as_view(), name="update"),
]
