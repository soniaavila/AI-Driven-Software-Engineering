from html import escape

import streamlit as st

import database
from regras import (
    validar_dados_bug,
    validar_devolucao_testes,
    validar_mudanca_status,
)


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
    """Inicializa o banco e carrega as demandas no estado da sessão.

    Na primeira execução, tenta migrar demandas que ainda existam apenas na
    sessão do Streamlit. Depois, consulta o SQLite e atualiza o quadro.
    """
    try:
        database.inicializar_banco()

        if not st.session_state.get("_demandas_migradas_para_sqlite", False):
            if "demandas" in st.session_state:
                try:
                    database.migrar_demandas(st.session_state.demandas)
                except database.MigrationConflictError as exc:
                    st.session_state["_conflito_migracao_demandas"] = str(exc)
            st.session_state["_demandas_migradas_para_sqlite"] = True

        st.session_state.demandas = database.listar_demandas()
    except database.DatabaseError as exc:
        st.error(
            "Não foi possível carregar ou migrar as demandas. "
            "Os dados da sessão foram preservados para resolução posterior. "
            f"Detalhes: {exc}"
        )
        st.stop()


def exibir_recuperacao_demandas():
    """Mostra demandas preservadas quando houve conflito na migração.

    Permite revisar os registros pendentes e recuperá-los sem sobrescrever
    demandas já existentes no banco.
    """
    try:
        pendentes = database.listar_demandas_migracao_pendente()
    except database.DatabaseError as exc:
        st.error(f"Não foi possível consultar as demandas pendentes: {exc}")
        return

    resultado = st.session_state.pop("_resultado_recuperacao_demandas", None)
    if resultado is not None:
        if resultado:
            st.success(f"{len(resultado)} demanda(s) recuperada(s) do SQLite.")
            st.table(
                [
                    {
                        "ID legado": item["id_legado"],
                        "ID atual": item["id_recuperada"],
                        "Resultado": (
                            "ID original mantido"
                            if item["id_legado"] == item["id_recuperada"]
                            else "Novo ID gerado"
                        ),
                    }
                    for item in resultado
                ]
            )
        else:
            st.info("As pendências já haviam sido recuperadas em outra sessão.")

    if not pendentes:
        st.session_state.pop("_conflito_migracao_demandas", None)
        return

    mensagem_conflito = st.session_state.get("_conflito_migracao_demandas")
    if mensagem_conflito:
        st.warning(
            "Foi detectado um conflito durante a migração. "
            "Os registros foram preservados para revisão. "
            f"Detalhes: {mensagem_conflito}"
        )
    else:
        st.info("Há demandas preservadas aguardando recuperação.")

    with st.expander("Revisar demandas pendentes", expanded=True):
        st.caption(
            "A recuperação não altera registros existentes. "
            "IDs legados em conflito receberão um novo ID."
        )
        st.table(
            [
                {
                    "ID legado": demanda["id_legado"],
                    "Título": demanda["titulo"],
                    "Descrição": demanda["descricao"],
                    "Status": demanda["status"],
                }
                for demanda in pendentes
            ]
        )

        if st.button(
            "Recuperar demandas pendentes",
            key="recuperar_demandas_pendentes",
            type="primary",
        ):
            try:
                resultado = database.recuperar_demandas_migracao_pendente()
            except database.DatabaseError as exc:
                st.error(f"Não foi possível recuperar as demandas: {exc}")
                return

            st.session_state["_resultado_recuperacao_demandas"] = resultado
            try:
                st.session_state.demandas = database.listar_demandas()
            except database.DatabaseError as exc:
                st.error(
                    "As pendências foram processadas, mas não foi possível "
                    f"recarregar o quadro: {exc}"
                )
                st.stop()

            st.session_state.pop("_conflito_migracao_demandas", None)
            st.rerun()


def obter_indicadores(demandas):
    """Calcula os totais exibidos no painel de visão geral.

    Parâmetros:
        demandas: lista de demandas com o campo ``status``.

    Retorna:
        Uma tupla com demandas abertas, em andamento e concluídas.
    """
    abertas = sum(demanda["status"] == "Backlog" for demanda in demandas)
    concluidas = sum(demanda["status"] == "Deploy" for demanda in demandas)
    em_andamento = len(demandas) - abertas - concluidas
    return abertas, em_andamento, concluidas


def exibir_painel(demandas):
    """Exibe os indicadores de demandas abertas, em andamento e concluídas.

    Parâmetros:
        demandas: lista de demandas que será usada no cálculo dos indicadores.
    """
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
    """Renderiza o formulário de cadastro e persiste uma nova demanda.

    O formulário exige título e descrição. Uma nova demanda começa sempre na
    primeira etapa do fluxo, definida por ``ETAPAS[0]``.
    """
    st.subheader("Nova demanda")
    st.caption("Registre uma solicitação para acompanhar sua evolução no quadro.")

    if st.session_state.pop("_limpar_formulario_demanda", False):
        st.session_state["titulo_demanda"] = ""
        st.session_state["descricao_demanda"] = ""

    with st.container(border=True, key="painel_cadastro"):
        with st.form("form_cadastro_demanda", clear_on_submit=False):
            titulo = st.text_input("Título", key="titulo_demanda")
            descricao = st.text_area("Descrição", key="descricao_demanda")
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

        try:
            nova_demanda = database.criar_demanda(
                titulo,
                descricao,
                ETAPAS[0],
            )
        except database.DatabaseError as exc:
            st.error(f"Não foi possível salvar a demanda no banco: {exc}")
            return

        st.session_state.demandas.append(nova_demanda)
        st.session_state["_limpar_formulario_demanda"] = True
        st.success("Demanda cadastrada com sucesso.")
        st.rerun()


def avancar_demanda(demanda):
    """Exibe o botão de avanço e atualiza uma demanda para a próxima etapa.

    Parâmetros:
        demanda: dicionário com ``id`` e ``status`` da demanda atual.

    A validação mantém o avanço sequencial. Se outra sessão já tiver alterado
    a demanda, a atualização condicional é rejeitada e o quadro é recarregado.
    """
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
            try:
                atualizada = database.atualizar_status(
                    demanda["id"],
                    demanda["status"],
                    novo_status,
                )
            except database.DatabaseError as exc:
                st.error(f"Não foi possível salvar o novo status: {exc}")
                return

            if not atualizada:
                st.warning(
                    "Esta demanda foi atualizada em outra sessão. "
                    "O quadro será atualizado."
                )
                st.rerun()
            else:
                demanda["status"] = novo_status
                st.success(f"Demanda avançada para {novo_status}.")
                st.rerun()
        else:
            st.error("A mudança de status não é permitida.")


def reportar_bug(demanda):
    """Exibe o formulário de devolução para demandas em Testes.

    Parâmetros:
        demanda: dicionário com ``id`` e ``status`` da demanda atual.

    O título e a descrição são obrigatórios. A devolução é uma exceção ao
    fluxo normal: somente uma demanda em Testes pode voltar para
    Desenvolvimento.
    """
    if demanda["status"] != "Testes":
        return

    chave_formulario = f"_mostrar_form_bug_{demanda['id']}"
    if st.button(
        "Reportar bug / Devolver para correção",
        key=f"reportar_bug_{demanda['id']}",
        type="primary",
    ):
        st.session_state[chave_formulario] = True

    if not st.session_state.get(chave_formulario, False):
        return

    with st.form(f"form_bug_{demanda['id']}", clear_on_submit=True):
        titulo = st.text_input(
            "Título do bug",
            key=f"titulo_bug_{demanda['id']}",
        )
        descricao = st.text_area(
            "Descrição do bug",
            key=f"descricao_bug_{demanda['id']}",
        )
        enviar = st.form_submit_button(
            "Devolver para correção",
            type="primary",
        )

    if not enviar:
        return

    titulo = titulo.strip()
    descricao = descricao.strip()

    if not validar_dados_bug(titulo, descricao):
        st.warning("Informe o título e a descrição do bug.")
        return

    if not validar_devolucao_testes(demanda["status"], "Desenvolvimento"):
        st.error("A devolução só é permitida da etapa Testes.")
        return

    try:
        devolvida = database.devolver_demanda_para_correcao(
            demanda["id"],
            titulo,
            descricao,
        )
    except database.DatabaseError as exc:
        st.error(f"Não foi possível registrar a devolução: {exc}")
        return

    if not devolvida:
        st.warning(
            "Esta demanda foi atualizada em outra sessão. "
            "O quadro será atualizado."
        )
        st.rerun()
        return

    demanda["status"] = "Desenvolvimento"
    st.session_state.pop(chave_formulario, None)
    st.success("Bug registrado. Demanda devolvida para Desenvolvimento.")
    st.rerun()


def formatar_historico_para_exibicao(historico):
    """Converte registros do histórico para o formato usado pelo fallback.

    Parâmetros:
        historico: lista de movimentações retornadas pelo banco.

    Retorna:
        Lista de dicionários pronta para exibição em uma tabela. Esse formato
        é usado somente quando o ambiente de teste não disponibiliza
        ``st.markdown``.
    """
    return [
        {
            "Data/hora": item["criado_em"],
            "Origem": item["status_origem"],
            "Destino": item["status_destino"],
            "Título do bug": item["titulo_bug"] or "-",
            "Descrição do bug": item["descricao_bug"] or "-",
        }
        for item in historico
    ]


def exibir_historico_visual(historico):
    """Renderiza cada movimentação como um bloco visual separado.

    Parâmetros:
        historico: lista ordenada de movimentações da demanda.

    Devoluções por bug recebem destaque e mostram título e descrição
    completos. Avanços comuns são identificados como ``Avanço normal``.
    """
    if not hasattr(st, "markdown"):
        st.table(formatar_historico_para_exibicao(historico))
        return

    for item in historico:
        eh_devolucao = (
            item.get("tipo_evento") == "devolucao_testes"
            or bool(item.get("titulo_bug"))
            or bool(item.get("descricao_bug"))
        )
        classe_evento = (
            "historico-evento historico-evento-bug"
            if eh_devolucao
            else "historico-evento"
        )
        tipo_evento = (
            "Devolução por bug"
            if eh_devolucao
            else "Avanço normal"
        )

        conteudo_bug = ""
        if eh_devolucao:
            titulo_bug = escape(str(item.get("titulo_bug") or ""))
            descricao_bug = escape(str(item.get("descricao_bug") or ""))
            conteudo_bug = (
                '<div class="historico-bug">'
                '<div class="historico-bug-titulo">'
                f"{titulo_bug}"
                "</div>"
                '<div class="historico-bug-descricao">'
                f"{descricao_bug}"
                "</div>"
                "</div>"
            )

        st.markdown(
            (
                f'<div class="{classe_evento}">'
                '<div class="historico-evento-cabecalho">'
                '<span class="historico-evento-tipo">'
                f"{escape(tipo_evento)}"
                "</span>"
                '<span class="historico-evento-data">'
                f"{escape(str(item['criado_em']))}"
                "</span>"
                "</div>"
                '<div class="historico-etapas">'
                '<span class="historico-etapa">'
                f"{escape(str(item['status_origem']))}"
                "</span>"
                '<span class="historico-seta" aria-hidden="true">→</span>'
                '<span class="historico-etapa">'
                f"{escape(str(item['status_destino']))}"
                "</span>"
                "</div>"
                f"{conteudo_bug}"
                "</div>"
            ),
            unsafe_allow_html=True,
        )


def exibir_historico_demanda(demanda):
    """Exibe o histórico de uma demanda dentro do expansor ``Ver histórico``.

    Parâmetros:
        demanda: dicionário com o identificador da demanda.

    Quando não existem movimentações, informa que o histórico está vazio.
    """
    with st.expander("Ver histórico", expanded=False):
        try:
            historico = database.listar_historico(demanda["id"])
        except database.DatabaseError as exc:
            st.error(f"Não foi possível carregar o histórico: {exc}")
            return

        if not historico:
            st.caption("Nenhuma movimentação registrada.")
            return

        exibir_historico_visual(historico)


def criar_resumo_descricao(descricao, limite=90):
    """Cria um resumo curto para apresentação no cartão Kanban.

    Parâmetros:
        descricao: texto completo da descrição da demanda.
        limite: quantidade máxima de caracteres antes do truncamento.

    Retorna:
        A descrição original quando cabe no limite ou uma versão truncada com
        reticências.
    """
    descricao = descricao.replace("\n", " ").strip()
    if len(descricao) <= limite:
        return descricao
    return f"{descricao[:limite].rstrip()}..."


def aplicar_estilos_interface():
    """Aplica os estilos gerais, do Kanban e dos blocos de histórico."""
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

        .historico-evento {
            width: 100%;
            margin-top: 0.65rem;
            padding: 0.75rem;
            border: 1px solid #DCE5F5;
            border-left: 4px solid #4C7DDF;
            border-radius: 10px;
            background: #F8FAFD;
            box-sizing: border-box;
        }

        .historico-evento-bug {
            border-color: #F0C4C9;
            border-left-color: #CC5B69;
            background: #FFF8F9;
        }

        .historico-evento-cabecalho {
            display: flex;
            align-items: flex-start;
            justify-content: space-between;
            gap: 0.65rem;
            flex-wrap: wrap;
            margin-bottom: 0.65rem;
        }

        .historico-evento-tipo {
            color: #174EA6;
            font-size: 0.78rem;
            font-weight: 750;
        }

        .historico-evento-bug .historico-evento-tipo {
            color: #A83A47;
        }

        .historico-evento-data {
            color: #6B778C;
            font-size: 0.76rem;
            line-height: 1.35;
            overflow-wrap: anywhere;
        }

        .historico-etapas {
            display: flex;
            align-items: center;
            gap: 0.45rem;
            flex-wrap: wrap;
        }

        .historico-etapa {
            max-width: 100%;
            padding: 0.28rem 0.55rem;
            border: 1px solid #DCE5F5;
            border-radius: 999px;
            background: #FFFFFF;
            color: #344563;
            font-size: 0.78rem;
            font-weight: 650;
            overflow-wrap: anywhere;
        }

        .historico-seta {
            color: #6B778C;
            font-size: 1.1rem;
            font-weight: 700;
        }

        .historico-bug {
            margin-top: 0.7rem;
            padding-top: 0.65rem;
            border-top: 1px solid #F0C4C9;
        }

        .historico-bug-titulo {
            margin-bottom: 0.35rem;
            color: #172B4D;
            font-size: 0.88rem;
            font-weight: 750;
            overflow-wrap: anywhere;
        }

        .historico-bug-descricao {
            color: #44546F;
            font-size: 0.84rem;
            line-height: 1.45;
            white-space: pre-wrap;
            overflow-wrap: anywhere;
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

            .historico-evento {
                padding: 0.65rem;
            }

            .historico-evento-cabecalho {
                align-items: flex-start;
                flex-direction: column;
                gap: 0.25rem;
            }

            .historico-etapas {
                align-items: flex-start;
                flex-direction: column;
            }

            .historico-seta {
                margin-left: 0.35rem;
                transform: rotate(90deg);
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def exibir_cabecalho():
    """Exibe o cabeçalho visual e a identificação do Conecta."""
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
    """Renderiza o quadro Kanban com as nove etapas do fluxo.

    Cada demanda é colocada na coluna correspondente ao seu status atual.
    Os cartões exibem ações de avanço, devolução por bug e histórico.
    """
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
                        reportar_bug(demanda)
                        exibir_historico_demanda(demanda)


def main():
    """Executa a aplicação Streamlit e organiza a apresentação da interface."""
    st.set_page_config(
        page_title="Conecta – Colaboração Inteligente",
        page_icon="🔗",
        layout="wide",
    )

    inicializar_estado()
    aplicar_estilos_interface()

    exibir_cabecalho()
    exibir_recuperacao_demandas()

    exibir_painel(st.session_state.demandas)
    st.divider()
    cadastrar_demanda()
    st.divider()
    exibir_quadro_kanban()


if __name__ == "__main__":
    main()