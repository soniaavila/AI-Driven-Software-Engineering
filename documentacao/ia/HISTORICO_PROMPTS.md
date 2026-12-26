# Histórico de utilização da Inteligência Artificial – Projeto Conecta

## 1. Objetivo

Registrar as interações realizadas com ferramentas de Inteligência Artificial durante o desenvolvimento do projeto Conecta – Colaboração Inteligente.

## 2. Ferramentas utilizadas

- **ChatGPT:** apoio ao planejamento, requisitos e elaboração de prompts.
- **GitHub Copilot:** apoio à análise do código e à criação e ampliação de testes automatizados.

## 3. Interações com GitHub Copilot

### Interação 1 – Criação de testes automatizados

**Ferramenta utilizada:** GitHub Copilot.

**Etapa do desenvolvimento:** Testes automatizados.

**Objetivo:** criar testes para a função `validar_mudanca_status()`.

**Prompt utilizado ou síntese do pedido:** Síntese do pedido realizado — solicitar a criação de testes para transições válidas e inválidas da função `validar_mudanca_status()`.

**Resultado:** criação de seis testes automatizados, contemplando transições válidas e inválidas entre etapas.

**Arquivos envolvidos:** `Tests/test_regras.py`.

**Validação:** 6 testes aprovados.

### Interação 2 – Análise da regra de negócio

**Ferramenta utilizada:** GitHub Copilot.

**Etapa do desenvolvimento:** Análise de regras de negócio.

**Objetivo:** analisar possíveis situações não tratadas pela função.

**Prompt utilizado ou síntese do pedido:** Síntese do pedido realizado — solicitar a análise de situações não tratadas pela função `validar_mudanca_status()`.

**Resultado:** identificação da necessidade de ampliar a cobertura de testes e formalizar o contrato de tipos.

**Arquivos envolvidos:** `regras.py` e `Tests/test_regras.py`.

**Validação:** não há registro de validação específica nessa interação.

### Interação 3 – Testes com tipos de dados inválidos

**Ferramenta utilizada:** GitHub Copilot.

**Etapa do desenvolvimento:** Testes automatizados.

**Objetivo:** testar entradas de tipos diferentes de texto.

**Prompt utilizado ou síntese do pedido:** Síntese do pedido realizado — solicitar testes para entradas `None`, números e listas na função `validar_mudanca_status()`.

**Cenários adicionados:**
- `None`;
- Números;
- Listas.

**Resultado:** ampliação dos testes para validar o comportamento da função com tipos de dados inválidos.

**Arquivos envolvidos:** `Tests/test_regras.py`.

**Validação:** 12 testes aprovados com Pytest.

### Interação 4 – Ampliação da cobertura dos testes

**Ferramenta utilizada:** GitHub Copilot.

**Etapa do desenvolvimento:** Testes automatizados.

**Objetivo:** ampliar os testes automatizados da função `validar_mudanca_status()`, incluindo cenários adicionais e tipos de dados inválidos.

**Prompt utilizado ou síntese do pedido:** Síntese do pedido realizado — solicitar a ampliação dos testes para todas as transições válidas, limites do fluxo, status inexistentes, strings vazias, espaços, diferenças entre maiúsculas e minúsculas e tipos inválidos.

**Resultado:** foram adicionados testes para todas as transições válidas, limites do fluxo, status inexistentes, strings vazias, espaços, diferenças entre maiúsculas e minúsculas e tipos inválidos.

**Arquivos envolvidos:** `Tests/test_regras.py`.

**Validação:** 32 testes aprovados com Pytest.

### Interação 5 – Análise e validação das regras do Kanban

**Ferramenta utilizada:** não documentada especificamente.

**Etapa do desenvolvimento:** Análise e validação das regras de negócio do Kanban.

**Objetivo:** validar o avanço sequencial das demandas entre as nove etapas oficiais e a devolução excepcional de Testes para Desenvolvimento.

**Prompt utilizado ou síntese do pedido:** Síntese do pedido realizado — analisar as regras de mudança de status, impedir saltos ou retornos fora do fluxo e validar a devolução por bug.

**Resultado:** implementação das regras de avanço sequencial e da exceção de devolução de Testes para Desenvolvimento.

**Arquivos envolvidos:** `regras.py`, `app.py`, `Tests/test_regras.py` e `Tests/test_bug_regras.py`.

**Validação:** cobertura automatizada existente para transições válidas, inválidas e devolução por bug.

### Interação 6 – Criação e ampliação dos testes automatizados

**Ferramenta utilizada:** não documentada especificamente.

**Etapa do desenvolvimento:** Testes automatizados.

**Objetivo:** criar e ampliar testes para regras, banco de dados, interface, Sprints, cadastro completo, Burndown, bugs e histórico.

**Prompt utilizado ou síntese do pedido:** Síntese do pedido realizado — solicitar testes automatizados e ampliar a cobertura dos cenários implementados no projeto.

**Resultado:** expansão da suíte automatizada, mantendo os 32 testes originais da função `validar_mudanca_status()` e acrescentando cobertura para outras funcionalidades do Conecta. A suíte completa do projeto possui 154 testes aprovados.

**Arquivos envolvidos:** arquivos do diretório `Tests/`.

**Validação:** a suíte completa do projeto possui 154 testes aprovados, mantendo os 32 testes originais da função `validar_mudanca_status()`.

### Interação 7 – Persistência SQLite e operações de Sprint

**Ferramenta utilizada:** não documentada especificamente.

**Etapa do desenvolvimento:** Persistência de dados e gerenciamento de Sprints.

**Objetivo:** implementar a persistência das demandas e das operações de Sprint com SQLite.

**Prompt utilizado ou síntese do pedido:** Síntese do pedido realizado — organizar a persistência em SQLite e implementar início, inclusão, finalização e consulta de Sprints.

**Resultado:** criação das estruturas de banco, operações de Sprint, associação de demandas e persistência do histórico de encerramento.

**Arquivos envolvidos:** `database.py`, `app.py`, `regras.py`, `Tests/test_database.py`, `Tests/test_sprint_database.py`, `Tests/test_sprint_operacoes.py`, `Tests/test_sprint_elegiveis.py` e `Tests/test_sprint_finalizacao_etapa5.py`.

**Validação:** cobertura automatizada existente para esquema, restrições, operações, elegibilidade e finalização das Sprints.

### Interação 8 – Cadastro completo de demandas

**Ferramenta utilizada:** não documentada especificamente.

**Etapa do desenvolvimento:** Cadastro e persistência de demandas.

**Objetivo:** ampliar o cadastro para incluir os dados completos da demanda e sua associação opcional à Sprint ativa.

**Prompt utilizado ou síntese do pedido:** Síntese do pedido realizado — acrescentar campos de identificação, classificação, Discovery, planejamento e acompanhamento ao cadastro.

**Resultado:** cadastro completo persistido em SQLite, com validação da estimativa e associação opcional à Sprint ativa.

**Arquivos envolvidos:** `app.py`, `database.py`, `Tests/test_app_demandas_completas.py`, `Tests/test_demandas_completas_api.py` e `Tests/test_demandas_completas_database.py`.

**Validação:** cobertura automatizada existente para formulário, campos, estimativas, persistência e associação à Sprint.

### Interação 9 – Melhorias da interface e visualização dos detalhes

**Ferramenta utilizada:** não documentada especificamente.

**Etapa do desenvolvimento:** Interface do usuário e visualização de informações.

**Objetivo:** melhorar a interface do quadro Kanban e disponibilizar a visualização dos detalhes completos das demandas.

**Prompt utilizado ou síntese do pedido:** Síntese do pedido realizado — organizar o quadro Kanban, apresentar informações resumidas nos cartões e permitir consulta dos detalhes da demanda.

**Resultado:** quadro Kanban com nove etapas, cartões de demandas e painel de detalhes completos.

**Arquivos envolvidos:** `app.py`, `Tests/test_app_demandas_completas.py` e `Tests/test_app_sprint.py`.

**Validação:** cobertura automatizada existente para seleção, detalhes, renderização do quadro e informações exibidas.

### Interação 10 – Configuração do GitHub Actions

**Ferramenta utilizada:** GitHub Actions.

**Etapa do desenvolvimento:** Integração contínua.

**Objetivo:** configurar a execução automática dos testes automatizados no GitHub Actions.

**Prompt utilizado ou síntese do pedido:** Síntese do pedido realizado — configurar um workflow para executar os testes em eventos de envio de alterações e solicitações de integração.

**Resultado:** workflow configurado para executar o Pytest em ambiente Ubuntu com Python 3.13.

**Arquivos envolvidos:** `.github/workflows/testes.yml` e `requirements.txt`.

**Validação:** o workflow instala as dependências e executa `python -m pytest -v` em `push` e `pull_request`.

## Interação 11 – Análise da função principal e ampliação dos testes com GitHub Copilot

**Ferramenta utilizada:** GitHub Copilot.

**Etapa do desenvolvimento:** Análise de código e testes automatizados.

**Objetivo:** analisar a função `validar_mudanca_status()` e ampliar a cobertura de testes sem modificar a implementação original nem os 32 testes originais.

**Prompts utilizados ou síntese dos pedidos:**

- Solicitar a análise da implementação atual, uma proposta equivalente e os riscos de compatibilidade, sem alterar o código.
- Solicitar a proposta de testes automatizados adicionais com pytest, em arquivo separado.
- Após revisão e aprovação humana, solicitar a criação exclusiva de `Tests/test_regras_adicionais.py`.

**Resultado:** o Copilot analisou a função existente e propôs testes parametrizados para transições válidas, saltos, retornos, permanência na mesma etapa, valores inválidos e devolução de Testes para Desenvolvimento no fluxo normal. A implementação original foi preservada porque já atendia às regras de negócio.

**Arquivos envolvidos:** `Tests/test_regras_adicionais.py`.

**Validação:** 94 testes adicionais aprovados isoladamente e 248 testes aprovados na suíte completa (`python -m pytest -q`). Os 32 testes originais foram preservados.

**Decisão humana:** as propostas do Copilot foram revisadas antes da implementação. A alteração foi limitada à criação do novo arquivo de testes.

## Interação 12 – Geração de implementação alternativa e testes do Burndown com GitHub Copilot

**Ferramenta:** GitHub Copilot.

**Objetivo:** analisar e validar a função `calcular_linha_ideal_burndown(scope_inicial)`, produzir uma implementação alternativa com base nos requisitos funcionais e propor testes automatizados adicionais.

**Prompts utilizados ou síntese dos pedidos:**

1. Solicitar análise da função existente, seus comportamentos e possíveis testes adicionais, sem alterar arquivos.
2. Solicitar uma implementação independente baseada nos requisitos funcionais, sem copiar o código original e sem alterar arquivos.
3. Solicitar a proposta de testes automatizados para validar a fórmula, os 11 pontos do Burndown e entradas inválidas.
4. Após revisão e aprovação humana, solicitar a criação exclusiva de `Tests/test_burndown_ideal_adicionais.py`.

**Resultado:** o Copilot gerou uma implementação alternativa funcionalmente equivalente. Após revisão humana, decidiu-se preservar a implementação original de `regras.py`, pois ela já atendia aos requisitos. O Copilot também propôs e criou testes adicionais em arquivo separado.

**Arquivos envolvidos:** `Tests/test_burndown_ideal_adicionais.py`. A implementação original em `regras.py` não foi modificada.

**Validação:** 19 testes adicionais aprovados isoladamente e 267 testes aprovados na suíte completa com `python -m pytest -q`, em 23/12/2026. Os 32 testes originais foram preservados.

**Decisão humana:** a implementação alternativa gerada não foi incorporada porque a função existente já atendia aos requisitos. Os testes adicionais foram revisados antes da criação e executados com sucesso.

## Interação 13 – Implementação aprovada de `validar_mudanca_status()` com GitHub Copilot

**Ferramenta:** GitHub Copilot.

**Data:** 25/12/2026.

**Objetivo:** analisar a função existente `validar_mudanca_status()`, propor uma implementação independente baseada nos requisitos funcionais do Kanban e incorporá-la após revisão e aprovação humana.

**Prompts utilizados ou síntese dos pedidos:**

1. Solicitar a análise da função existente e uma proposta de implementação independente, baseada exclusivamente nos requisitos funcionais do fluxo, sem alterar arquivos.
2. Solicitar uma proposta de testes automatizados em Pytest para cobrir as oito transições válidas, saltos, retornos, permanência na mesma etapa, status inexistentes, entradas inválidas e avanço a partir de Deploy.
3. Após revisão e aprovação humana, solicitar a criação exclusiva de `Tests/test_validar_mudanca_status_proposta.py`.
4. Solicitar a implementação aprovada em `regras.py`, alterando exclusivamente o corpo de `validar_mudanca_status()`.

**Resultado:** o Copilot analisou a função existente e propôs uma implementação independente baseada nos requisitos funcionais. A proposta foi revisada e aprovada antes da implementação. A versão aprovada foi incorporada exclusivamente ao corpo de `validar_mudanca_status()` em `regras.py`, mantendo as oito transições sequenciais válidas e rejeitando saltos, retornos, permanência na mesma etapa, status inexistentes e entradas inválidas.

A exceção de devolução de Testes para Desenvolvimento por bug permanece na função separada `validar_devolucao_testes()`, sem alteração. O Copilot criou `Tests/test_validar_mudanca_status_proposta.py`, com 91 testes complementares.

**Arquivos envolvidos:** `regras.py` e `Tests/test_validar_mudanca_status_proposta.py`.

**Validação:** os 91 testes complementares passaram isoladamente. A suíte completa passou com 358 testes aprovados. Os 32 testes originais de `Tests/test_regras.py` foram preservados.

**Decisão humana:** a decisão final de implementação foi revisada e autorizada pela responsável pelo projeto. A alteração foi limitada ao corpo da função `validar_mudanca_status()`, sem alterações nos testes originais ou em outras funções.

## 4. Evidências

As evidências já existentes estão reunidas no arquivo [`documentacao/evidencias/Evidencias_Copilot.docx`](documentacao/evidencias/Evidencias_Copilot.docx), que contém registros do uso do GitHub Copilot e da validação do projeto.

## 5. Considerações finais

A Inteligência Artificial foi utilizada como ferramenta de apoio ao desenvolvimento. As sugestões foram analisadas e validadas por meio da execução dos testes automatizados.
