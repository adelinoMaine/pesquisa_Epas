from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("django-admin/", admin.site.urls),   # administração padrão do Django (opcional)
    path("", include("inquerito.urls")),
]
