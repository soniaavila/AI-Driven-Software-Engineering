"""Regras de validação do fluxo de demandas do Conecta."""

from datetime import date, datetime, time, timedelta, timezone

# USO DE INTELIGÊNCIA ARTIFICIAL – GITHUB COPILOT
#
# A implementação desta função contou com o apoio do GitHub Copilot.
#
# Síntese do prompt utilizado:
# Solicitar ao Copilot a análise da função existente e a proposta de uma
# implementação independente, baseada nos requisitos funcionais do fluxo
# Kanban, permitindo somente o avanço para a etapa imediatamente seguinte.
# A proposta deveria rejeitar saltos, retornos, permanência na mesma etapa,
# status inexistentes e entradas inválidas.
#
# Após revisão e aprovação humana, foi solicitada a implementação da
# proposta, com alteração restrita ao corpo desta função.
#
# A implementação foi validada com testes automatizados: 91 testes
# complementares aprovados e 358 testes aprovados na suíte completa.
#
# A decisão final de incorporar a implementação foi da responsável
# pelo projeto.

def validar_mudanca_status(status_atual, novo_status):
    """Valida se uma demanda pode avançar para a próxima etapa.

    Parâmetros:
        status_atual: etapa em que a demanda está atualmente.
        novo_status: etapa para a qual a demanda deseja mudar.

    Retorna:
        True quando o novo status é exatamente a próxima etapa;
        False quando a mudança é inválida ou algum status não existe.
    """

    # A posição de cada etapa define a ordem permitida do fluxo.
    etapas = (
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

    if status_atual not in etapas or novo_status not in etapas:
        return False

    indice_atual = etapas.index(status_atual)
    indice_novo = etapas.index(novo_status)

    # Apenas a etapa imediatamente seguinte é aceita, impedindo pular etapas
    # ou retornar para uma etapa anterior.
    return indice_novo == indice_atual + 1


def validar_devolucao_testes(status_atual, novo_status):
    """Valida a exceção de devolução de Testes para Desenvolvimento.

    Parâmetros:
        status_atual: etapa em que a demanda está atualmente.
        novo_status: etapa para a qual a demanda deseja retornar.

    Retorna:
        ``True`` somente quando a transição é exatamente
        ``Testes`` → ``Desenvolvimento``; caso contrário, ``False``.

    Essa regra não altera o fluxo normal, que continua avançando uma etapa
    por vez.
    """
    return status_atual == "Testes" and novo_status == "Desenvolvimento"


def validar_dados_bug(titulo, descricao):
    """Valida os dados obrigatórios usados para registrar um bug.

    Parâmetros:
        titulo: título informado para o bug.
        descricao: descrição detalhada do problema encontrado.

    Retorna:
        ``True`` quando ambos os valores são textos não vazios após remover
        espaços das extremidades; caso contrário, ``False``.
    """
    if not isinstance(titulo, str) or not isinstance(descricao, str):
        return False

    return bool(titulo.strip()) and bool(descricao.strip())


def _converter_para_data(valor):
    """Converte uma data ou texto ISO para ``date``."""
    if isinstance(valor, datetime):
        return valor.date()
    if isinstance(valor, date):
        return valor
    if isinstance(valor, str):
        try:
            return datetime.fromisoformat(valor).date()
        except ValueError:
            return date.fromisoformat(valor)
    raise TypeError("A data deve ser date, datetime ou texto ISO.")


def _converter_para_datetime(valor):
    """Converte uma data ou texto ISO para datetime naive comparável.

    Datetimes com fuso são convertidos para UTC e têm o fuso removido.
    Datetimes sem fuso permanecem como horário de parede, porque o modelo
    atual não fornece um fuso de referência para interpretá-los.
    """
    if isinstance(valor, datetime):
        if valor.tzinfo is not None:
            return valor.astimezone(timezone.utc).replace(tzinfo=None)
        return valor
    if isinstance(valor, date):
        return datetime.combine(valor, time.min)
    if isinstance(valor, str):
        try:
            convertido = datetime.fromisoformat(valor)
        except ValueError:
            convertido = datetime.combine(date.fromisoformat(valor), time.min)
        if convertido.tzinfo is not None:
            return convertido.astimezone(timezone.utc).replace(tzinfo=None)
        return convertido
    raise TypeError("A data e hora deve ser date, datetime ou texto ISO.")


def gerar_dias_uteis_sprint(data_inicio):
    """Gera os dez dias úteis de uma Sprint, começando pelo Dia 1.

    Quando a data inicial cair em sábado ou domingo, a Sprint começa na
    próxima segunda-feira. Feriados não são descontados.
    """
    inicio = _converter_para_data(data_inicio)
    while inicio.weekday() >= 5:
        inicio += timedelta(days=1)

    dias = []
    atual = inicio
    while len(dias) < 10:
        if atual.weekday() < 5:
            dias.append(atual)
        atual += timedelta(days=1)
    return dias


def calcular_linha_ideal_burndown(scope_inicial):
    """Calcula os 11 pontos da linha ideal, do Dia 0 ao Dia 10."""
    if (
        isinstance(scope_inicial, bool)
        or not isinstance(scope_inicial, int)
        or scope_inicial < 0
    ):
        raise ValueError("O scope_inicial deve ser um inteiro não negativo.")

    return [
        {
            "dia": dia,
            "trabalho_ideal": scope_inicial * (10 - dia) / 10,
        }
        for dia in range(11)
    ]


def calcular_linha_real_burndown(data_inicio, demandas, eventos):
    """Reconstrói a linha real a partir do status inicial e dos eventos reais.

    Demandas iniciais pertencem ao escopo do Dia 0, independentemente do
    horário registrado em ``incluido_em``. Demandas manuais começam a contar
    somente a partir de ``incluido_em``. Os eventos são aplicados em ordem
    cronológica e apenas até o fim do dia analisado.
    """
    inicio = _converter_para_data(data_inicio)
    while inicio.weekday() >= 5:
        inicio += timedelta(days=1)

    dias_uteis = gerar_dias_uteis_sprint(inicio)
    eventos_por_demanda = {}
    for indice, evento in enumerate(eventos):
        demanda_id = evento["demanda_id"]
        eventos_por_demanda.setdefault(demanda_id, []).append(
            (
                _converter_para_datetime(evento["criado_em"]),
                indice,
                evento["status_destino"],
            )
        )

    for registros in eventos_por_demanda.values():
        registros.sort(key=lambda item: (item[0], item[1]))

    datas_pontos = [inicio] + dias_uteis
    pontos = []

    for dia, data_referencia in enumerate(datas_pontos):
        if dia == 0:
            limite = datetime.combine(data_referencia, time.min)
        else:
            limite = datetime.combine(data_referencia, time.max)

        trabalho_restante = 0
        for demanda in demandas:
            incluido_em = _converter_para_datetime(demanda["incluido_em"])
            tipo_inclusao = demanda.get("tipo_inclusao", "inicial")

            if tipo_inclusao == "inicial":
                inicio_contagem = datetime.combine(inicio, time.min)
            else:
                inicio_contagem = incluido_em

            if dia == 0 and tipo_inclusao == "inicial":
                pertence_ao_ponto = True
            else:
                pertence_ao_ponto = incluido_em <= limite

            if not pertence_ao_ponto:
                continue

            status = demanda["status_inicio"]
            for criado_em, _, status_destino in eventos_por_demanda.get(
                demanda["demanda_id"],
                [],
            ):
                if criado_em < inicio_contagem or criado_em > limite:
                    continue
                status = status_destino

            if status != "Deploy":
                trabalho_restante += 1

        pontos.append(
            {
                "dia": dia,
                "data_referencia": data_referencia,
                "trabalho_restante": trabalho_restante,
            }
        )

    return pontos