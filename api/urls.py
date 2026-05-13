from django.urls import path
from .views import HomeView, OptimizeRouteView

urlpatterns = [
    path("", HomeView.as_view(), name="api-home"),
    path("optimize-route/", OptimizeRouteView.as_view(), name="optimize-route"),
]
