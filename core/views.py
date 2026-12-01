from django.contrib import messages
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.shortcuts import redirect, render
from django.views.decorators.cache import never_cache

from datetime import timedelta

from django.db.models import Count, Sum, F
from django.db.models.functions import Lower, Trim
from django.utils import timezone
from django.utils.dateparse import parse_date

from cartao_programa.models import ViaturaPlantao

from escolas.models import (
    Escola,
    EscolaProblematica,
)

from mediacao.models import (
    PlanejamentoMediacao,
    AtividadeMediacao,
)

from usuarios.models import Usuario
from visitas.models import RondaVisita

def home(request):
    return render(
        request,
        "home.html"
    )

def redirecionar_por_perfil(usuario):
    if usuario.perfil == "ADMIN":
        return redirect("core:dashboard_admin")

    if usuario.perfil == "COORDENADOR":
        return redirect("core:dashboard_coordenador")

    if usuario.perfil == "GCM":
        return redirect("core:dashboard_gcm")

    if usuario.perfil == "MEDIADOR":
        return redirect("core:dashboard_mediador")

    return redirect("core:home")


@never_cache
def login_view(request):
    if request.user.is_authenticated:
        if not request.user.is_active:
            logout(request)
            messages.error(request, "Este usuário está inativo.")
            return redirect("core:login")

        if request.user.is_superuser:
            return redirect("core:dashboard_admin")

        try:
            usuario = request.user.usuario
        except Usuario.DoesNotExist:
            logout(request)
            messages.error(
                request,
                "Usuário sem perfil cadastrado no sistema."
            )
            return redirect("core:login")

        if not usuario.ativo:
            logout(request)
            messages.error(
                request,
                "Este usuário está inativo. Procure o administrador."
            )
            return redirect("core:login")

        if usuario.primeiro_acesso:
            return redirect("core:primeiro_acesso")

        return redirecionar_por_perfil(usuario)

    if request.method == "POST":
        matricula = request.POST.get("matricula", "").strip()
        senha = request.POST.get("senha", "")

        if not matricula or not senha:
            messages.error(
                request,
                "Informe a matrícula e a senha."
            )
            return render(request, "login.html")

        user = authenticate(
            request,
            username=matricula,
            password=senha
        )

        if user is None:
            messages.error(
                request,
                "Matrícula ou senha inválidos."
            )
            return render(request, "login.html")

        if not user.is_active:
            messages.error(
                request,
                "Este usuário está inativo."
            )
            return render(request, "login.html")

        # O superusuário Django pode usar login alfanumérico (ex.: admin).
        # Os demais usuários RECOM devem usar matrícula numérica.
        if not user.is_superuser and not matricula.isdigit():
            messages.error(
                request,
                "A matrícula deve conter somente números."
            )
            return render(request, "login.html")

        # Mantém o acesso do superusuário do Django.
        if user.is_superuser:
            login(request, user)
            return redirect("core:dashboard_admin")

        try:
            usuario = user.usuario
        except Usuario.DoesNotExist:
            messages.error(
                request,
                "Usuário sem perfil cadastrado no sistema."
            )
            return render(request, "login.html")

        if not usuario.ativo:
            messages.error(
                request,
                "Este usuário está inativo. Procure o administrador."
            )
            return render(request, "login.html")

        login(request, user)

        if usuario.primeiro_acesso:
            return redirect("core:primeiro_acesso")

        return redirecionar_por_perfil(usuario)

    return render(request, "login.html")


@never_cache
def primeiro_acesso(request):
    if not request.user.is_authenticated:
        return redirect("core:login")

    if request.user.is_superuser:
        return redirect("core:dashboard_admin")

    try:
        usuario = request.user.usuario
    except Usuario.DoesNotExist:
        logout(request)
        messages.error(
            request,
            "Usuário sem perfil cadastrado no sistema."
        )
        return redirect("core:login")

    if not usuario.ativo:
        logout(request)
        messages.error(
            request,
            "Este usuário está inativo. Procure o administrador."
        )
        return redirect("core:login")

    # Se já realizou o primeiro acesso, não permite voltar
    # à tela de definição da senha inicial.
    if not usuario.primeiro_acesso:
        return redirecionar_por_perfil(usuario)

    if request.method == "POST":
        nova_senha = request.POST.get("nova_senha", "")
        confirmar_senha = request.POST.get("confirmar_senha", "")

        if not nova_senha or not confirmar_senha:
            messages.error(
                request,
                "Informe a nova senha e a confirmação."
            )
            return render(request, "primeiro_acesso.html")

        if not nova_senha.isdigit() or len(nova_senha) != 4:
            messages.error(
                request,
                "A nova senha deve conter exatamente 4 números."
            )
            return render(request, "primeiro_acesso.html")

        if nova_senha == "1234":
            messages.error(request, "A nova senha deve ser diferente da senha provisória.")
            return render(request, "primeiro_acesso.html")

        if nova_senha != confirmar_senha:
            messages.error(
                request,
                "As senhas informadas não coincidem."
            )
            return render(request, "primeiro_acesso.html")

        request.user.set_password(nova_senha)
        request.user.save(update_fields=["password"])
        update_session_auth_hash(request, request.user)

        usuario.primeiro_acesso = False
        usuario.save(update_fields=["primeiro_acesso"])


        messages.success(
            request,
            "Senha cadastrada com sucesso."
        )

        return redirecionar_por_perfil(usuario)

    return render(request, "primeiro_acesso.html")


def logout_view(request):
    logout(
        request
    )

    messages.success(
        request,
        "Você saiu do sistema."
    )

    return redirect(
        "core:login"
    )

def verificar_acesso_dashboard(request, perfil_permitido):
    """
    Verifica se o usuário possui permissão
    para acessar determinado dashboard.
    """

    # Usuário não autenticado
    if not request.user.is_authenticated:
        messages.error(
            request,
            "Faça login para acessar o sistema."
        )
        return redirect("core:login")

    # Superusuário Django
    if request.user.is_superuser:
        if perfil_permitido == "ADMIN":
            return None

        return redirect("core:dashboard_admin")

    # Busca o perfil RECOM
    try:
        usuario = request.user.usuario
    except Usuario.DoesNotExist:
        logout(request)

        messages.error(
            request,
            "Usuário sem perfil cadastrado no sistema."
        )

        return redirect("core:login")

    # Usuário RECOM inativo
    if not usuario.ativo:
        logout(request)

        messages.error(
            request,
            "Este usuário está inativo. Procure o administrador."
        )

        return redirect("core:login")

    # Primeiro acesso ainda não concluído
    if usuario.primeiro_acesso:
        return redirect("core:primeiro_acesso")

    # Perfil correto
    if usuario.perfil == perfil_permitido:
        return None

    # Tentativa de acessar dashboard de outro perfil
    messages.warning(
        request,
        "Você não possui permissão para acessar essa página."
    )

    return redirecionar_por_perfil(usuario)

def dashboard_admin(request):
    acesso = verificar_acesso_dashboard(request, "ADMIN")
    if acesso:
        return acesso

    contexto = {
        "total_usuarios": Usuario.objects.count(),

        "total_escolas": Escola.objects.filter(
            ativa=True
        ).count(),

        "total_gcms": Usuario.objects.filter(
            perfil="GCM",
            ativo=True
        ).count(),

        "total_mediadores": Usuario.objects.filter(
            perfil="MEDIADOR",
            ativo=True
        ).count(),
    }

    return render(
        request,
        "dashboard/admin.html",
        contexto
    )



def dashboard_coordenador(request):

    acesso = verificar_acesso_dashboard(
        request, "COORDENADOR"
    )

    if acesso:
        return acesso

    # ==========================================
    # FILTRO DE PERÍODO
    # ==========================================

    hoje = timezone.localdate()

    periodo = request.GET.get("periodo", "mes_atual")

    periodos_validos = [
        "hoje",
        "ultimos_7_dias",
        "mes_atual",
        "mes_anterior",
        "ano_atual",
        "todos",
        "personalizado",
    ]

    if periodo not in periodos_validos:
        periodo = "mes_atual"

    data_inicio = None
    data_fim = None
    erro_periodo = None

    if periodo == "hoje":

        data_inicio = hoje
        data_fim = hoje

    elif periodo == "ultimos_7_dias":

        data_inicio = hoje - timedelta(days=6)
        data_fim = hoje

    elif periodo == "mes_atual":

        data_inicio = hoje.replace(day=1)
        data_fim = hoje

    elif periodo == "mes_anterior":

        data_fim = (
            hoje.replace(day=1) - timedelta(days=1)
        )

        data_inicio = data_fim.replace(day=1)

    elif periodo == "ano_atual":

        data_inicio = hoje.replace(month=1, day=1)
        data_fim = hoje

    elif periodo == "personalizado":

        try:
            data_inicio = parse_date(
                request.GET.get("data_inicio", "")
            )

            data_fim = parse_date(
                request.GET.get("data_fim", "")
            )

        except ValueError:
            data_inicio = None
            data_fim = None

        if (
            not data_inicio
            or not data_fim
            or data_inicio > data_fim
        ):

            erro_periodo = (
                "Informe um período válido."
            )

            periodo = "mes_atual"
            data_inicio = hoje.replace(day=1)
            data_fim = hoje

    # ==========================================
    # QUERYSETS BASE
    # ==========================================

    escolas = Escola.objects.all()

    escolas_ativas_qs = escolas.filter(
        ativa=True
    )

    visitas = RondaVisita.objects.all()

    viaturas = ViaturaPlantao.objects.all()

    # Aplicar período às visitas e viaturas.

    if data_inicio:

        visitas = visitas.filter(
            data_visita__gte=data_inicio
        )

        viaturas = viaturas.filter(
            plantao__data__gte=data_inicio
        )

    if data_fim:

        visitas = visitas.filter(
            data_visita__lte=data_fim
        )

        viaturas = viaturas.filter(
            plantao__data__lte=data_fim
        )

    # ==========================================
    # INDICADORES ADMINISTRATIVOS
    # ==========================================

    total_escolas = escolas.count()

    escolas_ativas = escolas_ativas_qs.count()

    escolas_inativas = escolas.filter(
        ativa=False
    ).count()

    total_gcms = Usuario.objects.filter(
        perfil="GCM",
        ativo=True
    ).count()

    total_mediadores = Usuario.objects.filter(
        perfil="MEDIADOR",
        ativo=True
    ).count()

    # ==========================================
    # ESCOLAS PROBLEMÁTICAS
    # ==========================================

    problematicas_atuais = (
        EscolaProblematica.objects.filter(
            escola__ativa=True,
            situacao__in=[
                "ATIVA",
                "EM_ACOMPANHAMENTO",
            ]
        )
    )

    total_problematicas = (
        EscolaProblematica.objects.count()
    )

    escolas_problematicas = (
        problematicas_atuais
        .order_by()
        .values("escola_id")
        .distinct()
        .count()
    )

    # ==========================================
    # INDICADORES DE VISITAS
    # ==========================================

    total_visitas = visitas.count()

    visitas_sem_alteracao = visitas.filter(
        situacao="SEM_ALTERACAO"
    ).count()

    visitas_com_alteracao = visitas.filter(
        situacao="COM_ALTERACAO"
    ).count()

    visitas_programadas = visitas.filter(
        missao_cartao__isnull=False
    ).count()

    visitas_nao_programadas = visitas.filter(
        missao_cartao__isnull=True
    ).count()

    # ==========================================
    # QUILOMETRAGEM PERCORRIDA
    # ==========================================

    viaturas_com_km = viaturas.filter(
        km_inicial__isnull=False,
        km_final__isnull=False,
        km_final__gte=F("km_inicial")
    )

    total_km_percorridos = (
        viaturas_com_km.aggregate(
            total=Sum(
                F("km_final") - F("km_inicial")
            )
        )["total"] or 0
    )

    total_viaturas_com_km = (
        viaturas_com_km.count()
    )

    # ==========================================
    # COBERTURA ESCOLAR
    # ==========================================

    escolas_visitadas = (
        visitas
        .filter(escola__ativa=True)
        .order_by()
        .values("escola_id")
        .distinct()
        .count()
    )

    escolas_nao_visitadas = (
        escolas_ativas - escolas_visitadas
    )

    percentual_cobertura = (
        round(
            escolas_visitadas
            / escolas_ativas * 100,
            1
        )
        if escolas_ativas > 0
        else 0
    )

    # ==========================================
    # VISITAS POR EQUIPE
    # ==========================================

    equipes_choices = dict(
        RondaVisita.EQUIPE_CHOICES
    )

    ranking_equipes = list(
        visitas
        .order_by()
        .values("equipe")
        .annotate(total=Count("id"))
        .order_by("-total", "equipe")
    )

    equipe_mais_visitas = "Sem registros"
    total_equipe_mais_visitas = 0

    if ranking_equipes:

        total_equipe_mais_visitas = (
            ranking_equipes[0]["total"]
        )

        equipes_lideres = [
            equipes_choices.get(
                item["equipe"],
                item["equipe"]
            )
            for item in ranking_equipes
            if item["total"] == total_equipe_mais_visitas
        ]

        equipe_mais_visitas = ", ".join(
            equipes_lideres
        )

    # Inclui equipes que não realizaram visitas.

    totais_equipes = {
        item["equipe"]: item["total"]
        for item in ranking_equipes
    }

    visitas_por_equipe = [
        {
            "equipe": nome,
            "total": totais_equipes.get(codigo, 0),
        }
        for codigo, nome in
        RondaVisita.EQUIPE_CHOICES
    ]

    # ==========================================
    # VISITAS POR BAIRRO
    # ==========================================

    ranking_bairros = list(
        visitas
        .order_by()
        .annotate(
            bairro_normalizado=Lower(
                Trim("escola__bairro")
            )
        )
        .exclude(bairro_normalizado="")
        .values("bairro_normalizado")
        .annotate(total=Count("id"))
        .order_by(
            "-total",
            "bairro_normalizado"
        )
    )

    bairro_mais_visitado = "Sem registros"
    total_bairro_mais_visitado = 0

    if ranking_bairros:

        total_bairro_mais_visitado = (
            ranking_bairros[0]["total"]
        )

        bairros_lideres = [
            item["bairro_normalizado"].title()
            for item in ranking_bairros
            if item["total"] == total_bairro_mais_visitado
        ]

        bairro_mais_visitado = ", ".join(
            bairros_lideres
        )

    visitas_por_bairro = [
        {
            "bairro": item[
                "bairro_normalizado"
            ].title(),

            "total": item["total"],
        }
        for item in ranking_bairros[:5]
    ]

    # ==========================================
    # ESCOLAS ATIVAS POR POLO
    # ==========================================

    polos_registrados = (
        escolas_ativas_qs
        .order_by()
        .values("polo")
        .annotate(total=Count("id"))
    )

    totais_polos = {
        item["polo"]: item["total"]
        for item in polos_registrados
    }

    escolas_por_polo = [
        {
            "polo": codigo,
            "nome": nome,
            "total": totais_polos.get(codigo, 0),
        }
        for codigo, nome in Escola.POLO_CHOICES
    ]

    # ==========================================
    # PRINCIPAIS PROBLEMÁTICAS
    # ==========================================

    problematicas_por_tipo = list(
        problematicas_atuais
        .order_by()
        .values("tipo_problematica__nome")
        .annotate(total=Count("id"))
        .order_by(
            "-total",
            "tipo_problematica__nome"
        )[:5]
    )

    # ==========================================
    # DADOS PARA OS GRÁFICOS
    # ==========================================

    dados_graficos = {

        "escolas_por_polo": {
            "labels": [
                item["nome"]
                for item in escolas_por_polo
            ],
            "valores": [
                item["total"]
                for item in escolas_por_polo
            ],
        },

        "problematicas_por_tipo": {
            "labels": [
                item["tipo_problematica__nome"]
                for item in problematicas_por_tipo
            ],
            "valores": [
                item["total"]
                for item in problematicas_por_tipo
            ],
        },

        "visitas_por_equipe": {
            "labels": [
                item["equipe"]
                for item in visitas_por_equipe
            ],
            "valores": [
                item["total"]
                for item in visitas_por_equipe
            ],
        },

        "visitas_por_bairro": {
            "labels": [
                item["bairro"]
                for item in visitas_por_bairro
            ],
            "valores": [
                item["total"]
                for item in visitas_por_bairro
            ],
        },

        "cobertura_escolar": {
            "labels": [
                "Escolas visitadas",
                "Escolas não visitadas",
            ],
            "valores": [
                escolas_visitadas,
                escolas_nao_visitadas,
            ],
        },
    }

    # ==========================================
    # CONTEXTO DO DASHBOARD
    # ==========================================

    contexto = {

        # Filtros

        "periodo": periodo,
        "data_inicio": data_inicio,
        "data_fim": data_fim,
        "erro_periodo": erro_periodo,

        # Indicadores administrativos

        "total_escolas": total_escolas,
        "escolas_ativas": escolas_ativas,
        "escolas_inativas": escolas_inativas,
        "total_gcms": total_gcms,
        "total_mediadores": total_mediadores,

        # Problemáticas

        "total_problematicas": total_problematicas,
        "escolas_problematicas": escolas_problematicas,

        # Indicadores operacionais

        "total_visitas": total_visitas,
        "visitas_sem_alteracao": visitas_sem_alteracao,
        "visitas_com_alteracao": visitas_com_alteracao,
        "visitas_programadas": visitas_programadas,
        "visitas_nao_programadas": visitas_nao_programadas,
        "total_km_percorridos": total_km_percorridos,
        "total_viaturas_com_km": total_viaturas_com_km,

        # Cobertura escolar

        "escolas_visitadas": escolas_visitadas,
        "escolas_nao_visitadas": escolas_nao_visitadas,
        "percentual_cobertura": percentual_cobertura,

        # Produtividade

        "bairro_mais_visitado": bairro_mais_visitado,

        "total_bairro_mais_visitado":
            total_bairro_mais_visitado,

        "equipe_mais_visitas": equipe_mais_visitas,

        "total_equipe_mais_visitas":
            total_equipe_mais_visitas,

        # Estatísticas

        "escolas_por_polo": escolas_por_polo,
        "problematicas_por_tipo": problematicas_por_tipo,
        "visitas_por_equipe": visitas_por_equipe,
        "visitas_por_bairro": visitas_por_bairro,

        # Gráficos

        "dados_graficos": dados_graficos,
    }

    return render(
        request,
        "dashboard/coordenador.html",
        contexto
    )


def dashboard_gcm(request):
    acesso = verificar_acesso_dashboard(
        request,
        "GCM"
    )

    if acesso:
        return acesso

    usuario = request.user.usuario

    return render(
        request,
        "dashboard/gcm.html",
        {
            "usuario": usuario
        }
    )


def dashboard_mediador(request):

    acesso = verificar_acesso_dashboard(
        request,
        "MEDIADOR"
    )

    if acesso:
        return acesso

    usuario = Usuario.objects.filter(
        user=request.user,
        ativo=True,
        perfil="MEDIADOR",
    ).first()

    if usuario is None:
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied(
            "Perfil de Mediador não encontrado."
        )

    # ==========================================
    # ESCOLAS ATIVAS
    # ==========================================

    escolas = (
        Escola.objects
        .filter(ativa=True)
        .order_by("polo", "nome")
    )

    # ==========================================
    # PLANEJAMENTOS RECENTES
    # ==========================================

    planejamentos_recentes = (
        PlanejamentoMediacao.objects
        .filter(mediador=usuario)
        .select_related("escola")
        .order_by("-data", "-criado_em")[:5]
    )

    # ==========================================
    # ATIVIDADES RECENTES
    # ==========================================

    atividades_recentes = (
        AtividadeMediacao.objects
        .filter(mediador_responsavel=usuario)
        .select_related("escola")
        .order_by("-data", "-criado_em")[:5]
    )

    contexto = {
        "usuario": usuario,
        "escolas": escolas,
        "planejamentos_recentes": planejamentos_recentes,
        "atividades_recentes": atividades_recentes,
    }

    return render(
        request,
        "dashboard/mediador.html",
        contexto
    )

# =========================================================
# PÁGINAS INSTITUCIONAIS PÚBLICAS
# =========================================================

def institucional_escolas(request):
    return render(
        request,
        "core/institucional/escolas.html"
    )


def institucional_problematicas(request):
    return render(
        request,
        "core/institucional/problematicas.html"
    )


def institucional_visitas(request):
    return render(
        request,
        "core/institucional/visitas.html"
    )


def institucional_acompanhamento(request):
    return render(
        request,
        "core/institucional/acompanhamento.html"
    )

