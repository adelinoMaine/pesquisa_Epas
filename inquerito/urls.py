from django.urls import path

from . import views

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("manifest.webmanifest", views.manifest, name="manifest"),
    path("sw.js", views.service_worker, name="service_worker"),
    path("q/<slug:tipo>/", views.questionario, name="questionario"),
    path("obrigado/<slug:tipo>/", views.obrigado, name="obrigado"),

    path("painel/entrar/", views.Entrar.as_view(), name="entrar"),
    path("painel/sair/", views.Sair.as_view(), name="sair"),
    path("painel/senha/", views.AlterarSenha.as_view(), name="senha"),
    path("painel/", views.painel, name="painel"),
    path("painel/resumo/", views.resumo, name="resumo"),
    path("painel/exportar.csv", views.exportar, name="exportar"),
    path("painel/resposta/<int:pk>/", views.resposta, name="resposta"),
    path("painel/resposta/<int:pk>/apagar/", views.apagar, name="apagar"),
]
