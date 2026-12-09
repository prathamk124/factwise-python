
from django.urls import path
from . import views

urlpatterns = [
    path(
        "api/<str:resource>/<str:action>/",
        views.api_dispatch,
        name="api_dispatch"
    ),
]
