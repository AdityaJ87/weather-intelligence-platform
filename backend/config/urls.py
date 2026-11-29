
from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView


urlpatterns = [

    # Frontend dashboard
    path(
        "",
        TemplateView.as_view(template_name="index.html"),
        name="dashboard",
    ),

    # Django administration
    path(
        "admin/",
        admin.site.urls,
    ),

    # Weather REST API
    path(
        "api/weather/",
        include("weather.urls"),
    ),

    # AI Climate Assistant API
    path(
        "api/assistant/",
        include("weather_rag.urls"),
    ),

]
