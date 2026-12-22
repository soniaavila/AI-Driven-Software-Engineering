import app


class FakeContext:
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return False


class FakeSessionState(dict):
    def __getattr__(self, nome):
        try:
            return self[nome]
        except KeyError as exc:
            raise AttributeError(nome) from exc

    def __setattr__(self, nome, valor):
        self[nome] = valor


class FakeStreamlit:
    def __init__(self):
        self.session_state = FakeSessionState()
        self.valores = {}
        self.submit = False
        self.expansores = []
        self.formularios = []
        self.text_inputs = []
        self.text_areas = []
        self.selectboxes = []
        self.checkboxes = []
        self.markdowns = []
        self.tables = []
        self.containers = []
        self.botoes = []
        self.button_values = {}
        self.warnings = []
        self.errors = []
        self.successes = []
        self.reruns = 0

    def expander(self, label, expanded=False):
        self.expansores.append((label, expanded))
        return FakeContext()

    def form(self, key, clear_on_submit=False):
        self.formularios.append((key, clear_on_submit))
        return FakeContext()

    def caption(self, texto):
        return None

    def markdown(self, texto, unsafe_allow_html=False):
        self.markdowns.append((texto, unsafe_allow_html))

    def text_input(self, label, key=None):
        self.text_inputs.append((label, key))
        return self.valores.get(key, "")

    def text_area(self, label, key=None):
        self.text_areas.append((label, key))
        return self.valores.get(key, "")

    def selectbox(
        self,
        label,
        options,
        format_func=None,
        key=None,
    ):
        self.selectboxes.append((label, options, key))
        return self.valores.get(key, options[0])

    def checkbox(self, label, key=None, disabled=False, help=None):
        self.checkboxes.append((label, key, disabled, help))
        return self.valores.get(key, False)

    def form_submit_button(self, label, type=None):
        return self.submit

    def warning(self, texto):
        self.warnings.append(texto)

    def error(self, texto):
        self.errors.append(texto)

    def success(self, texto):
        self.successes.append(texto)

    def rerun(self):
        self.reruns += 1

    def table(self, dados):
        self.tables.append(dados)

    def button(self, label, key=None, type=None):
        self.botoes.append((label, key, type))
        return self.button_values.get(key, False)

    def subheader(self, texto):
        return None

    def info(self, texto):
        return None

    def container(self, border=False, key=None):
        self.containers.append(key)
        return FakeContext()

    def columns(self, quantidade, gap=None):
        return [FakeContext() for _ in range(quantidade)]


def test_formulario_completo_usa_expander_form_e_estimate_restrita(
    monkeypatch,
):
    fake_st = FakeStreamlit()
    monkeypatch.setattr(app, "st", fake_st)

    app.cadastrar_demanda()

    assert fake_st.expansores == [("➕ Nova demanda", False)]
    assert fake_st.formularios == [("form_cadastro_demanda", False)]
    assert fake_st.markdowns[:5] == [
        ("**Identificação**", False),
        ("**Classificação**", False),
        ("**Discovery**", False),
        ("**Planejamento**", False),
        ("**Acompanhamento**", False),
    ]
    assert fake_st.selectboxes[0][1] == (None, 1, 2, 3, 5, 7)
    assert fake_st.checkboxes[0][2] is True


def test_cadastro_completo_envia_todos_os_campos(monkeypatch):
    fake_st = FakeStreamlit()
    fake_st.submit = True
    fake_st.session_state["demandas"] = []
    fake_st.session_state["sprint_ativa"] = {"id": 4}
    fake_st.valores.update(
        {
            "titulo_demanda": "  Título completo  ",
            "descricao_demanda": "  Descrição completa  ",
            "origem_solicitacao_demanda": "  Portal  ",
            "numero_chamado_demanda": "  CH-10  ",
            "solicitante_demanda": "  Ana  ",
            "categoria_demanda": "  Melhoria  ",
            "prioridade_demanda": "  Alta  ",
            "equipe_responsavel_demanda": "  Produto  ",
            "responsavel_demanda": "  Bruno  ",
            "necessidade_identificada_demanda": "  Necessidade  ",
            "objetivo_demanda": "  Objetivo  ",
            "solucao_proposta_demanda": "  Solução  ",
            "observacoes_ux_demanda": "  UX  ",
            "estimativa_pontos_demanda": 5,
            "associar_sprint_ativa": True,
            "impedimentos_demanda": "  Impedimento  ",
            "atrasos_demanda": "  Atraso  ",
            "observacoes_demanda": "  Observação  ",
        }
    )
    monkeypatch.setattr(app, "st", fake_st)

    chamada = {}

    def criar_demanda_completa(*args, **kwargs):
        chamada["args"] = args
        chamada["kwargs"] = kwargs
        return {
            "id": 9,
            "titulo": args[0],
            "descricao": args[1],
            "status": args[2],
        }

    monkeypatch.setattr(
        app.database,
        "criar_demanda_completa",
        criar_demanda_completa,
    )

    app.cadastrar_demanda()

    assert chamada["args"] == (
        "Título completo",
        "Descrição completa",
        "Backlog",
    )
    assert chamada["kwargs"] == {
        "origem_solicitacao": "Portal",
        "numero_chamado": "CH-10",
        "solicitante": "Ana",
        "categoria": "Melhoria",
        "prioridade": "Alta",
        "equipe_responsavel": "Produto",
        "responsavel_demanda": "Bruno",
        "necessidade_identificada": "Necessidade",
        "objetivo": "Objetivo",
        "solucao_proposta": "Solução",
        "observacoes_ux": "UX",
        "estimativa_pontos": 5,
        "impedimentos": "Impedimento",
        "atrasos": "Atraso",
        "observacoes": "Observação",
        "associar_sprint_ativa": True,
    }
    assert fake_st.session_state.demandas[0]["id"] == 9
    assert fake_st.reruns == 1


def test_campos_opcionais_vazios_sao_enviados_como_none(monkeypatch):
    fake_st = FakeStreamlit()
    fake_st.submit = True
    fake_st.session_state["demandas"] = []
    fake_st.valores.update(
        {
            "titulo_demanda": "Título mínimo",
            "descricao_demanda": "Descrição mínima",
        }
    )
    monkeypatch.setattr(app, "st", fake_st)

    chamada = {}

    def criar_demanda_completa(*args, **kwargs):
        chamada["kwargs"] = kwargs
        return {
            "id": 10,
            "titulo": args[0],
            "descricao": args[1],
            "status": args[2],
        }

    monkeypatch.setattr(
        app.database,
        "criar_demanda_completa",
        criar_demanda_completa,
    )

    app.cadastrar_demanda()

    assert chamada["kwargs"] == {
        "origem_solicitacao": None,
        "numero_chamado": None,
        "solicitante": None,
        "categoria": None,
        "prioridade": None,
        "equipe_responsavel": None,
        "responsavel_demanda": None,
        "necessidade_identificada": None,
        "objetivo": None,
        "solucao_proposta": None,
        "observacoes_ux": None,
        "estimativa_pontos": None,
        "impedimentos": None,
        "atrasos": None,
        "observacoes": None,
        "associar_sprint_ativa": False,
    }


def test_titulo_e_descricao_sao_obrigatorios(monkeypatch):
    fake_st = FakeStreamlit()
    fake_st.submit = True
    fake_st.session_state["demandas"] = []
    fake_st.valores.update(
        {
            "titulo_demanda": " ",
            "descricao_demanda": " ",
        }
    )
    monkeypatch.setattr(app, "st", fake_st)

    def criar_demanda_completa(*args, **kwargs):
        raise AssertionError("A API não deve ser chamada.")

    monkeypatch.setattr(
        app.database,
        "criar_demanda_completa",
        criar_demanda_completa,
    )

    app.cadastrar_demanda()

    assert fake_st.warnings == [
        "Informe o título e a descrição da demanda."
    ]
    assert fake_st.reruns == 0


def test_inicializacao_carrega_demandas_completas(monkeypatch):
    fake_st = FakeStreamlit()
    fake_st.session_state["_demandas_migradas_para_sqlite"] = True
    monkeypatch.setattr(app, "st", fake_st)
    monkeypatch.setattr(app.database, "inicializar_banco", lambda: None)
    monkeypatch.setattr(
        app.database,
        "listar_demandas_completas",
        lambda: [
            {
                "id": 1,
                "titulo": "Completa",
                "descricao": "Descrição",
                "status": "Backlog",
                "categoria": "Melhoria",
            }
        ],
    )
    monkeypatch.setattr(app, "carregar_estado_sprint", lambda: None)

    app.inicializar_estado()

    assert fake_st.session_state.demandas[0]["categoria"] == "Melhoria"


def test_detalhes_mantem_demandas_antigas_e_mostra_campos_completos(
    monkeypatch,
):
    fake_st = FakeStreamlit()
    monkeypatch.setattr(app, "st", fake_st)

    app.exibir_detalhes_demanda(
        {
            "id": 7,
            "titulo": "Demanda antiga",
            "descricao": "Descrição antiga",
            "status": "Testes",
        }
    )

    assert fake_st.containers == ["painel_detalhes_demanda"]
    assert fake_st.markdowns[0] == ("### Detalhes da demanda", False)
    assert [texto for texto, _ in fake_st.markdowns[1:]] == [
        "**Identificação**",
        "**Classificação**",
        "**Discovery**",
        "**Planejamento**",
        "**Acompanhamento**",
    ]
    assert sum(len(tabela) for tabela in fake_st.tables) == 19
    assert fake_st.tables[0][0] == {
        "Campo": "ID",
        "Valor": "7",
    }
    assert all(
        item["Valor"] == "Não informado"
        for tabela in fake_st.tables[1:]
        for item in tabela
    )


def test_quadro_seleciona_demanda_e_renderiza_painel_fora_do_board(
    monkeypatch,
):
    fake_st = FakeStreamlit()
    fake_st.session_state["demandas"] = [
        {
            "id": 1,
            "titulo": "Demanda antiga",
            "descricao": "Descrição antiga",
            "status": "Backlog",
        }
    ]
    monkeypatch.setattr(app, "st", fake_st)
    fake_st.button_values["detalhes_demanda_1"] = True
    monkeypatch.setattr(app, "avancar_demanda", lambda demanda: None)
    monkeypatch.setattr(app, "reportar_bug", lambda demanda: None)
    monkeypatch.setattr(
        app,
        "exibir_historico_demanda",
        lambda demanda: None,
    )

    detalhes = []
    monkeypatch.setattr(
        app,
        "exibir_detalhes_demanda",
        lambda demanda: detalhes.append(demanda["id"]),
    )

    app.exibir_quadro_kanban()

    assert fake_st.session_state["_demanda_detalhes_selecionada"] == 1
    assert fake_st.botoes[0] == (
        "Detalhes da demanda",
        "detalhes_demanda_1",
        None,
    )
    assert fake_st.containers == ["kanban_board", None]
    assert detalhes == [1]


def test_quadro_remove_selecao_obsoleta(monkeypatch):
    fake_st = FakeStreamlit()
    fake_st.session_state["demandas"] = [
        {
            "id": 1,
            "titulo": "Demanda atual",
            "descricao": "Descrição atual",
            "status": "Backlog",
        }
    ]
    fake_st.session_state["_demanda_detalhes_selecionada"] = 99
    monkeypatch.setattr(app, "st", fake_st)
    monkeypatch.setattr(app, "avancar_demanda", lambda demanda: None)
    monkeypatch.setattr(app, "reportar_bug", lambda demanda: None)
    monkeypatch.setattr(
        app,
        "exibir_historico_demanda",
        lambda demanda: None,
    )

    detalhes = []
    monkeypatch.setattr(
        app,
        "exibir_detalhes_demanda",
        lambda demanda: detalhes.append(demanda["id"]),
    )

    app.exibir_quadro_kanban()

    assert detalhes == []
    assert "_demanda_detalhes_selecionada" not in fake_st.session_state


def test_detalhes_fecha_painel_e_recarrega(monkeypatch):
    fake_st = FakeStreamlit()
    fake_st.session_state["_demanda_detalhes_selecionada"] = 7
    fake_st.button_values["fechar_detalhes_demanda"] = True
    monkeypatch.setattr(app, "st", fake_st)

    app.exibir_detalhes_demanda(
        {
            "id": 7,
            "titulo": "Demanda",
            "descricao": "Descrição",
            "status": "Backlog",
        }
    )

    assert "_demanda_detalhes_selecionada" not in fake_st.session_state
    assert fake_st.reruns == 1
