
from django.urls import path

from . import views

urlpatterns = [
    path(
        "chat/",
        views.climate_chat,
        name="climate-chat",
    ),
]
