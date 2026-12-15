# Pesquisa EPAS Luena — Questionários online (Django)

Criado por **Adelino Maine**.

Sistema Django com:

- **Questionário aos consumidores** — 16 perguntas (`/q/consumidores/`)
- **Entrevista aos funcionários** — 18 perguntas (`/q/funcionarios/`)
- **Base de dados** SQLite (`db.sqlite3`), tabela `Resposta`
- **Área administrativa protegida por palavra-passe** (`/painel/`)
- **Consulta e filtragem**: por data, texto livre, pergunta + resposta
- **Resumo estatístico** com percentagens e médias (`/painel/resumo/`)
- **Exportação CSV para Excel** (`/painel/exportar.csv`), respeitando os filtros ativos

## Executar no VS Code

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python manage.py migrate
python manage.py createsuperuser   # este utilizador e palavra-passe dão acesso ao /painel/
```

Abra <http://127.0.0.1:8000>. O painel está em <http://127.0.0.1:8000/painel/>.
No VS Code também pode carregar em **F5** (configuração "Django: executar servidor").

## Abrir o CSV no Excel

O ficheiro usa `;` como separador e UTF-8 com BOM, o que faz o Excel em português abrir
em colunas e com acentos corretos. Basta fazer duplo clique no ficheiro descarregado.

## Mudar as perguntas

Edite `inquerito/perguntas.py` (textos, opções, ordem). Formulário, filtros, resumo
e CSV adaptam-se automaticamente. Não é necessária migração. Respostas já guardadas
mantêm-se ligadas ao identificador da pergunta (`p1`, `f3`…), por isso não renomeie
os `id` depois de começar a recolher respostas.

## Estrutura

```
manage.py
pesquisa/            configurações e URLs do projeto
inquerito/           app: modelos, vistas, perguntas.py
templates/           HTML (inicio, questionario, painel/…)
static/css/          estilo.css
```

## Publicar (produção)

Defina `DEBUG=0`, `SECRET_KEY=<valor longo e aleatório>` e `ALLOWED_HOSTS=o-seu-dominio`,
sirva por HTTPS e execute `python manage.py collectstatic`. Faça cópias de segurança
regulares do ficheiro `db.sqlite3`.

### Publicar no Render

1. Crie uma conta em <https://render.com> e ligue o repositório GitHub.
2. No Render, escolha **New > Blueprint** e selecione este repositório.
3. Confirme a criação da base de dados PostgreSQL e do serviço web.
4. Aguarde o término do deploy e abra o endereço fornecido pelo Render.
5. Abra `/painel/entrar/` e crie o utilizador administrativo pelo terminal do Render ou pelo
   painel Django em `/django-admin/`.

O ficheiro `render.yaml` cria automaticamente a variável `DATABASE_URL`, a chave segura
e as configurações necessárias ao serviço. A aplicação usa SQLite localmente e PostgreSQL
no Render.

## Segurança incluída

Autenticação Django, proteção CSRF, limite de 5 tentativas de login falhadas (bloqueio
de 5 minutos), campo anti-spam, validação de todas as respostas no servidor e
neutralização de fórmulas no CSV.
