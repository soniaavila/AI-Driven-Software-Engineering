from datetime import date

import app


class FakeColumn:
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
        self.botoes = []
        self.charts = []
        self.captions = []
        self.infos = []
        self.metricas = []
        self.selectbox_opcoes = []
        self.selecionado = None
        self.botao_ativo = False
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

    def line_chart(self, dados, **kwargs):
        self.charts.append((dados, kwargs))

    def date_input(self, label, value=None, key=None):
        return value

    def selectbox(self, label, options, format_func=None, key=None):
        self.selectbox_opcoes.append(options)
        return self.selecionado

    def button(self, label, **kwargs):
        self.botoes.append(label)
        return self.botao_ativo

    def success(self, texto):
        return None

    def error(self, texto):
        return None

    def rerun(self):
        self.reruns += 1


def test_burndown_ativo_reconstroi_historico_sem_inventar_futuros(monkeypatch):
    sprint = {
        "data_inicio": "2026-12-21",
        "scope_inicial": 1,
    }
    demandas = [
        {
            "demanda_id": 7,
            "status_inicio": "Backlog",
            "incluido_em": "2026-12-21 09:00:00",
            "tipo_inclusao": "inicial",
        }
    ]
    monkeypatch.setattr(
        app.database,
        "listar_historico",
        lambda demanda_id: [
            {
                "demanda_id": demanda_id,
                "status_destino": "Deploy",
                "criado_em": "2026-12-22 10:00:00",
            }
        ],
    )

    dados = app.construir_dados_burndown_ativo(
        sprint,
        demandas,
        hoje=date(2026, 12, 22),
    )

    assert [item["Dia"] for item in dados] == [0, 1, 2]
    assert [item["Ideal"] for item in dados] == [1, 0.9, 0.8]
    assert [item["Real"] for item in dados] == [1, 1, 0]


def test_exibir_burndown_mostra_duas_series(monkeypatch):
    fake_st = FakeStreamlit()
    fake_st.session_state["dados_burndown"] = [
        {"Dia": 0, "Ideal": 1, "Real": 1},
        {"Dia": 1, "Ideal": 0.9, "Real": 1},
    ]
    monkeypatch.setattr(app, "st", fake_st)

    app.exibir_burndown_sprint()

    assert fake_st.charts[0][1]["x"] == "Dia"
    assert fake_st.charts[0][1]["y"] == ["Ideal", "Real"]


def test_exibir_sprint_ativa_nao_disponibiliza_finalizar(monkeypatch):
    fake_st = FakeStreamlit()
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
        }
    )
    monkeypatch.setattr(app, "st", fake_st)

    app.exibir_sprint()

    assert all("Finalizar" not in label for label in fake_st.botoes)


def test_inclusao_manual_recarrega_sprint_e_rerenderiza(monkeypatch):
    fake_st = FakeStreamlit()
    fake_st.session_state["demandas_elegiveis"] = [
        {
            "id": 9,
            "titulo": "Elegível",
            "descricao": "Pode ser incluída",
            "status": "Discovery",
        }
    ]
    fake_st.selecionado = fake_st.session_state["demandas_elegiveis"][0]
    fake_st.botao_ativo = True
    monkeypatch.setattr(app, "st", fake_st)

    chamadas = []
    monkeypatch.setattr(
        app.database,
        "incluir_demanda_na_sprint",
        lambda demanda_id: chamadas.append(demanda_id),
    )
    monkeypatch.setattr(
        app,
        "carregar_estado_sprint",
        lambda: chamadas.append("recarregar"),
    )

    app.exibir_inclusao_manual_sprint()

    assert chamadas == [9, "recarregar"]
    assert fake_st.reruns == 1
