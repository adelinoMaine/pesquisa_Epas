from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Resposta",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("tipo", models.CharField(db_index=True, max_length=30)),
                ("criado_em", models.DateTimeField(auto_now_add=True, db_index=True)),
                ("dados", models.JSONField()),
            ],
            options={
                "verbose_name": "resposta",
                "verbose_name_plural": "respostas",
                "ordering": ["-id"],
            },
        ),
    ]
