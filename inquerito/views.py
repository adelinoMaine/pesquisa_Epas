import csv
import json
from datetime import timedelta
from urllib.parse import urlencode

from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.views import LoginView, LogoutView, PasswordChangeView
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.views.decorators.http import require_POST

from .models import Resposta
from .perguntas import QUESTIONARIOS

POR_PAGINA = 25
MAX_TENTATIVAS = 5
BLOQUEIO_SEGUNDOS = 300


def manifest(request):
    return JsonResponse({
        "name": "EPAS Pesquisa",
        "short_name": "EPAS Pesquisa",
        "description": "Questionários da EPAS E.P. Moxico",
        "lang": "pt",
        "start_url": "/",
        "scope": "/",
        "id": "/",
        "display": "standalone",
        "orientation": "portrait-primary",
        "background_color": "#f5f5f7",
        "theme_color": "#0071e3",
        "categories": ["business", "education", "productivity"],
        "shortcuts": [
            {
                "name": "Questionário aos Consumidores",
                "short_name": "Consumidores",
                "url": "/q/consumidores/",
            },
            {
                "name": "Entrevista aos Funcionários",
                "short_name": "Funcionários",
                "url": "/q/funcionarios/",
            },
        ],
        "icons": [
            {
                "src": "/static/img/epas-pesquisa-192.png",
                "sizes": "192x192",
                "type": "image/png",
                "purpose": "any",
            },
            {
                "src": "/static/img/epas-pesquisa-512.png",
                "sizes": "512x512",
                "type": "image/png",
                "purpose": "any",
            },
            {
                "src": "/static/img/epas-pesquisa-icon.svg",
                "sizes": "any",
                "type": "image/svg+xml",
                "purpose": "any maskable",
            }
        ],
    })


def service_worker(request):
    conteudo = """
const CACHE = "epas-pesquisa-v2";
const SHELL = ["/"];

self.addEventListener("install", event => {
  event.waitUntil(caches.open(CACHE).then(cache => cache.addAll(SHELL)));
  self.skipWaiting();
});

self.addEventListener("activate", event => {
  event.waitUntil(
    caches.keys().then(keys =>
      Promise.all(keys.filter(key => key !== CACHE).map(key => caches.delete(key)))
    )
  );
  self.clients.claim();
});

self.addEventListener("fetch", event => {
  if (event.request.method !== "GET") return;
  const url = new URL(event.request.url);
  if (url.origin !== self.location.origin) return;
  if (url.pathname.startsWith("/painel/") || url.pathname.startsWith("/django-admin/")) return;

  event.respondWith(
    fetch(event.request)
      .then(response => {
        if (response.ok) {
          const copia = response.clone();
          caches.open(CACHE).then(cache => cache.put(event.request, copia));
        }
        return response;
      })
      .catch(() => caches.match(event.request).then(response => response || caches.match("/")))
  );
});
"""
    return HttpResponse(conteudo, content_type="application/javascript")

# Só utilizadores "staff" (criados com createsuperuser) entram no painel.
apenas_admin = user_passes_test(lambda u: u.is_active and u.is_staff, login_url="entrar")


def obter_questionario(tipo):
    q = QUESTIONARIOS.get(tipo)
    if not q:
        raise Http404("Questionário inexistente")
    return q


def texto_valor(v):
    if isinstance(v, list):
        return " | ".join(v)
    return "" if v is None else str(v)


# ----------------------------------------------------------------------
# Páginas públicas
# ----------------------------------------------------------------------
def inicio(request):
    return render(request, "inicio.html", {"questionarios": QUESTIONARIOS})


def validar(q, post):
    respostas, erros = {}, {}
    for p in q["perguntas"]:
        pid, tipo = p["id"], p["tipo"]
        if tipo == "multipla":
            valor = [v for v in post.getlist(pid) if v in p["opcoes"]]
            vazio = not valor
        else:
            valor = post.get(pid, "").strip()
            vazio = not valor
            if not vazio:
                if tipo == "unica" and valor not in p["opcoes"]:
                    valor, vazio = "", True
                elif tipo == "escala":
                    if valor in ("1", "2", "3", "4", "5"):
                        valor = int(valor)
                    else:
                        valor, vazio = "", True
                elif tipo == "texto":
                    valor = valor[:300]
                elif tipo == "longo":
                    valor = valor[:3000]
        if vazio and p.get("obrigatoria", True):
            erros[pid] = "Resposta obrigatória."
        respostas[pid] = valor
    return respostas, erros


def preparar(q, respostas, erros):
    """Junta a cada pergunta o estado (marcado, erro, valor) para o template."""
    itens = []
    for i, p in enumerate(q["perguntas"], 1):
        v = respostas.get(p["id"])
        item = dict(p)
        item.update(n=i, obrigatoria=p.get("obrigatoria", True),
                    erro=erros.get(p["id"]), valor=v if isinstance(v, str) else "")
        if p["tipo"] in ("unica", "multipla"):
            item["escolhas"] = [(o, (o in v) if isinstance(v, list) else v == o) for o in p["opcoes"]]
        elif p["tipo"] == "escala":
            item["niveis"] = [(n, v == n) for n in range(1, 6)]
            item["rot_min"], item["rot_max"] = p["rotulos"]
        itens.append(item)
    return itens


def questionario(request, tipo):
    q = obter_questionario(tipo)
    respostas, erros = {}, {}
    if request.method == "POST":
        if request.POST.get("website"):                     # campo-armadilha anti-spam
            return redirect("obrigado", tipo=tipo)
        respostas, erros = validar(q, request.POST)
        if not erros:
            Resposta.objects.create(tipo=tipo, dados=respostas)
            return redirect("obrigado", tipo=tipo)
        messages.error(request, "Faltam respostas obrigatórias. Verifique as perguntas assinaladas.")
    return render(request, "questionario.html", {
        "tipo": tipo, "q": q, "itens": preparar(q, respostas, erros),
        "total": len(q["perguntas"]),
    })


def obrigado(request, tipo):
    q = obter_questionario(tipo)
    url = request.build_absolute_uri(reverse("questionario", args=[tipo]))
    return render(request, "obrigado.html", {
        "tipo": tipo,
        "q": q,
        "share_url": url,
    })


# ----------------------------------------------------------------------
# Autenticação do administrador
# ----------------------------------------------------------------------
class FormAdmin(AuthenticationForm):
    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if not user.is_staff:
            raise ValidationError("Esta conta não tem acesso à área administrativa.", code="sem_acesso")


class Entrar(LoginView):
    template_name = "painel/entrar.html"
    authentication_form = FormAdmin
    redirect_authenticated_user = True

    def _chave(self):
        return "login_falhas_" + self.request.META.get("REMOTE_ADDR", "?")

    def post(self, request, *args, **kwargs):
        if cache.get(self._chave(), 0) >= MAX_TENTATIVAS:
            messages.error(request, "Demasiadas tentativas falhadas. Aguarde alguns minutos.")
            return self.get(request, *args, **kwargs)
        return super().post(request, *args, **kwargs)

    def form_invalid(self, form):
        cache.set(self._chave(), cache.get(self._chave(), 0) + 1, BLOQUEIO_SEGUNDOS)
        return super().form_invalid(form)

    def form_valid(self, form):
        cache.delete(self._chave())
        return super().form_valid(form)


class Sair(LogoutView):
    pass


class AlterarSenha(PasswordChangeView):
    template_name = "painel/senha.html"
    success_url = reverse_lazy("painel")

    def dispatch(self, request, *args, **kwargs):
        if not (request.user.is_authenticated and request.user.is_staff):
            return redirect("entrar")
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        messages.success(self.request, "Palavra-passe alterada com sucesso.")
        return super().form_valid(form)


# ----------------------------------------------------------------------
# Painel: consulta, filtros, resumo, exportação
# ----------------------------------------------------------------------
def ler_filtros(request):
    tipo = request.GET.get("tipo", "consumidores")
    if tipo not in QUESTIONARIOS:
        tipo = "consumidores"
    return {k: request.GET.get(k, "").strip() for k in ("de", "ate", "q", "pergunta", "valor")} | {"tipo": tipo}


def data_ou_none(texto):
    try:
        return parse_date(texto) if texto else None
    except ValueError:
        return None


def consultar(f):
    qs = Resposta.objects.filter(tipo=f["tipo"]).order_by("-id")
    if (d := data_ou_none(f["de"])):
        qs = qs.filter(criado_em__date__gte=d)
    if (d := data_ou_none(f["ate"])):
        qs = qs.filter(criado_em__date__lte=d)
    pesquisa, alvo = f["q"].lower(), f["valor"].lower()
    linhas = []
    for r in qs:
        if pesquisa and pesquisa not in " ".join(texto_valor(v) for v in r.dados.values()).lower():
            continue
        if f["pergunta"] and alvo:
            v = r.dados.get(f["pergunta"])
            casa = alvo in [x.lower() for x in v] if isinstance(v, list) else texto_valor(v).lower() == alvo
            if not casa:
                continue
        linhas.append(r)
    return linhas


def querystring(f, **extra):
    return urlencode({k: v for k, v in {**f, **extra}.items() if v})


@apenas_admin
def painel(request):
    f = ler_filtros(request)
    q = QUESTIONARIOS[f["tipo"]]
    linhas = consultar(f)
    pagina = Paginator(linhas, POR_PAGINA).get_page(request.GET.get("pagina"))
    colunas = [p["texto"] for p in q["perguntas"][:4]]
    ids = [p["id"] for p in q["perguntas"][:4]]
    tabela = [{"obj": r, "celulas": [texto_valor(r.dados.get(i)) for i in ids]} for r in pagina]
    separadores = [{"tipo": t, "titulo": v["titulo"],
                    "total": Resposta.objects.filter(tipo=t).count(), "ativo": t == f["tipo"]}
                   for t, v in QUESTIONARIOS.items()]
    return render(request, "painel/lista.html", {
        "f": f, "q": q, "pagina": pagina, "tabela": tabela, "colunas": colunas,
        "separadores": separadores, "total": len(linhas),
        "qs": querystring(f),
        "perguntas_filtro": [(p["id"], f'{i}. {p["texto"][:70]}', p["id"] == f["pergunta"])
                             for i, p in enumerate(q["perguntas"], 1)],
    })


@apenas_admin
def resposta(request, pk):
    r = get_object_or_404(Resposta, pk=pk)
    q = QUESTIONARIOS.get(r.tipo) or {"titulo": r.tipo, "perguntas": []}
    itens = [(i, p["texto"], texto_valor(r.dados.get(p["id"])) or "—")
             for i, p in enumerate(q["perguntas"], 1)]
    return render(request, "painel/resposta.html", {"r": r, "q": q, "itens": itens})


@apenas_admin
@require_POST
def apagar(request, pk):
    r = get_object_or_404(Resposta, pk=pk)
    tipo = r.tipo
    r.delete()
    messages.success(request, f"Resposta #{pk} apagada.")
    return redirect(f"{reverse('painel')}?tipo={tipo}")


@apenas_admin
def resumo(request):
    f = ler_filtros(request)
    q = QUESTIONARIOS[f["tipo"]]
    linhas = consultar(f)
    agora = timezone.localtime()
    inicio_semana = (agora - timedelta(days=agora.weekday())).replace(
        hour=0, minute=0, second=0, microsecond=0
    )
    estatisticas = []
    total_geral = 0
    for tipo, questionario in QUESTIONARIOS.items():
        hoje = Resposta.objects.filter(
            tipo=tipo,
            criado_em__date=agora.date(),
        ).count()
        semana = Resposta.objects.filter(
            tipo=tipo,
            criado_em__gte=inicio_semana,
        ).count()
        mes = Resposta.objects.filter(
            tipo=tipo,
            criado_em__year=agora.year,
            criado_em__month=agora.month,
        ).count()
        total = Resposta.objects.filter(tipo=tipo).count()
        total_geral += total
        estatisticas.append({
            "tipo": tipo,
            "titulo": questionario["titulo"],
            "hoje": hoje,
            "semana": semana,
            "mes": mes,
            "total": total,
        })
    for estatistica in estatisticas:
        estatistica["percentagem"] = round(
            100 * estatistica["total"] / total_geral
        ) if total_geral else 0
    estatisticas.append({
        "titulo": "Total geral",
        "hoje": Resposta.objects.filter(criado_em__date=agora.date()).count(),
        "semana": Resposta.objects.filter(criado_em__gte=inicio_semana).count(),
        "mes": Resposta.objects.filter(
            criado_em__year=agora.year,
            criado_em__month=agora.month,
        ).count(),
        "total": total_geral,
        "percentagem": 100 if total_geral else 0,
        "geral": True,
    })
    blocos = []
    for i, p in enumerate(q["perguntas"], 1):
        valores = [r.dados.get(p["id"]) for r in linhas]
        bloco = {"n": i, "texto": p["texto"], "tipo": p["tipo"], "n_resp": 0,
                 "barras": [], "media": None, "textos": []}
        if p["tipo"] in ("unica", "multipla", "escala"):
            cont = {str(o): 0 for o in (p.get("opcoes") or [1, 2, 3, 4, 5])}
            numeros = []
            for v in valores:
                itens = v if isinstance(v, list) else ([v] if v not in (None, "") else [])
                bloco["n_resp"] += bool(itens)
                for x in itens:
                    cont[str(x)] = cont.get(str(x), 0) + 1
                    if p["tipo"] == "escala":
                        numeros.append(int(x))
            base = bloco["n_resp"] or 1
            bloco["barras"] = [(o, c, round(100 * c / base)) for o, c in cont.items()]
            if numeros:
                bloco["media"] = round(sum(numeros) / len(numeros), 2)
        else:
            bloco["textos"] = [str(v) for v in valores if v]
            bloco["n_resp"] = len(bloco["textos"])
        blocos.append(bloco)
    separadores = [{"tipo": t, "titulo": v["titulo"], "ativo": t == f["tipo"]} for t, v in QUESTIONARIOS.items()]
    return render(request, "painel/resumo.html", {
        "f": f, "q": q, "blocos": blocos, "n": len(linhas),
        "separadores": separadores, "qs": querystring(f),
        "estatisticas": estatisticas,
    })


@apenas_admin
def exportar(request):
    f = ler_filtros(request)
    q = QUESTIONARIOS[f["tipo"]]
    nome = f"respostas_{f['tipo']}_{timezone.localtime():%Y%m%d_%H%M}.csv"
    resposta_http = HttpResponse(content_type="text/csv; charset=utf-8")
    resposta_http["Content-Disposition"] = f'attachment; filename="{nome}"'
    resposta_http.write("﻿")        # BOM UTF-8: o Excel mostra bem os acentos
    # ";" é o separador que o Excel em português usa para abrir CSV em colunas.
    w = csv.writer(resposta_http, delimiter=";", quoting=csv.QUOTE_ALL)
    w.writerow(["ID", "Data"] + [f"{i}. {p['texto']}" for i, p in enumerate(q["perguntas"], 1)])
    for r in reversed(consultar(f)):
        linha = [r.pk, timezone.localtime(r.criado_em).strftime("%d/%m/%Y %H:%M")]
        for p in q["perguntas"]:
            t = texto_valor(r.dados.get(p["id"]))
            if t and t[0] in "=+-@":      # evita injeção de fórmulas no Excel
                t = "'" + t
            linha.append(t)
        w.writerow(linha)
    return resposta_http
