
/* ==============================================
   DASHBOARD DO COORDENADOR - RECOM
   ============================================== */

"use strict";

document.addEventListener("DOMContentLoaded", function () {

    configurarFiltroPeriodo();
    configurarCoberturaEscolar();
    inicializarGraficos();

});


/* ==============================================
   IDENTIDADE VISUAL
   ============================================== */

const CORES_RECOM = {

    azul: "#092B49",
    azulMedio: "#245578",
    azulClaro: "#6088A5",

    dourado: "#B78B32",
    douradoClaro: "#E5BD64",

    verde: "#43866C",
    vermelho: "#B85C5C",
    cinza: "#94A3B8",

    texto: "#5C6670",
    grade: "#E5E9EE",
    branco: "#FFFFFF"

};


const PALETA_GRAFICOS = [

    "#092B49",
    "#B78B32",
    "#245578",
    "#E5BD64",
    "#43866C",
    "#6088A5",
    "#94A3B8",
    "#B85C5C",
    "#7C789B"

];


const formatadorNumerico = new Intl.NumberFormat(
    "pt-BR"
);


/* ==============================================
   FILTRO DE PERÍODO
   ============================================== */

function configurarFiltroPeriodo() {

    const selectPeriodo = document.getElementById(
        "periodo"
    );

    const camposPersonalizados = document.querySelectorAll(
        ".recom-custom-date"
    );

    const dataInicio = document.getElementById(
        "data_inicio"
    );

    const dataFim = document.getElementById(
        "data_fim"
    );

    const formulario = document.getElementById(
        "formFiltroDashboard"
    );

    if (
        !selectPeriodo ||
        !dataInicio ||
        !dataFim ||
        !formulario
    ) {
        return;
    }


    /* Exibir ou ocultar as datas personalizadas */

    function atualizarCampos() {

        const personalizado =
            selectPeriodo.value === "personalizado";

        camposPersonalizados.forEach(function (campo) {

            campo.classList.toggle(
                "d-none",
                !personalizado
            );

        });

        dataInicio.disabled = !personalizado;
        dataFim.disabled = !personalizado;

        dataInicio.required = personalizado;
        dataFim.required = personalizado;

        dataFim.setCustomValidity("");

        atualizarLimitesDatas();

    }


    /* Impedir períodos com datas invertidas */

    function atualizarLimitesDatas() {

        if (dataInicio.value) {

            dataFim.min = dataInicio.value;

        } else {

            dataFim.removeAttribute("min");

        }

        if (dataFim.value) {

            dataInicio.max = dataFim.value;

        } else {

            dataInicio.removeAttribute("max");

        }

    }


    /* Validar o período selecionado */

    function validarPeriodo() {

        dataFim.setCustomValidity("");

        if (
            selectPeriodo.value !== "personalizado"
        ) {
            return true;
        }

        if (
            !dataInicio.value ||
            !dataFim.value
        ) {
            return false;
        }

        if (dataInicio.value > dataFim.value) {

            dataFim.setCustomValidity(
                "A data final não pode ser anterior à data inicial."
            );

            return false;

        }

        return true;

    }


    /* Eventos do filtro */

    selectPeriodo.addEventListener(
        "change",
        atualizarCampos
    );

    dataInicio.addEventListener("change", function () {

        atualizarLimitesDatas();
        validarPeriodo();

    });

    dataFim.addEventListener("change", function () {

        atualizarLimitesDatas();
        validarPeriodo();

    });

    formulario.addEventListener("submit", function (event) {

        if (!validarPeriodo()) {

            event.preventDefault();
            formulario.reportValidity();

        }

    });


    /* Configuração inicial */

    atualizarCampos();

}


/* ==============================================
   COBERTURA ESCOLAR
   ============================================== */

function configurarCoberturaEscolar() {

    const barra = document.getElementById(
        "barraCoberturaEscolar"
    );

    if (!barra) {
        return;
    }

    const valor = String(
        barra.dataset.percentual || "0"
    ).replace(",", ".");

    let percentual = Number(valor);

    if (!Number.isFinite(percentual)) {
        percentual = 0;
    }

    percentual = Math.max(
        0,
        Math.min(100, percentual)
    );

    const progresso = barra.closest(
        '[role="progressbar"]'
    );

    if (progresso) {

        progresso.setAttribute(
            "aria-valuenow",
            percentual
        );

    }

    requestAnimationFrame(function () {

        barra.style.width = `${percentual}%`;

    });

}


/* ==============================================
   CARREGAR DADOS ENVIADOS PELO DJANGO
   ============================================== */

function carregarDadosGraficos() {

    const elemento = document.getElementById(
        "dados-graficos-dashboard"
    );

    if (!elemento) {

        console.warn(
            "Dados estatísticos do dashboard não encontrados."
        );

        return null;

    }

    try {

        const dados = JSON.parse(
            elemento.textContent
        );

        if (
            !dados ||
            typeof dados !== "object"
        ) {
            return null;
        }

        return dados;

    } catch (erro) {

        console.error(
            "Erro ao carregar os dados do dashboard:",
            erro
        );

        return null;

    }

}


/* ==============================================
   VALIDAR DADOS DOS GRÁFICOS
   ============================================== */

function dadosValidos(dados) {

    return (

        dados &&

        Array.isArray(dados.labels) &&

        Array.isArray(dados.valores) &&

        dados.labels.length > 0 &&

        dados.labels.length === dados.valores.length &&

        dados.valores.every(function (valor) {

            return (
                typeof valor === "number" &&
                Number.isFinite(valor) &&
                valor >= 0
            );

        })

    );

}


/* ==============================================
   FORMATAR NÚMEROS
   ============================================== */

function formatarNumero(valor) {

    return formatadorNumerico.format(valor);

}


/* ==============================================
   GERAR CORES
   ============================================== */

function gerarCores(quantidade) {

    return Array.from(

        { length: quantidade },

        function (_, indice) {

            return PALETA_GRAFICOS[
                indice % PALETA_GRAFICOS.length
            ];

        }

    );

}


/* ==============================================
   DESTACAR OS MAIORES VALORES
   ============================================== */

function destacarMaiorValor(valores) {

    const maiorValor = Math.max(...valores);

    return valores.map(function (valor) {

        if (
            maiorValor > 0 &&
            valor === maiorValor
        ) {

            return CORES_RECOM.dourado;

        }

        return CORES_RECOM.azul;

    });

}


/* ==============================================
   CONFIGURAÇÕES GERAIS DO CHART.JS
   ============================================== */

function configurarChartJS() {

    Chart.defaults.font.family =

        'system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif';

    Chart.defaults.font.size = 12;

    Chart.defaults.color = CORES_RECOM.texto;

}


/* ==============================================
   PLUGIN PARA EXIBIR VALORES NAS BARRAS
   ============================================== */

const pluginValoresBarras = {

    id: "recomValoresBarras",

    afterDatasetsDraw(chart) {

        const contexto = chart.ctx;

        const horizontal =
            chart.options.indexAxis === "y";

        contexto.save();

        contexto.font =

            "600 11px system-ui, sans-serif";

        contexto.fillStyle = CORES_RECOM.azul;

        chart.data.datasets.forEach(

            function (dataset, indiceDataset) {

                if (
                    !chart.isDatasetVisible(indiceDataset)
                ) {
                    return;
                }

                const meta = chart.getDatasetMeta(
                    indiceDataset
                );

                meta.data.forEach(

                    function (barra, indice) {

                        const valor = dataset.data[indice];

                        if (
                            !Number.isFinite(valor) ||
                            valor <= 0
                        ) {
                            return;
                        }

                        const posicao = barra.tooltipPosition();

                        const texto = formatarNumero(valor);

                        if (horizontal) {

                            contexto.textAlign = "left";
                            contexto.textBaseline = "middle";

                            contexto.fillText(

                                texto,

                                posicao.x + 7,

                                posicao.y

                            );

                        } else {

                            contexto.textAlign = "center";
                            contexto.textBaseline = "bottom";

                            contexto.fillText(

                                texto,

                                posicao.x,

                                posicao.y - 5

                            );

                        }

                    }

                );

            }

        );

        contexto.restore();

    }

};


/* ==============================================
   OPÇÕES PADRÃO DOS GRÁFICOS
   ============================================== */

function opcoesGrafico(horizontal, unidade) {

    const reduzirAnimacoes = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    ).matches;

    const eixoNumerico = {

        beginAtZero: true,

        grace: "15%",

        border: {
            display: false
        },

        grid: {

            color: CORES_RECOM.grade,

            drawTicks: false

        },

        ticks: {

            precision: 0,

            maxTicksLimit: 6,

            padding: 8,

            callback: function (valor) {

                return formatarNumero(valor);

            }

        }

    };


    const eixoCategorias = {

        border: {
            display: false
        },

        grid: {
            display: false
        },

        ticks: {

            autoSkip: false,

            padding: 8,

            font: {
                size: 11
            },

            maxRotation: 0,

            minRotation: 0

        }

    };


    return {

        responsive: true,

        maintainAspectRatio: false,

        indexAxis: horizontal ? "y" : "x",

        animation: reduzirAnimacoes
            ? false
            : {
                duration: 600
            },

        layout: {

            padding: {

                top: 20,

                right: horizontal ? 35 : 10,

                bottom: 5,

                left: 5

            }

        },

        interaction: {

            mode: "nearest",

            intersect: true

        },

        plugins: {

            legend: {
                display: false
            },

            tooltip: {

                enabled: true,

                backgroundColor: CORES_RECOM.azul,

                titleColor: CORES_RECOM.branco,

                bodyColor: CORES_RECOM.branco,

                padding: 12,

                cornerRadius: 7,

                displayColors: false,

                callbacks: {

                    label: function (contexto) {

                        const valor = contexto.raw;

                        return (

                            formatarNumero(valor) +

                            " " +

                            unidade

                        );

                    }

                }

            }

        },

        scales: {

            x: horizontal
                ? eixoNumerico
                : eixoCategorias,

            y: horizontal
                ? eixoCategorias
                : eixoNumerico

        }

    };

}


/* ==============================================
   MENSAGEM DE INDISPONIBILIDADE DO GRÁFICO
   ============================================== */

function exibirMensagemGrafico(canvas, mensagem) {

    if (!canvas) {
        return;
    }

    const container = canvas.closest(
        ".recom-chart-container"
    );

    if (!container) {
        return;
    }

    const aviso = document.createElement("div");

    aviso.className = "recom-chart-empty";

    const icone = document.createElement("i");

    icone.className = "bi bi-bar-chart";

    icone.setAttribute("aria-hidden", "true");

    const texto = document.createElement("p");

    texto.textContent = mensagem;

    aviso.appendChild(icone);
    aviso.appendChild(texto);

    container.replaceWith(aviso);

}


/* ==============================================
   FUNÇÃO GENÉRICA PARA CRIAR GRÁFICOS
   ============================================== */

function criarGraficoBarras(configuracao) {

    const canvas = document.getElementById(
        configuracao.id
    );

    if (!canvas) {
        return;
    }

    if (!dadosValidos(configuracao.dados)) {

        exibirMensagemGrafico(

            canvas,

            "Nenhum dado disponível para exibição."

        );

        return;

    }

    try {

        const graficoExistente = Chart.getChart(canvas);

        if (graficoExistente) {

            graficoExistente.destroy();

        }

        new Chart(canvas, {

            type: "bar",

            data: {

                labels: configuracao.dados.labels,

                datasets: [

                    {

                        label: configuracao.titulo,

                        data: configuracao.dados.valores,

                        backgroundColor: configuracao.cores,

                        borderWidth: 0,

                        borderRadius: 5,

                        borderSkipped: false,

                        maxBarThickness:

                            configuracao.horizontal
                                ? 28
                                : 42,

                        categoryPercentage: 0.75,

                        barPercentage: 0.85

                    }

                ]

            },

            options: opcoesGrafico(

                configuracao.horizontal,

                configuracao.unidade

            ),

            plugins: [

                pluginValoresBarras

            ]

        });

    } catch (erro) {

        console.error(

            "Erro ao criar gráfico:",

            configuracao.id,

            erro

        );

        exibirMensagemGrafico(

            canvas,

            "Não foi possível carregar este gráfico."

        );

    }

}


/* ==============================================
   GRÁFICO 01 - ESCOLAS POR POLO
   ============================================== */

function criarGraficoEscolasPorPolo(dados) {

    if (!dadosValidos(dados)) {
        return;
    }

    criarGraficoBarras({

        id: "graficoEscolasPorPolo",

        titulo: "Escolas ativas",

        dados: dados,

        horizontal: false,

        unidade: "escola(s)",

        cores: gerarCores(
            dados.labels.length
        )

    });

}


/* ==============================================
   GRÁFICO 02 - PRINCIPAIS PROBLEMÁTICAS
   ============================================== */

function criarGraficoProblematicas(dados) {

    if (!dadosValidos(dados)) {
        return;
    }

    criarGraficoBarras({

        id: "graficoProblematicas",

        titulo: "Problemáticas registradas",

        dados: dados,

        horizontal: true,

        unidade: "registro(s)",

        cores: [

            CORES_RECOM.dourado,

            CORES_RECOM.azul,

            CORES_RECOM.azulMedio,

            CORES_RECOM.azulClaro,

            CORES_RECOM.cinza

        ]

    });

}


/* ==============================================
   GRÁFICO 03 - VISITAS POR EQUIPE
   ============================================== */

function criarGraficoVisitasPorEquipe(dados) {

    if (!dadosValidos(dados)) {
        return;
    }

    /* Abreviar os nomes para evitar poluição visual */

    const labels = dados.labels.map(

        function (label) {

            if (
                label.toLowerCase().includes("extra")
            ) {

                return "Extra";

            }

            return label.replace(/^Equipe\s+/i, "");

        }

    );

    const dadosEquipes = {

        labels: labels,

        valores: dados.valores

    };

    criarGraficoBarras({

        id: "graficoVisitasPorEquipe",

        titulo: "Visitas por equipe",

        dados: dadosEquipes,

        horizontal: false,

        unidade: "visita(s)",

        cores: destacarMaiorValor(
            dados.valores
        )

    });

}


/* ==============================================
   GRÁFICO 04 - BAIRROS MAIS VISITADOS
   ============================================== */

function criarGraficoVisitasPorBairro(dados) {

    if (!dadosValidos(dados)) {
        return;
    }

    criarGraficoBarras({

        id: "graficoVisitasPorBairro",

        titulo: "Visitas por bairro",

        dados: dados,

        horizontal: true,

        unidade: "visita(s)",

        cores: destacarMaiorValor(
            dados.valores
        )

    });

}


/* ==============================================
   INICIALIZAR TODOS OS GRÁFICOS
   ============================================== */

function inicializarGraficos() {

    /* Verificar se o Chart.js foi carregado */

    if (typeof Chart === "undefined") {

        console.error(
            "A biblioteca Chart.js não foi carregada."
        );

        document.querySelectorAll(
            ".recom-chart-container canvas"
        ).forEach(function (canvas) {

            exibirMensagemGrafico(

                canvas,

                "Gráfico temporariamente indisponível."

            );

        });

        return;

    }


    /* Obter os dados do Django */

    const dados = carregarDadosGraficos();

    if (!dados) {

        document.querySelectorAll(
            ".recom-chart-container canvas"
        ).forEach(function (canvas) {

            exibirMensagemGrafico(

                canvas,

                "Dados estatísticos indisponíveis."

            );

        });

        return;

    }


    /* Aplicar configurações gerais */

    configurarChartJS();


    /* Escolas por polo */

    criarGraficoEscolasPorPolo(
        dados.escolas_por_polo
    );


    /* Principais problemáticas */

    criarGraficoProblematicas(
        dados.problematicas_por_tipo
    );


    /* Visitas por equipe */

    criarGraficoVisitasPorEquipe(
        dados.visitas_por_equipe
    );


    /* Bairros mais visitados */

    criarGraficoVisitasPorBairro(
        dados.visitas_por_bairro
    );

}
