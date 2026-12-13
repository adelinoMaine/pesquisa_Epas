from django.contrib import admin

from .models import Resposta


@admin.register(Resposta)
class RespostaAdmin(admin.ModelAdmin):
    list_display = ("id", "tipo", "criado_em")
    list_filter = ("tipo", "criado_em")
    readonly_fields = ("criado_em",)
