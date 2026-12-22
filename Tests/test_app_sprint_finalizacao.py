import app


class FakeSessionState(dict):
    def __getattr__(self, nome):
        try:
            return self[nome]
        except KeyError as exc:
            raise AttributeError(nome) from exc

    def __setattr__(self, nome, valor):
        self[nome] = valor


class FakeColumn:
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return False


class FakeStreamlit:
    def __init__(self):
        self.session_state = FakeSessionState()
        self.checkbox_value = False
        self.button_value = False
        self.checkbox_session_values = []
        self.botoes = []
        self.metricas = []
        self.tabelas = []
        self.captions = []
        self.infos = []
        self.erros = []
        self.sucessos = []
        self.reruns = 0

    def subheader(self, texto):
        return None

    def caption(self, texto):
        self.captions.append(texto)

    def info(self, texto):
        self.infos.append(texto)

    def columns(self, quantidade, gap=None):
        return [FakeColumn() for _ in range(quantidade)]

    def metric(self, label, valor):
        self.metricas.append((label, valor))

    def table(self, dados):
        self.tabelas.append(dados)

    def date_input(self, label, value=None, key=None):
        return value

    def checkbox(self, label, key=None):
        self.checkbox_session_values.append(
            self.session_state.get(key)
        )
        return self.checkbox_value

    def button(self, label, **kwargs):
        self.botoes.append(label)
        return self.button_value

    def success(self, texto):
        self.sucessos.append(texto)

    def error(self, texto):
        self.erros.append(texto)

    def line_chart(self, dados, **kwargs):
        return None

    def selectbox(self, label, options, format_func=None, key=None):
        return options[0] if options else None

    def rerun(self):
        self.reruns += 1


def configurar_sprint_ativa(fake_st):
    fake_st.session_state.update(
        {
            "sprint_ativa": {
                "id": 1,
                "data_inicio": "2026-12-21",
                "data_fim_prevista": "2027-01-08",
                "scope_inicial": 2,
            },
            "demandas_sprint": [],
            "demandas_elegiveis": [],
            "dados_burndown": [],
            "sprints_encerradas": [],
        }
    )


def test_confirmacao_e_obrigatoria_para_finalizar(monkeypatch):
    fake_st = FakeStreamlit()
    configurar_sprint_ativa(fake_st)
    fake_st.checkbox_value = False
    fake_st.button_value = True
    monkeypatch.setattr(app, "st", fake_st)

    chamadas = []
    monkeypatch.setattr(
        app.database,
        "finalizar_sprint",
        lambda: chamadas.append("finalizar"),
    )

    app.exibir_sprint()

    assert chamadas == []
    assert fake_st.reruns == 0


def test_finalizacao_confirmada_guarda_resumo_e_recarrega(monkeypatch):
    fake_st = FakeStreamlit()
    configurar_sprint_ativa(fake_st)
    fake_st.checkbox_value = True
    fake_st.button_value = True
    monkeypatch.setattr(app, "st", fake_st)

    chamadas = []
    resultado = {
        "id": 1,
        "encerrada_em": "2026-12-22 10:00:00",
        "concluidas": 1,
        "pendentes": 2,
    }
    monkeypatch.setattr(
        app.database,
        "finalizar_sprint",
        lambda: chamadas.append("finalizar") or resultado,
    )

    app.exibir_sprint()

    assert chamadas == ["finalizar"]
    assert fake_st.session_state["_resultado_finalizacao_sprint"] == (
        resultado
    )
    assert fake_st.session_state["_reset_confirmacao_finalizacao"] is True
    assert fake_st.reruns == 1


def test_falha_na_finalizacao_mostra_erro_sem_rerun(monkeypatch):
    fake_st = FakeStreamlit()
    configurar_sprint_ativa(fake_st)
    fake_st.checkbox_value = True
    fake_st.button_value = True
    monkeypatch.setattr(app, "st", fake_st)

    def falhar():
        raise app.database.SprintOperationError("Não há Sprint ativa.")

    monkeypatch.setattr(app.database, "finalizar_sprint", falhar)

    app.exibir_sprint()

    assert fake_st.erros
    assert fake_st.reruns == 0
    assert "_resultado_finalizacao_sprint" not in fake_st.session_state


def test_resumo_da_finalizacao_e_exibido_apenas_uma_vez(monkeypatch):
    fake_st = FakeStreamlit()
    fake_st.session_state.update(
        {
            "sprint_ativa": None,
            "sprints_encerradas": [],
            "_resultado_finalizacao_sprint": {
                "id": 1,
                "encerrada_em": "2026-12-22 10:00:00",
                "concluidas": 2,
                "pendentes": 3,
            },
        }
    )
    monkeypatch.setattr(app, "st", fake_st)

    app.exibir_sprint()
    app.exibir_sprint()

    assert fake_st.metricas == [
        ("Demandas concluídas", 2),
        ("Demandas pendentes", 3),
    ]
    assert "_resultado_finalizacao_sprint" not in fake_st.session_state


def test_nova_sprint_nao_herda_confirmacao_anterior(monkeypatch):
    fake_st = FakeStreamlit()
    fake_st.session_state.update(
        {
            "sprint_ativa": None,
            "sprints_encerradas": [],
            "_confirmar_finalizacao_sprint": True,
            "_reset_confirmacao_finalizacao": True,
        }
    )
    monkeypatch.setattr(app, "st", fake_st)

    app.exibir_sprint()

    assert "_confirmar_finalizacao_sprint" not in fake_st.session_state

    fake_st.session_state["sprint_ativa"] = {
        "id": 2,
        "data_inicio": "2026-12-23",
        "data_fim_prevista": "2027-01-11",
        "scope_inicial": 1,
    }
    fake_st.session_state["demandas_sprint"] = []
    fake_st.session_state["demandas_elegiveis"] = []
    fake_st.session_state["dados_burndown"] = []

    app.exibir_sprint()

    assert fake_st.checkbox_session_values[-1] is None


def test_historico_e_preparado_uma_unica_vez(monkeypatch):
    fake_st = FakeStreamlit()
    monkeypatch.setattr(app, "st", fake_st)

    consultas_sprints = []
    consultas_demandas = []
    monkeypatch.setattr(
        app.database,
        "obter_sprint_ativa",
        lambda: None,
    )
    monkeypatch.setattr(
        app.database,
        "listar_sprints_encerradas",
        lambda: consultas_sprints.append("listar") or [
            {
                "id": 4,
                "data_inicio": "2026-12-21",
                "data_fim_prevista": "2027-01-08",
                "encerrada_em": "2026-12-22 10:00:00",
                "status": "encerrada",
                "scope_inicial": 3,
            }
        ],
    )
    monkeypatch.setattr(
        app.database,
        "listar_demandas_sprint",
        lambda sprint_id: consultas_demandas.append(sprint_id) or [
            {"concluida_na_sprint": 1},
            {"concluida_na_sprint": 1},
            {"concluida_na_sprint": 0},
        ],
    )

    app.carregar_estado_sprint()

    assert consultas_sprints == ["listar"]
    assert consultas_demandas == [4]
    assert fake_st.session_state.sprints_encerradas == [
        {
            "ID": 4,
            "Início": "2026-12-21",
            "Fim previsto": "2027-01-08",
            "Encerrada em": "2026-12-22 10:00:00",
            "Scope inicial": 3,
            "Concluídas": 2,
            "Pendentes": 1,
        }
    ]

    app.exibir_historico_sprints_encerradas()

    assert fake_st.tabelas == [fake_st.session_state.sprints_encerradas]
