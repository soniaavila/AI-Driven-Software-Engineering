from html import escape

import streamlit as st

from regras import validar_mudanca_status


ETAPAS = (
    "Backlog",
    "Discovery",
    "Planejamento",
    "Desenvolvimento",
    "Code Review",
    "Testes",
    "Homologação",
    "Pronto para publicar",
    "Deploy",
)

CORES_COLUNAS = (
    "#EAF1FF",
    "#E7F5FA",
    "#F0EDFF",
    "#E8F5EC",
    "#FFF3E3",
    "#FDECEF",
    "#F2ECFF",
    "#F9F0E5",
    "#E7F5EF",
)

CORES_DESTAQUE_COLUNAS = (
    "#4C7DDF",
    "#2589A6",
    "#7866C7",
    "#3D9360",
    "#D58A25",
    "#CC5B69",
    "#8B64C8",
    "#B47B3C",
    "#3B9270",
)


def inicializar_estado():
    if "demandas" not in st.session_state:
        st.session_state.demandas = []


def obter_indicadores(demandas):
    abertas = sum(demanda["status"] == "Backlog" for demanda in demandas)
    concluidas = sum(demanda["status"] == "Deploy" for demanda in demandas)
    em_andamento = len(demandas) - abertas - concluidas
    return abertas, em_andamento, concluidas


def exibir_painel(demandas):
    abertas, em_andamento, concluidas = obter_indicadores(demandas)

    st.subheader("Visão geral")
    coluna_abertas, coluna_andamento, coluna_concluidas = st.columns(3, gap="medium")

    with coluna_abertas:
        with st.container(border=True, key="indicador_abertas"):
            st.metric("Demandas abertas", abertas)

    with coluna_andamento:
        with st.container(border=True, key="indicador_andamento"):
            st.metric("Em andamento", em_andamento)

    with coluna_concluidas:
        with st.container(border=True, key="indicador_concluidas"):
            st.metric("Concluídas", concluidas)


def cadastrar_demanda():
    st.subheader("Nova demanda")
    st.caption("Registre uma solicitação para acompanhar sua evolução no quadro.")

    with st.container(border=True, key="painel_cadastro"):
        with st.form("form_cadastro_demanda", clear_on_submit=True):
            titulo = st.text_input("Título")
            descricao = st.text_area("Descrição")
            cadastrar = st.form_submit_button(
                "Cadastrar demanda",
                type="primary",
            )

    if cadastrar:
        titulo = titulo.strip()
        descricao = descricao.strip()

        if not titulo or not descricao:
            st.warning("Informe o título e a descrição da demanda.")
            return

        nova_demanda = {
            "id": len(st.session_state.demandas) + 1,
            "titulo": titulo,
            "descricao": descricao,
            "status": "Backlog",
        }
        st.session_state.demandas.append(nova_demanda)
        st.success("Demanda cadastrada com sucesso.")
        st.rerun()


def avancar_demanda(demanda):
    indice_atual = ETAPAS.index(demanda["status"])

    if indice_atual == len(ETAPAS) - 1:
        st.caption("Esta demanda já chegou ao status Deploy.")
        return

    novo_status = ETAPAS[indice_atual + 1]

    if st.button(
        f"Avançar para {novo_status}",
        key=f"avancar_demanda_{demanda['id']}",
        type="primary",
    ):
        if validar_mudanca_status(demanda["status"], novo_status):
            demanda["status"] = novo_status
            st.success(f"Demanda avançada para {novo_status}.")
            st.rerun()
        else:
            st.error("A mudança de status não é permitida.")


def criar_resumo_descricao(descricao, limite=90):
    descricao = descricao.replace("\n", " ").strip()
    if len(descricao) <= limite:
        return descricao
    return f"{descricao[:limite].rstrip()}..."


def aplicar_estilos_interface():
    st.markdown(
        """
        <style>
        .main .block-container {
            max-width: 1560px;
            padding-top: 2rem;
            padding-bottom: 3rem;
        }

        .main h2 {
            margin-top: 1.5rem;
            color: #172B4D;
            font-weight: 700;
            letter-spacing: -0.02em;
        }

        .conecta-hero {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 1.5rem;
            margin-bottom: 1.75rem;
            padding: 1.75rem 2rem;
            border: 1px solid rgba(255, 255, 255, 0.14);
            border-radius: 18px;
            background: linear-gradient(118deg, #102A43 0%, #174EA6 100%);
            box-shadow: 0 12px 30px rgba(16, 42, 67, 0.16);
            color: #FFFFFF;
        }

        .conecta-hero-main {
            display: flex;
            align-items: center;
            gap: 1rem;
        }

        .conecta-brand-mark {
            display: grid;
            width: 3.25rem;
            height: 3.25rem;
            flex: 0 0 3.25rem;
            place-items: center;
            border: 1px solid rgba(255, 255, 255, 0.28);
            border-radius: 14px;
            background: rgba(255, 255, 255, 0.13);
            color: #FFFFFF;
            font-size: 1.5rem;
            font-weight: 800;
        }

        .conecta-eyebrow {
            margin-bottom: 0.25rem;
            color: #C6D9FF;
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.12em;
            text-transform: uppercase;
        }

        .conecta-hero h1 {
            margin: 0;
            color: #FFFFFF;
            font-size: clamp(1.7rem, 3vw, 2.25rem);
            font-weight: 750;
            letter-spacing: -0.035em;
            line-height: 1.15;
        }

        .conecta-hero p {
            margin: 0.45rem 0 0;
            color: #E1EAFA;
            font-size: 0.96rem;
            line-height: 1.5;
        }

        .conecta-hero-badge {
            display: inline-flex;
            align-items: center;
            gap: 0.55rem;
            flex: 0 0 auto;
            padding: 0.55rem 0.8rem;
            border: 1px solid rgba(255, 255, 255, 0.22);
            border-radius: 999px;
            background: rgba(255, 255, 255, 0.1);
            color: #F4F7FF;
            font-size: 0.8rem;
            font-weight: 600;
        }

        .conecta-hero-dot {
            width: 0.55rem;
            height: 0.55rem;
            border-radius: 50%;
            background: #61D095;
            box-shadow: 0 0 0 3px rgba(97, 208, 149, 0.16);
        }

        .st-key-indicador_abertas [data-testid="stVerticalBlockBorderWrapper"],
        .st-key-indicador_andamento [data-testid="stVerticalBlockBorderWrapper"],
        .st-key-indicador_concluidas [data-testid="stVerticalBlockBorderWrapper"] {
            min-height: 112px;
            padding: 0.35rem 0.35rem 0.15rem;
            border: 1px solid #E1E6EF;
            border-radius: 14px;
            background: #FFFFFF;
            box-shadow: 0 3px 10px rgba(9, 30, 66, 0.045);
        }

        .st-key-indicador_abertas [data-testid="stVerticalBlockBorderWrapper"] {
            border-left: 4px solid #4C7DDF;
        }

        .st-key-indicador_andamento [data-testid="stVerticalBlockBorderWrapper"] {
            border-left: 4px solid #D58A25;
        }

        .st-key-indicador_concluidas [data-testid="stVerticalBlockBorderWrapper"] {
            border-left: 4px solid #3B9270;
        }

        [data-testid="stMetricLabel"] {
            color: #5E6C84;
            font-size: 0.88rem;
            font-weight: 600;
        }

        [data-testid="stMetricValue"] {
            color: #172B4D;
            font-size: 2rem;
            font-weight: 750;
        }

        .st-key-painel_cadastro [data-testid="stVerticalBlockBorderWrapper"] {
            padding: 0.85rem 1rem 0.5rem;
            border: 1px solid #E1E6EF;
            border-radius: 14px;
            background: #FFFFFF;
            box-shadow: 0 3px 10px rgba(9, 30, 66, 0.04);
        }

        .st-key-painel_cadastro input,
        .st-key-painel_cadastro textarea {
            border-radius: 8px;
        }

        [data-testid="stFormSubmitButton"] button,
        [data-testid="stBaseButton-primary"] {
            min-height: 2.55rem;
            border-radius: 8px;
            font-weight: 650;
            transition: background-color 120ms ease, box-shadow 120ms ease;
        }

        [data-testid="stFormSubmitButton"] button:hover,
        [data-testid="stBaseButton-primary"]:hover {
            box-shadow: 0 4px 10px rgba(23, 105, 224, 0.2);
        }

        .st-key-kanban_board {
            overflow-x: auto;
            padding: 0.5rem 0.15rem 1rem;
        }

        .st-key-kanban_board [data-testid="stHorizontalBlock"] {
            display: flex;
            flex-wrap: nowrap;
            width: max-content;
            min-width: 100%;
            gap: 0.9rem;
        }

        .st-key-kanban_board [data-testid="stColumn"] {
            flex: 0 0 280px !important;
            width: 280px !important;
            min-width: 280px !important;
            padding: 0.85rem;
            border: 1px solid #E1E4E8;
            border-radius: 14px;
            background: #F1F2F4;
        }

        .st-key-kanban_board [data-testid="stVerticalBlockBorderWrapper"] {
            width: 100%;
            background: #FFFFFF;
            border: 1px solid #E4E8EF;
            border-radius: 11px;
            box-shadow: 0 3px 8px rgba(9, 30, 66, 0.07);
        }

        .st-key-kanban_board [data-testid="stVerticalBlockBorderWrapper"] {
            margin-bottom: 0.7rem;
            transition: box-shadow 140ms ease, transform 140ms ease;
        }

        .st-key-kanban_board [data-testid="stVerticalBlockBorderWrapper"]:hover {
            transform: translateY(-2px);
            box-shadow: 0 7px 14px rgba(9, 30, 66, 0.11);
        }

        .st-key-kanban_board [data-testid="stButton"] {
            width: 100%;
        }

        .st-key-kanban_board [data-testid="stButton"] button {
            width: 100%;
            min-height: 2.4rem;
            border: 1px solid #B8CCF2;
            border-radius: 8px;
            color: #174EA6;
            background: #FFFFFF;
            font-size: 0.82rem;
            font-weight: 650;
            transition: background-color 120ms ease, border-color 120ms ease;
        }

        .st-key-kanban_board [data-testid="stButton"] button:hover {
            border-color: #4C7DDF;
            background: #EAF1FF;
            color: #123D82;
        }

        .st-key-kanban_board [data-testid="stButton"] [data-testid="stBaseButton-primary"] {
            border-color: #1769E0;
            background: #1769E0;
            color: #FFFFFF;
        }

        .st-key-kanban_board [data-testid="stButton"] [data-testid="stBaseButton-primary"]:hover {
            border-color: #1256B3;
            background: #1256B3;
            color: #FFFFFF;
        }

        .kanban-column-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 0.5rem;
            margin-bottom: 0.85rem;
            padding: 0.7rem 0.75rem;
            border-radius: 9px;
            color: #172B4D;
            font-weight: 700;
        }

        .kanban-column-count {
            min-width: 1.9rem;
            padding: 0.15rem 0.45rem;
            border-radius: 999px;
            background: rgba(255, 255, 255, 0.82);
            color: #344563;
            text-align: center;
            font-size: 0.78rem;
            font-weight: 700;
        }

        .kanban-card-meta {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 0.5rem;
            margin-bottom: 0.55rem;
        }

        .kanban-card-id {
            color: #6B778C;
            font-size: 0.73rem;
            font-weight: 700;
            letter-spacing: 0.03em;
        }

        .kanban-card-title {
            margin-bottom: 0.5rem;
            color: #172B4D;
            font-size: 0.96rem;
            font-weight: 700;
            line-height: 1.4;
            overflow-wrap: anywhere;
        }

        .kanban-card-description {
            margin-bottom: 0.75rem;
            color: #44546F;
            font-size: 0.88rem;
            line-height: 1.5;
            overflow-wrap: anywhere;
        }

        .kanban-card-status {
            display: inline-block;
            margin-bottom: 0.65rem;
            padding: 0.2rem 0.55rem;
            border: 1px solid #DCE5F5;
            border-radius: 999px;
            background: #F3F6FB;
            color: #44546F;
            font-size: 0.74rem;
            font-weight: 600;
        }

        .st-key-kanban_board::-webkit-scrollbar {
            height: 11px;
        }

        .st-key-kanban_board::-webkit-scrollbar-thumb {
            background: #B8C2D1;
            border-radius: 999px;
        }

        .st-key-kanban_board::-webkit-scrollbar-track {
            background: #E8EBF0;
            border-radius: 999px;
        }

        @media (max-width: 640px) {
            .main .block-container {
                padding-top: 1rem;
            }

            .conecta-hero {
                align-items: flex-start;
                flex-direction: column;
                padding: 1.35rem;
            }

            .conecta-hero p {
                font-size: 0.88rem;
            }

            .st-key-indicador_abertas [data-testid="stVerticalBlockBorderWrapper"],
            .st-key-indicador_andamento [data-testid="stVerticalBlockBorderWrapper"],
            .st-key-indicador_concluidas [data-testid="stVerticalBlockBorderWrapper"] {
                min-height: 96px;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def exibir_cabecalho():
    st.markdown(
        """
        <header class="conecta-hero">
            <div class="conecta-hero-main">
                <div class="conecta-brand-mark">C</div>
                <div>
                    <div class="conecta-eyebrow">Gestão de demandas de TI</div>
                    <h1>Conecta</h1>
                    <p>Acompanhe demandas do Backlog ao Deploy em um fluxo claro e colaborativo.</p>
                </div>
            </div>
            <div class="conecta-hero-badge">
                <span class="conecta-hero-dot"></span>
                Fluxo de trabalho ativo
            </div>
        </header>
        """,
        unsafe_allow_html=True,
    )


def exibir_quadro_kanban():
    st.subheader("Quadro de demandas")
    st.caption("Cada demanda avança somente para a próxima etapa.")

    if not st.session_state.demandas:
        st.info("Nenhuma demanda cadastrada nesta sessão.")

    with st.container(key="kanban_board"):
        colunas = st.columns(len(ETAPAS), gap="small")

        for indice, etapa in enumerate(ETAPAS):
            demandas_etapa = [
                demanda
                for demanda in st.session_state.demandas
                if demanda["status"] == etapa
            ]

            with colunas[indice]:
                st.markdown(
                    (
                        '<div class="kanban-column-header" '
                        f'style="background: {CORES_COLUNAS[indice]}; '
                        f'border-top: 3px solid {CORES_DESTAQUE_COLUNAS[indice]}">'
                        f"<span>{escape(etapa)}</span>"
                        '<span class="kanban-column-count">'
                        f"{len(demandas_etapa)}"
                        "</span>"
                        "</div>"
                    ),
                    unsafe_allow_html=True,
                )

                for demanda in demandas_etapa:
                    with st.container(border=True):
                        st.markdown(
                            (
                                '<div class="kanban-card-meta">'
                                '<span class="kanban-card-id">'
                                f"#{escape(str(demanda['id']))}"
                                "</span>"
                                "</div>"
                            ),
                            unsafe_allow_html=True,
                        )
                        st.markdown(
                            (
                                '<div class="kanban-card-title">'
                                f"{escape(demanda['titulo'])}"
                                "</div>"
                            ),
                            unsafe_allow_html=True,
                        )
                        st.markdown(
                            (
                                '<div class="kanban-card-description">'
                                f"{escape(criar_resumo_descricao(demanda['descricao']))}"
                                "</div>"
                            ),
                            unsafe_allow_html=True,
                        )
                        st.markdown(
                            (
                                '<div class="kanban-card-status">'
                                f"Status: {escape(demanda['status'])}"
                                "</div>"
                            ),
                            unsafe_allow_html=True,
                        )
                        avancar_demanda(demanda)


def main():
    st.set_page_config(
        page_title="Conecta – Colaboração Inteligente",
        page_icon="🔗",
        layout="wide",
    )

    inicializar_estado()
    aplicar_estilos_interface()

    exibir_cabecalho()

    exibir_painel(st.session_state.demandas)
    st.divider()
    cadastrar_demanda()
    st.divider()
    exibir_quadro_kanban()


if __name__ == "__main__":
    main()