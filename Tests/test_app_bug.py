import app


class FakeStreamlit:
    def __init__(self):
        self.session_state = {}
        self.botoes = []

    def button(self, label, **kwargs):
        self.botoes.append((label, kwargs))
        return False


class FakeExpander:
    def __init__(self, label, expanded):
        self.label = label
        self.expanded = expanded

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return False


class FakeStreamlitHistorico:
    def __init__(self):
        self.expansores = []
        self.tabelas = []
        self.legendas = []

    def expander(self, label, expanded=False):
        self.expansores.append((label, expanded))
        return FakeExpander(label, expanded)

    def table(self, dados):
        self.tabelas.append(dados)

    def caption(self, texto):
        self.legendas.append(texto)


def test_botao_de_bug_e_exibido_apenas_em_testes(monkeypatch):
    fake_st = FakeStreamlit()
    monkeypatch.setattr(app, "st", fake_st)

    app.reportar_bug({"id": 1, "status": "Code Review"})
    assert fake_st.botoes == []

    app.reportar_bug({"id": 2, "status": "Testes"})
    assert fake_st.botoes[0][0] == "Reportar bug / Devolver para correção"


def test_historico_e_exibido_na_area_expansivel(monkeypatch):
    fake_st = FakeStreamlitHistorico()
    monkeypatch.setattr(app, "st", fake_st)
    monkeypatch.setattr(
        app.database,
        "listar_historico",
        lambda demanda_id: [
            {
                "criado_em": "2026-12-17 19:00:00",
                "status_origem": "Testes",
                "status_destino": "Desenvolvimento",
                "titulo_bug": "Erro",
                "descricao_bug": "Não salva",
            }
        ],
    )

    app.exibir_historico_demanda({"id": 7})

    assert fake_st.expansores == [("Ver histórico", False)]
    assert fake_st.tabelas[0][0]["Origem"] == "Testes"
    assert fake_st.tabelas[0][0]["Destino"] == "Desenvolvimento"
    assert fake_st.tabelas[0][0]["Título do bug"] == "Erro"


def test_formatacao_mostra_hifen_em_movimento_normal():
    historico = [
        {
            "criado_em": "2026-12-17 19:00:00",
            "status_origem": "Backlog",
            "status_destino": "Discovery",
            "titulo_bug": None,
            "descricao_bug": None,
        }
    ]

    resultado = app.formatar_historico_para_exibicao(historico)

    assert resultado[0]["Título do bug"] == "-"
    assert resultado[0]["Descrição do bug"] == "-"
