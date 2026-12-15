# Histórico de utilização da Inteligência Artificial – Projeto Conecta

## 1. Objetivo

Registrar as interações realizadas com ferramentas de Inteligência Artificial durante o desenvolvimento do projeto Conecta – Colaboração Inteligente.

## 2. Ferramentas utilizadas

- **ChatGPT:** apoio ao planejamento, requisitos e elaboração de prompts.
- **GitHub Copilot:** apoio à análise do código e à criação e ampliação de testes automatizados.

## 3. Interações com GitHub Copilot

### Interação 1 – Criação de testes automatizados

**Objetivo:** criar testes para a função `validar_mudanca_status()`.

**Resultado:** criação de seis testes automatizados, contemplando transições válidas e inválidas entre etapas.

**Validação:** 6 testes aprovados.

### Interação 2 – Análise da regra de negócio

**Objetivo:** analisar possíveis situações não tratadas pela função.

**Resultado:** identificação da necessidade de ampliar a cobertura de testes e formalizar o contrato de tipos.

### Interação 3 – Testes com tipos de dados inválidos

**Objetivo:** testar entradas de tipos diferentes de texto.

**Cenários adicionados:**
- `None`;
- Números;
- Listas.

**Arquivo alterado:** `Tests/test_regras.py`.

**Validação:** 12 testes aprovados com Pytest.

### Interação 4 – Ampliação da cobertura dos testes

**Objetivo:** ampliar os testes automatizados da função `validar_mudanca_status()`, incluindo cenários adicionais e tipos de dados inválidos.

**Resultado:** foram adicionados testes para todas as transições válidas, limites do fluxo, status inexistentes, strings vazias, espaços, diferenças entre maiúsculas e minúsculas e tipos inválidos.

**Validação:** 32 testes aprovados com Pytest.

## 4. Evidências

As capturas de tela das conversas com o GitHub Copilot e dos resultados dos testes serão mantidas junto à documentação do projeto.

## 5. Considerações finais

A Inteligência Artificial foi utilizada como ferramenta de apoio ao desenvolvimento. As sugestões foram analisadas e validadas por meio da execução dos testes automatizados.