from django.urls import path
from .views import DashboardView,UserDashboardView

urlpatterns = [
    path(
        "",
        DashboardView.as_view(),
        name="dashboard",
    ),
    path(
        "user/",
        UserDashboardView.as_view(),
        name="user-dashboard"

    )
]