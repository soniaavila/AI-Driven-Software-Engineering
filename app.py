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
    "#E9F2FF",
    "#E7F5FF",
    "#E8F4F8",
    "#EDF5E9",
    "#FFF4E5",
    "#FFF0F0",
    "#F3EFFF",
    "#F7F0E8",
    "#EAF7F1",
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

    st.subheader("Painel inicial")
    coluna_abertas, coluna_andamento, coluna_concluidas = st.columns(3)

    coluna_abertas.metric("Demandas abertas", abertas)
    coluna_andamento.metric("Em andamento", em_andamento)
    coluna_concluidas.metric("Concluídas", concluidas)


def cadastrar_demanda():
    st.subheader("Cadastrar demanda")

    with st.form("form_cadastro_demanda", clear_on_submit=True):
        titulo = st.text_input("Título")
        descricao = st.text_area("Descrição")
        cadastrar = st.form_submit_button("Cadastrar demanda")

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
        "Avançar",
        key=f"avancar_demanda_{demanda['id']}",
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


def aplicar_estilos_kanban():
    st.markdown(
        """
        <style>
        .st-key-kanban_board {
            overflow-x: auto;
            padding: 0.25rem 0.25rem 1rem;
        }

        .st-key-kanban_board [data-testid="stHorizontalBlock"] {
            display: flex;
            flex-wrap: nowrap;
            width: max-content;
            min-width: 100%;
            gap: 0.75rem;
        }

        .st-key-kanban_board [data-testid="stColumn"] {
            flex: 0 0 260px !important;
            width: 260px !important;
            min-width: 260px !important;
            padding: 0.75rem;
            background: #F4F5F7;
            border: 1px solid #DFE1E6;
            border-radius: 12px;
        }

        .st-key-kanban_board [data-testid="stVerticalBlockBorderWrapper"] {
            width: 100%;
            background: #FFFFFF;
            border: 1px solid #DFE1E6;
            border-radius: 10px;
            box-shadow: 0 2px 5px rgba(9, 30, 66, 0.12);
        }

        .st-key-kanban_board [data-testid="stButton"] {
            width: 100%;
        }

        .st-key-kanban_board [data-testid="stButton"] button {
            width: 100%;
            border-radius: 8px;
            border-color: #4C9AFF;
            color: #0747A6;
            background: #FFFFFF;
        }

        .st-key-kanban_board [data-testid="stButton"] button:hover {
            border-color: #0747A6;
            background: #DEEBFF;
            color: #0747A6;
        }

        .kanban-column-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 0.5rem;
            margin-bottom: 0.75rem;
            padding: 0.65rem 0.75rem;
            border-radius: 8px;
            color: #172B4D;
            font-weight: 700;
        }

        .kanban-column-count {
            min-width: 1.75rem;
            padding: 0.15rem 0.45rem;
            border-radius: 999px;
            background: rgba(255, 255, 255, 0.9);
            text-align: center;
            font-size: 0.78rem;
            font-weight: 700;
        }

        .kanban-card-title {
            margin-bottom: 0.45rem;
            color: #172B4D;
            font-size: 1rem;
            font-weight: 700;
            line-height: 1.35;
            overflow-wrap: anywhere;
        }

        .kanban-card-description {
            margin-bottom: 0.65rem;
            color: #44546F;
            font-size: 0.88rem;
            line-height: 1.45;
            overflow-wrap: anywhere;
        }

        .kanban-card-status {
            margin-bottom: 0.65rem;
            color: #5E6C84;
            font-size: 0.78rem;
            font-weight: 600;
        }

        .st-key-kanban_board::-webkit-scrollbar {
            height: 10px;
        }

        .st-key-kanban_board::-webkit-scrollbar-thumb {
            background: #C1C7D0;
            border-radius: 999px;
        }

        .st-key-kanban_board::-webkit-scrollbar-track {
            background: #EBECF0;
            border-radius: 999px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def exibir_quadro_kanban():
    st.subheader("Quadro Kanban")
    st.caption("Cada demanda avança somente para a próxima etapa.")

    if not st.session_state.demandas:
        st.info("Nenhuma demanda cadastrada nesta sessão.")

    aplicar_estilos_kanban()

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
                        f'style="background: {CORES_COLUNAS[indice]}">'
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

    st.title("Conecta – Colaboração Inteligente")
    st.write(
        "Acompanhe demandas de TI desde o Backlog até o Deploy "
        "em um fluxo organizado por etapas."
    )

    exibir_painel(st.session_state.demandas)
    st.divider()
    cadastrar_demanda()
    st.divider()
    exibir_quadro_kanban()


if __name__ == "__main__":
    main()