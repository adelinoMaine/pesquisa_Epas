from django.db import models


class Resposta(models.Model):
    """Uma submissão de questionário. As respostas ficam em JSON: {id_pergunta: valor}."""
    tipo = models.CharField(max_length=30, db_index=True)       # "consumidores" ou "funcionarios"
    criado_em = models.DateTimeField(auto_now_add=True, db_index=True)
    dados = models.JSONField()

    class Meta:
        ordering = ["-id"]
        verbose_name = "resposta"
        verbose_name_plural = "respostas"

    def __str__(self):
        return f"#{self.pk} · {self.tipo} · {self.criado_em:%d/%m/%Y %H:%M}"
