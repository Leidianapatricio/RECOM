from django.urls import path

from . import views
from . import views_relatorios
from . import views_historico


app_name = "core"


urlpatterns = [

    # =========================================================
    # PÁGINA INICIAL
    # =========================================================

    path(
        "",
        views.home,
        name="home"
    ),

    # =========================================================
    # AUTENTICAÇÃO
    # =========================================================

    path(
        "login/",
        views.login_view,
        name="login"
    ),

    path(
        "primeiro-acesso/",
        views.primeiro_acesso,
        name="primeiro_acesso"
    ),

    path(
        "logout/",
        views.logout_view,
        name="logout"
    ),

    # =========================================================
    # DASHBOARDS
    # =========================================================

    path(
        "dashboard/admin/",
        views.dashboard_admin,
        name="dashboard_admin"
    ),

    path(
        "dashboard/coordenador/",
        views.dashboard_coordenador,
        name="dashboard_coordenador"
    ),

    path(
        "dashboard/gcm/",
        views.dashboard_gcm,
        name="dashboard_gcm"
    ),

    path(
        "dashboard/mediador/",
        views.dashboard_mediador,
        name="dashboard_mediador"
    ),

    # =========================================================
    # DASHBOARD DO COORDENADOR - COBERTURA ESCOLAR
    # =========================================================

    # Consulta de escolas visitadas por polo
    path(
        "dashboard/coordenador/escolas-visitadas/",
        views.consultar_escolas_visitadas,
        name="consultar_escolas_visitadas"
    ),

    # Consulta de escolas não visitadas por polo
    path(
        "dashboard/coordenador/escolas-nao-visitadas/",
        views.consultar_escolas_nao_visitadas,
        name="consultar_escolas_nao_visitadas"
    ),

    # Ranking de visitas por escola
    path(
        "dashboard/coordenador/ranking-escolas/",
        views.consultar_ranking_escolas,
        name="consultar_ranking_escolas"
    ),

    # =========================================================
    # RELATÓRIOS
    # =========================================================

    path(
        "relatorios/",
        views_relatorios.relatorios,
        name="relatorios"
    ),

    # Relatório de problemáticas
    path(
        "relatorios/problematicas/",
        views_relatorios.relatorio_problematicas,
        name="relatorio_problematicas"
    ),

    # Relatório de visitas
    path(
        "relatorios/visitas/",
        views_relatorios.relatorio_visitas,
        name="relatorio_visitas"
    ),

    # Relatório de ocorrências
    path(
        "relatorios/ocorrencias/",
        views_relatorios.relatorio_ocorrencias,
        name="relatorio_ocorrencias"
    ),

    # =========================================================
    # EXPORTAÇÃO DE RELATÓRIOS DE OCORRÊNCIAS
    # =========================================================

    # Exportar relatório de ocorrências para XLSX
    path(
        "relatorios/ocorrencias/xlsx/",
        views_relatorios.exportar_ocorrencias_xlsx,
        name="exportar_ocorrencias_xlsx"
    ),

    # =========================================================
    # EXPORTAÇÃO DE RELATÓRIOS DE VISITAS
    # =========================================================

    # Exportar relatório de visitas para PDF
    path(
        "relatorios/visitas/pdf/",
        views_relatorios.exportar_visitas_pdf,
        name="exportar_visitas_pdf"
    ),

    # Exportar relatório de visitas para XLSX
    path(
        "relatorios/visitas/xlsx/",
        views_relatorios.exportar_visitas_xlsx,
        name="exportar_visitas_xlsx"
    ),

    # =========================================================
    # HISTÓRICO DE ATIVIDADES
    # =========================================================

    path(
        "historico/",
        views_historico.historico_atividades,
        name="historico_atividades"
    ),

    # Exportar histórico para PDF
    path(
        "historico/pdf/",
        views_historico.exportar_historico_pdf,
        name="exportar_historico_pdf"
    ),

    # Exportar histórico para XLSX
    path(
        "historico/xlsx/",
        views_historico.exportar_historico_xlsx,
        name="exportar_historico_xlsx"
    ),

    # =========================================================
    # PÁGINAS INSTITUCIONAIS
    # =========================================================

    path(
        "institucional/escolas/",
        views.institucional_escolas,
        name="institucional_escolas"
    ),

    path(
        "institucional/problematicas/",
        views.institucional_problematicas,
        name="institucional_problematicas"
    ),

    path(
        "institucional/visitas/",
        views.institucional_visitas,
        name="institucional_visitas"
    ),

    path(
        "institucional/acompanhamento/",
        views.institucional_acompanhamento,
        name="institucional_acompanhamento"
    ),

]