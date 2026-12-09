# Conecta – Colaboração Inteligente

## Documento de Visão e Requisitos

**Versão:** 1.3  
**Projeto:** Conecta – Colaboração Inteligente  
**Disciplina:** AI-Driven Software Engineering  
**Curso:** Gestão de TI – UniFECAF

---

## 1. Visão do produto

O Conecta – Colaboração Inteligente é um protótipo acadêmico que tem como objetivo organizar e acompanhar o fluxo de demandas de uma equipe de Tecnologia da Informação, desde a entrada da solicitação até o desenvolvimento, testes, homologação e preparação para publicação.

A proposta é oferecer uma visão organizada das demandas, permitindo acompanhar suas etapas, prioridades, equipes envolvidas, estimativas e andamento.

O projeto também busca demonstrar como ferramentas de Inteligência Artificial podem apoiar o desenvolvimento de software, contribuindo para a produtividade, qualidade do código e automação de testes.

## 2. Problema identificado

Em equipes de desenvolvimento de software, as demandas passam por diferentes etapas e profissionais. Quando não existe uma visão centralizada do processo, pode haver dificuldade para acompanhar o andamento das atividades, identificar impedimentos, visualizar prioridades e compreender o que está pendente.

Entre os principais desafios identificados estão:

- Organização e priorização das demandas.
- Acompanhamento das atividades durante as Sprints.
- Visibilidade sobre o andamento das tarefas.
- Identificação de impedimentos e atrasos.
- Controle das etapas de desenvolvimento, revisão e testes.
- Comunicação entre Produto, UX, Desenvolvimento, Qualidade e Infraestrutura.
- Histórico das movimentações e decisões.

O Conecta propõe centralizar essas informações em um ambiente de acompanhamento.

## 3. Estrutura organizacional considerada

Para representar o cenário do projeto, considera-se uma estrutura composta por aproximadamente quatro equipes de desenvolvimento.

Cada equipe possui, em média:

- 4 desenvolvedores;
- 1 profissional de QA;
- 1 profissional de UX;
- 1 líder técnico.

Além das equipes, participam do processo:

- Product Owner (PO);
- Infraestrutura;
- Diretoria de TI.

O sistema deverá considerar os diferentes participantes e suas responsabilidades no fluxo de trabalho.

## 4. Público e partes interessadas

O público principal do Conecta é formado por colaboradores e líderes envolvidos no processo de desenvolvimento de software.

**Principais partes interessadas:**

- **Product Owner:** analisa demandas, organiza o backlog, participa do Discovery e define as prioridades.
- **UX:** participa do Discovery e contribui para a compreensão das necessidades dos usuários e das soluções.
- **Desenvolvedores:** executam as atividades de desenvolvimento e participam das etapas de revisão e correção.
- **QA:** realiza os testes e valida as funcionalidades.
- **Líder técnico:** orienta tecnicamente a equipe, acompanha o processo e gerencia o controle do deploy.
- **Infraestrutura:** executa o deploy nos ambientes.
- **Diretoria de TI:** acompanha as demandas e pode solicitar novas necessidades.

## 5. Fluxo de trabalho proposto

O Conecta considera o seguinte fluxo para representar o processo de desenvolvimento:

1. **Entrada da demanda:** as solicitações podem chegar por chamados registrados no Freshdesk, solicitações da Diretoria de TI ou levantamento de necessidades com os usuários.
2. **Classificação:** as demandas encaminhadas para desenvolvimento são classificadas como N3 – Desenvolvimento.
3. **Análise do PO:** o Product Owner analisa a solicitação e avalia sua necessidade.
4. **Discovery:** o PO e o profissional de UX aprofundam o entendimento da demanda.
5. **Roadmap e priorização:** as demandas são organizadas conforme suas prioridades.
6. **Planejamento da Sprint:** o PO seleciona as demandas que poderão entrar na Sprint, considerando o ciclo de duas semanas.
7. **Planning Poker:** a equipe participa da estimativa das atividades por meio de pontos.
8. **Organização das atividades:** o PO registra as tarefas na Sprint e os desenvolvedores se organizam para executar o trabalho.
9. **Desenvolvimento:** os desenvolvedores implementam as funcionalidades.
10. **Code Review:** o código passa por revisão.
11. **Testes:** o QA realiza as validações necessárias.
12. **Homologação:** a funcionalidade é encaminhada para validação no ambiente de homologação.
13. **Pronto para publicar:** após as validações, a demanda fica preparada para publicação.
14. **Deploy:** a Infraestrutura executa a publicação, com acompanhamento e controle do líder técnico.

O protótipo inicial representará esse fluxo internamente, sem integração real com Freshdesk ou Jira.

## 6. Requisitos funcionais

Os requisitos funcionais descrevem as funcionalidades que o sistema deverá oferecer.

| Código | Requisito |
|---|---|
| RF01 | Permitir cadastrar demandas e tarefas. |
| RF02 | Registrar a origem da demanda, o chamado, o solicitante e a classificação. |
| RF03 | Permitir que o PO consulte e analise as demandas cadastradas. |
| RF04 | Permitir registrar informações relacionadas ao Discovery. |
| RF05 | Permitir organizar e priorizar demandas para o roadmap. |
| RF06 | Permitir criar e organizar Sprints com duração de duas semanas. |
| RF07 | Permitir associar equipes às demandas e registrar os responsáveis envolvidos no acompanhamento das atividades. |
| RF08 | Permitir registrar estimativas das atividades em pontos, conforme o Planning Poker. |
| RF09 | Permitir atualizar o status das tarefas e visualizar o andamento em um quadro de acompanhamento. |
| RF10 | Permitir consultar as demandas por equipe. |
| RF11 | Permitir visualizar atividades em andamento e concluídas. |
| RF12 | Permitir registrar impedimentos e atrasos. |
| RF13 | Permitir acompanhar as etapas de desenvolvimento, Code Review, testes, homologação e pronto para publicar. |
| RF14 | Permitir acompanhar a situação do deploy por meio do registro de seu status no sistema. |
| RF15 | Manter histórico das movimentações realizadas nas demandas e tarefas. |

## 7. Requisitos não funcionais

Os requisitos não funcionais descrevem características de qualidade e funcionamento esperadas para o sistema.

| Código | Requisito |
|---|---|
| RNF01 | O sistema deverá apresentar uma interface simples, intuitiva e de fácil utilização. |
| RNF02 | As informações deverão ser organizadas de forma clara, facilitando o acompanhamento das demandas. |
| RNF03 | O sistema deverá considerar segurança e controle de acesso conforme os perfis dos usuários. |
| RNF04 | O código deverá ser organizado para facilitar manutenção e evolução do sistema. |
| RNF05 | O projeto deverá utilizar testes automatizados para validar as funcionalidades implementadas. |
| RNF06 | O sistema deverá manter consistência das informações e histórico das alterações realizadas. |

## 8. Escopo inicial do protótipo

O desenvolvimento inicial do Conecta terá como foco demonstrar o acompanhamento das demandas de TI.

**Funcionalidades previstas para o protótipo:**

- Cadastro de demandas.
- Consulta e visualização das demandas.
- Registro de informações relacionadas ao Discovery.
- Organização das demandas por equipe.
- Controle de prioridades.
- Organização de Sprints.
- Registro de estimativas das atividades em pontos.
- Acompanhamento das etapas do fluxo.
- Atualização de status.
- Registro de impedimentos e atrasos.
- Acompanhamento da situação do deploy.
- Histórico das movimentações.

O projeto será desenvolvido de forma incremental, permitindo que novas funcionalidades sejam adicionadas conforme a evolução do trabalho.

**Limites do protótipo inicial:**

- Não haverá integração real com o Freshdesk.
- Não haverá integração real com o Jira.
- Não haverá execução real de deploy em ambientes corporativos.
- O fluxo será representado dentro do próprio Conecta para fins acadêmicos.
- O acompanhamento do deploy será realizado por meio do registro de seu status no sistema, sem integração ou execução real da publicação nos ambientes corporativos.

## 9. Aplicação da Inteligência Artificial no projeto

A Inteligência Artificial será utilizada como ferramenta de apoio durante o desenvolvimento do Conecta.

As principais aplicações previstas são:

- **GitHub Copilot:** apoio na geração de código, criação de funções e sugestões de implementação.
- **ChatGPT:** apoio na análise de requisitos, organização da documentação e compreensão de soluções técnicas.
- **Pytest:** execução de testes automatizados para validar as funcionalidades desenvolvidas.
- **GitHub Actions:** automação da execução dos testes sempre que alterações forem enviadas ao repositório.

Todo código sugerido ou gerado por ferramentas de IA deverá ser compreendido, revisado e validado antes de ser incorporado ao projeto.

A utilização da IA não substitui a análise crítica nem a responsabilidade de quem desenvolve o sistema.

## 10. Pontos para evolução futura

Após a implementação do protótipo inicial, poderão ser avaliadas novas funcionalidades, como:

- Detalhamento das informações coletadas durante o Discovery.
- Definição de critérios de priorização das demandas.
- Diferenciação de perfis e permissões de acesso.
- Painéis específicos para líderes, diretoria e infraestrutura.
- Inclusão de comentários nas demandas.
- Histórico de decisões e justificativas de priorização.
- Registro do resultado da homologação.
- Indicadores de acompanhamento das Sprints e das equipes.

Esses itens serão avaliados conforme a evolução do projeto e não representam funcionalidades obrigatórias da primeira versão.

## 11. Considerações finais

O Conecta – Colaboração Inteligente busca demonstrar como a organização dos processos e o uso de ferramentas de Inteligência Artificial podem contribuir para o desenvolvimento de software.

A definição dos requisitos estabelece uma base para orientar a construção do protótipo, permitindo que as funcionalidades sejam implementadas de maneira organizada e alinhadas às necessidades identificadas.

O desenvolvimento será realizado de forma incremental, com revisão do código, testes e validação das funcionalidades ao longo do processo.
