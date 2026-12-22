![Testes automatizados](https://github.com/soniaavila/AI-Driven-Software-Engineering/actions/workflows/testes.yml/badge.svg)

# Conecta – Colaboração Inteligente

## 1. Introdução

O **Conecta – Colaboração Inteligente** é um projeto acadêmico desenvolvido na disciplina **AI-Driven Software Engineering**, do curso de Gestão de TI da UniFECAF.

O projeto tem como objetivo demonstrar como a Inteligência Artificial pode contribuir para melhorar o processo de desenvolvimento de software, apoiando atividades como análise de requisitos, documentação, geração de código, testes e automação.

A proposta é desenvolver um protótipo para acompanhar o fluxo de demandas de Tecnologia da Informação (TI), desde a entrada e análise das solicitações até o desenvolvimento, testes, homologação e preparação para publicação.

O Conecta busca representar um processo de trabalho mais organizado, oferecendo visibilidade sobre as demandas, suas etapas, prioridades e andamento.

## 2. Análise do problema

Equipes de desenvolvimento de software precisam lidar diariamente com diferentes solicitações, prioridades, prazos e atividades. Nesse cenário, acompanhar o andamento das demandas e manter a comunicação entre as áreas é fundamental.

Entre os desafios relacionados ao desenvolvimento de software, destacam-se:

- Repetição de atividades durante o desenvolvimento.
- Tempo elevado para escrever histórias e documentações.
- Dificuldade de compreender códigos existentes.
- Baixa cobertura de testes automatizados.
- Demora na identificação de erros.
- Falta de padronização entre os desenvolvedores.
- Dependência de processos manuais para validação e entrega.
- Necessidade de acompanhar as demandas e suas respectivas etapas.

Tradicionalmente, diversas atividades do desenvolvimento eram realizadas manualmente, desde a análise das necessidades do negócio, elaboração das histórias de usuário e definição dos fluxos até a programação, documentação e testes.

Com a evolução das ferramentas de Inteligência Artificial, esse cenário vem se transformando. Atualmente, a IA pode apoiar diferentes etapas do ciclo de desenvolvimento, proporcionando mais agilidade, clareza e produtividade.

Entretanto, a geração automática de conteúdo ou código não garante que a solução esteja correta, segura ou adequada às necessidades do negócio.

Por isso, é necessário manter a participação dos profissionais em todas as etapas, realizando análises, revisões, testes e validações.

## 3. O papel da Inteligência Artificial no ciclo de desenvolvimento de software

A Inteligência Artificial vem ampliando suas aplicações na Engenharia de Software. Seu uso não está limitado à geração de código, podendo contribuir desde a compreensão de uma necessidade de negócio até a entrega e manutenção de uma solução.

### 3.1 IA no levantamento de requisitos e análise de negócios

A IA pode auxiliar na interpretação das necessidades dos usuários, organização de requisitos, elaboração de histórias de usuário e identificação de regras de negócio.

Também pode apoiar a criação de fluxos de processos, documentação funcional e protótipos de telas (*mockups*).

Esses recursos ajudam a tornar as necessidades mais claras para as equipes, reduzindo dúvidas e facilitando a comunicação entre as áreas de negócio, produto, UX e desenvolvimento.

### 3.2 Geração de código assistida por IA

Ferramentas como GitHub Copilot e Claude podem auxiliar os desenvolvedores na criação de funções, estruturas de código, correção de erros e compreensão de sistemas existentes.

Essas ferramentas também podem atuar como apoio ao desenvolvimento em formato de *pair programming*, sugerindo soluções e acelerando determinadas atividades.

Entretanto, o código gerado pela IA precisa ser revisado, testado e validado pelo desenvolvedor. A utilização dessas ferramentas não elimina a responsabilidade técnica sobre o software produzido.

### 3.3 Inteligência Artificial e testes de software

A IA também pode apoiar a criação de testes automatizados, sugerindo cenários de validação, identificando possíveis condições de erro e auxiliando na elaboração de testes unitários.

Essa aplicação contribui para ampliar a cobertura de testes e identificar problemas antes que as funcionalidades sejam disponibilizadas aos usuários.

Ferramentas como Pytest permitem executar testes automatizados em projetos Python, enquanto a IA pode auxiliar na elaboração e manutenção desses testes.

### 3.4 Automação e CI/CD

A integração e a entrega contínuas, conhecidas como CI/CD, permitem automatizar etapas do processo de desenvolvimento, como execução de testes, construção de aplicações e preparação de versões para implantação.

O GitHub Actions possibilita criar fluxos automatizados associados ao repositório do projeto. Dessa forma, determinadas verificações podem ser executadas automaticamente sempre que alterações são enviadas ao código.

A automação reduz atividades manuais, melhora a consistência do processo e contribui para que problemas sejam identificados mais cedo.

### 3.5 Segurança e responsabilidade no uso da IA

Apesar dos benefícios, a utilização da Inteligência Artificial no desenvolvimento exige cuidados.

Não basta solicitar que uma ferramenta gere um código e utilizá-lo diretamente no sistema. É necessário compreender o que está sendo produzido, verificar se atende aos requisitos e avaliar possíveis falhas ou vulnerabilidades.

Entre os principais cuidados estão:

- Revisar todo código gerado por IA antes de utilizá-lo.
- Validar se a solução atende às regras de negócio.
- Executar testes para identificar possíveis falhas.
- Avaliar vulnerabilidades e riscos de segurança.
- Não compartilhar senhas, tokens, credenciais ou dados confidenciais com ferramentas de IA sem autorização e controles adequados.
- Garantir que as alterações não prejudiquem funcionalidades existentes.
- Manter a responsabilidade técnica e a decisão final com os profissionais envolvidos.

A IA deve ser utilizada como uma ferramenta de apoio, e não como substituta do conhecimento, da análise crítica e da responsabilidade dos profissionais.

4. Pesquisa de caso real: experiências de desenvolvedores da Green Card S/A

Para aproximar a discussão teórica da realidade profissional, foram coletados depoimentos de dois desenvolvedores da Green Card S/A sobre a utilização de ferramentas de Inteligência Artificial e automação no desenvolvimento de software.

Metodologia de coleta: As informações foram obtidas por meio de conversas diretas com os profissionais, realizadas pelo Microsoft Teams em 09/12. Foram solicitados relatos sobre suas experiências práticas com ferramentas de IA, produtividade e automação dos processos de desenvolvimento. Os depoimentos representam experiências individuais dos profissionais e não constituem uma pesquisa quantitativa ou uma avaliação institucional da empresa.

4.1 Experiência com GitHub Copilot e Bitbucket Pipelines

Guilherme Rodrigues Mayer relatou sua experiência com o GitHub Copilot, utilizado como ferramenta de pair programming. Segundo seu depoimento, a ferramenta proporcionou ganhos de velocidade tanto na escrita de pequenos trechos de código quanto na execução de tarefas maiores.

O desenvolvedor estimou uma aceleração de aproximadamente 20% a 30% no desenvolvimento durante sua experiência com a ferramenta.

Também destacou sua utilização na criação de uma prova de conceito de uma API de autenticação, incluindo a documentação técnica em arquivos Markdown.

Posteriormente, a equipe adotou o Claude, considerando que o Copilot apresentava menor ganho em determinadas atividades e elevado consumo de tokens.

Para os processos de CI/CD, o desenvolvedor informou a utilização do Bitbucket Pipelines, solução da Atlassian que oferece recursos de automação semelhantes aos do GitHub Actions.

4.2 Experiência com Claude e Bitbucket Pipelines

Gabriel Dutra de Oliveira informou que a equipe utiliza o Claude como alternativa ao GitHub Copilot para apoiar o desenvolvimento assistido por IA, trabalhando também com uma abordagem orientada por especificações (Spec-Driven).

Segundo o depoimento, a ferramenta contribui para aumentar a produtividade, auxiliar na compreensão de códigos legados e apoiar a elaboração da documentação técnica dos projetos.

Em relação à automação, informou que a equipe utiliza Bitbucket Pipelines para automatizar processos de construção de imagens dos projetos e deploy nos ambientes.

4.3 Análise dos depoimentos

Os relatos demonstram que a adoção de Inteligência Artificial pode contribuir para a produtividade dos desenvolvedores, especialmente na geração de código, compreensão de sistemas existentes e documentação técnica.

Também evidenciam que a escolha das ferramentas depende das necessidades da equipe, da natureza das atividades e dos resultados observados na prática.

Outro ponto importante é a automação dos processos de build e deploy. Embora os profissionais utilizem Bitbucket Pipelines em vez de GitHub Actions, os relatos demonstram a aplicação prática de conceitos de CI/CD.

O depoimento de Guilherme apresenta uma estimativa de ganho de velocidade entre 20% e 30% em sua experiência com GitHub Copilot. Esse resultado é um relato individual, não uma medição independente de produtividade da empresa.

Os depoimentos reforçam que a tecnologia pode apoiar o trabalho dos profissionais, mas a qualidade das entregas depende também de análise, conhecimento técnico, revisão e validação humana.

## 5. O projeto Conecta – Colaboração Inteligente

O Conecta propõe um protótipo para representar o acompanhamento de demandas de TI, considerando as etapas e responsabilidades envolvidas no processo de desenvolvimento de software.

O fluxo de trabalho utilizado como referência considera as seguintes etapas:

1. **Entrada da demanda:** as solicitações podem chegar pelo Freshdesk, por solicitações da diretoria de TI ou por levantamentos realizados com os usuários.
2. **Classificação:** as demandas são encaminhadas para a categoria N3 – Desenvolvimento.
3. **Análise do Product Owner (PO):** avaliação inicial da solicitação e inclusão no backlog.
4. **Discovery:** análise realizada pelo PO em conjunto com UX para compreender a necessidade e estruturar a solução.
5. **Roadmap e priorização:** organização das demandas conforme sua prioridade.
6. **Planejamento da Sprint:** seleção das demandas que serão trabalhadas em ciclos de duas semanas.
7. **Estimativa:** utilização de Planning Poker para estimar o esforço das atividades em pontos.
8. **Organização das tarefas:** registro das atividades na Sprint, com autonomia dos desenvolvedores para se organizarem na execução.
9. **Desenvolvimento:** implementação das funcionalidades.
10. **Code Review:** revisão do código desenvolvido.
11. **Testes:** validação das funcionalidades pela equipe responsável.
12. **Homologação:** avaliação da solução antes da publicação.
13. **Pronto para publicar:** etapa em que a demanda está preparada para implantação.
14. **Deploy:** processo de publicação executado pela equipe de infraestrutura, com acompanhamento e controle do líder técnico.

O acompanhamento dessas etapas permite visualizar a evolução das demandas e identificar possíveis pendências, impedimentos e atrasos.

### 5.1 Aplicação dos conceitos de IA no Conecta

O projeto pretende aplicar os conceitos estudados na disciplina por meio de ferramentas e práticas de desenvolvimento assistido por Inteligência Artificial.

Entre as tecnologias previstas estão:

- **Python:** linguagem utilizada no desenvolvimento do protótipo.
- **GitHub Copilot:** apoio à geração e compreensão de código.
- **Pytest:** execução de testes automatizados.
- **GitHub Actions:** automação da execução dos testes no repositório.
- **Git e GitHub:** versionamento e armazenamento do código-fonte.

A proposta é utilizar a IA como apoio ao desenvolvimento, mantendo a revisão humana e a validação das funcionalidades.

### 5.2 Escopo do protótipo

Na versão inicial, o Conecta será desenvolvido como um protótipo acadêmico para demonstrar o acompanhamento das demandas e suas etapas.

O projeto não prevê, inicialmente, integração real com Freshdesk ou Jira, nem execução de deploy em ambientes corporativos.

O objetivo é representar o fluxo de trabalho de forma organizada e demonstrar a aplicação dos conceitos de Engenharia de Software com apoio de IA.

Os requisitos funcionais e não funcionais, assim como os detalhes do escopo, estão descritos no arquivo [`DOCUMENTO_REQUISITOS.md`](DOCUMENTO_REQUISITOS.md).

## 6. Considerações finais

A Inteligência Artificial representa uma evolução importante na Engenharia de Software, ampliando as possibilidades de automação e apoio às equipes de desenvolvimento.

Sua aplicação vai além da geração de código, alcançando atividades de análise de negócios, levantamento de requisitos, documentação, prototipação, testes e automação de entregas.

As experiências profissionais apresentadas demonstram que essas ferramentas já fazem parte da rotina de desenvolvimento e podem contribuir para melhorar a produtividade e apoiar a compreensão de sistemas.

Entretanto, produtividade não deve ser avaliada apenas pela velocidade de produção. É fundamental garantir que as soluções sejam compreendidas, testadas, seguras e adequadas às necessidades dos usuários.

O Conecta busca aplicar esses conceitos em um protótipo que represente o acompanhamento de demandas de TI, demonstrando como organização, automação, testes e Inteligência Artificial podem trabalhar em conjunto.

O principal aprendizado é que a IA deve trabalhar em parceria com os profissionais, potencializando suas capacidades e contribuindo para um processo de desenvolvimento mais eficiente, organizado e responsável.
