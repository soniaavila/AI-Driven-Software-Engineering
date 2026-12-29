![Testes automatizados](https://github.com/soniaavila/AI-Driven-Software-Engineering/actions/workflows/testes.yml/badge.svg)

# Conecta – Colaboração Inteligente

## 1. Introdução

O **Conecta – Colaboração Inteligente** é um projeto acadêmico desenvolvido na disciplina **AI-Driven Software Engineering**, do curso de Gestão de TI da UniFECAF.

O projeto tem como objetivo demonstrar como a Inteligência Artificial pode contribuir para melhorar o processo de desenvolvimento de software, apoiando atividades como análise de requisitos, documentação, geração de código, testes e automação.

A proposta é desenvolver um protótipo para acompanhar o fluxo de demandas de Tecnologia da Informação (TI), desde a entrada e análise das solicitações até o desenvolvimento, testes, homologação e preparação para publicação.

O Conecta busca representar um processo de trabalho mais organizado, oferecendo visibilidade sobre as demandas, suas etapas, prioridades e andamento.

## 2. Análise do problema

O cenário do desafio apresenta uma empresa em rápido crescimento que desenvolve uma ferramenta de colaboração online. Após uma campanha de marketing que prometeu novas funcionalidades, no último trimestre, a equipe de engenharia passou a ter dificuldade para cumprir o roadmap com a qualidade esperada: quando prioriza a velocidade, os testes diminuem e os bugs aumentam; quando prioriza testes e revisões, as entregas atrasam.

Entre os principais problemas identificados no cenário, destacam-se:

- **Equilíbrio entre velocidade e qualidade:** existe a necessidade de acelerar as entregas, mantendo a confiabilidade e a qualidade do software.
- **Diferentes níveis de experiência:** a equipe conta com profissionais de níveis júnior e pleno, o que exige colaboração, compartilhamento de conhecimento e padronização das práticas de desenvolvimento.
- **Desenvolvimento lento:** muito tempo é gasto com código repetitivo para criar componentes, endpoints e classes.
- **Baixa cobertura de testes automatizados:** a equipe considera a escrita de testes uma atividade demorada e pouco gratificante, o que pode levar à redução da sua prioridade durante o desenvolvimento e dificultar a identificação antecipada de falhas.
- **Code review como gargalo:** a concentração das revisões em determinadas pessoas pode aumentar o tempo de espera para aprovação das alterações.
- **Identificação tardia de bugs:** erros descobertos somente em etapas posteriores do desenvolvimento podem gerar retrabalho, atrasos e maior custo de correção.
- **Inconsistência no código:** diferenças nas formas de implementação podem dificultar a manutenção, a compreensão e a evolução do sistema.

Esses problemas demonstram que a produtividade não depende apenas da velocidade com que o código é escrito, mas também da organização do processo, da qualidade das implementações e da capacidade de identificar falhas antecipadamente.

Nesse contexto, ferramentas de Inteligência Artificial podem contribuir em diferentes etapas do desenvolvimento. O GitHub Copilot pode auxiliar os profissionais na compreensão do código existente, na elaboração de funções, na criação de componentes, endpoints e classes, na padronização de implementações e na criação de testes automatizados. Dessa forma, pode reduzir atividades repetitivas e apoiar tanto profissionais em início de carreira quanto desenvolvedores mais experientes.

O GitHub Actions, por sua vez, permite automatizar a execução dos testes sempre que alterações são enviadas ao repositório. Essa prática ajuda a identificar falhas antes que as mudanças avancem no processo, oferecendo um retorno mais rápido à equipe e reduzindo a dependência de verificações exclusivamente manuais.

A combinação dessas ferramentas pode contribuir para diminuir o retrabalho, melhorar a consistência do código e tornar o processo de desenvolvimento mais eficiente. Entretanto, a utilização da IA não elimina a necessidade de revisão humana, análise crítica e validação das regras de negócio.

Portanto, o desafio consiste em utilizar a Inteligência Artificial e a automação como recursos de apoio para equilibrar produtividade e qualidade, mantendo os profissionais responsáveis pelas decisões técnicas e pela confiabilidade das entregas.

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

Entretanto, é importante destacar que uma cobertura elevada de testes não garante, isoladamente, a qualidade dos testes. Conforme a discussão apresentada por Martin Fowler em seu artigo *Test Coverage*, a cobertura deve ser interpretada como uma métrica de apoio, e não como uma comprovação de que todos os comportamentos importantes foram devidamente validados.

Por isso, além de acompanhar a cobertura, é necessário avaliar se os testes verificam comportamentos relevantes, regras de negócio, condições de erro e resultados esperados.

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

## 4. Pesquisa de caso real: experiências de desenvolvedores de uma empresa do setor de benefícios

Para aproximar a discussão teórica da realidade profissional, foram coletados depoimentos de dois desenvolvedores de uma empresa do setor de benefícios sobre a utilização de ferramentas de Inteligência Artificial e automação no desenvolvimento de software.

**Metodologia de coleta:** as informações foram obtidas por meio de conversas diretas com os profissionais, realizadas pelo Microsoft Teams em 09/12/2026. Foram solicitados relatos sobre suas experiências práticas com ferramentas de IA, produtividade e automação dos processos de desenvolvimento. Os depoimentos representam experiências individuais dos profissionais e não constituem uma pesquisa quantitativa ou uma avaliação institucional da empresa. Os nomes dos profissionais e da organização foram preservados nesta versão por privacidade.

### 4.1 Experiência com GitHub Copilot e Bitbucket Pipelines

O primeiro desenvolvedor relatou sua experiência com o GitHub Copilot, utilizado como ferramenta de *pair programming*. Segundo seu depoimento, a ferramenta proporcionou ganhos de velocidade tanto na escrita de pequenos trechos de código quanto na execução de tarefas maiores.

O desenvolvedor estimou uma aceleração de aproximadamente 20% a 30% no desenvolvimento durante sua experiência com a ferramenta.

Também destacou sua utilização na criação de uma prova de conceito de uma API de autenticação, incluindo a documentação técnica em arquivos Markdown.

Posteriormente, a equipe adotou o Claude, considerando que o Copilot apresentava menor ganho em determinadas atividades e elevado consumo de tokens.

Para os processos de CI/CD, o desenvolvedor informou a utilização do Bitbucket Pipelines, solução da Atlassian que oferece recursos de automação semelhantes aos do GitHub Actions.

### 4.2 Experiência com Claude e Bitbucket Pipelines

O segundo desenvolvedor informou que a equipe utiliza o Claude como alternativa ao GitHub Copilot para apoiar o desenvolvimento assistido por IA, trabalhando também com uma abordagem orientada por especificações (*Spec-Driven*).

Segundo o depoimento, a ferramenta contribui para aumentar a produtividade, auxiliar na compreensão de códigos legados e apoiar a elaboração da documentação técnica dos projetos.

Em relação à automação, informou que a equipe utiliza Bitbucket Pipelines para automatizar processos de construção de imagens dos projetos e deploy nos ambientes.

### 4.3 Análise dos depoimentos

Os relatos demonstram que a adoção de Inteligência Artificial pode contribuir para a produtividade dos desenvolvedores, especialmente na geração de código, compreensão de sistemas existentes e documentação técnica.

Também evidenciam que a escolha das ferramentas depende das necessidades da equipe, da natureza das atividades e dos resultados observados na prática.

Outro ponto importante é a automação dos processos de build e deploy. Embora os profissionais utilizem Bitbucket Pipelines em vez de GitHub Actions, os relatos demonstram a aplicação prática de conceitos de CI/CD.

O primeiro depoimento apresenta uma estimativa de ganho de velocidade entre 20% e 30% na experiência com GitHub Copilot. Esse resultado é um relato individual, não uma medição independente de produtividade da empresa.

Os depoimentos reforçam que a tecnologia pode apoiar o trabalho dos profissionais, mas a qualidade das entregas depende também de análise, conhecimento técnico, revisão e validação humana.

## 5. O projeto Conecta – Colaboração Inteligente

O Conecta – Colaboração Inteligente é um protótipo acadêmico desenvolvido em Python para acompanhar demandas de TI. A aplicação utiliza Streamlit para a interface e SQLite para persistência dos dados.

O quadro Kanban possui nove etapas oficiais:

1. Backlog
2. Discovery
3. Planejamento
4. Desenvolvimento
5. Code Review
6. Testes
7. Homologação
8. Pronto para publicar
9. Deploy

Uma demanda avança somente para a etapa imediatamente seguinte. A única exceção é a devolução de uma demanda em Testes para Desenvolvimento quando um bug é registrado. Avanços e devoluções são armazenados no histórico da demanda.

O cadastro permite registrar título, descrição, origem, número do chamado, solicitante, classificação, responsáveis, necessidade, objetivo, solução proposta, observações UX, estimativa, impedimentos, atrasos e observações. Título e descrição são obrigatórios.

A estimativa é cadastrada por meio de valores 1, 2, 3, 5 ou 7. O protótipo não implementa uma sessão colaborativa de Planning Poker.

A Sprint ativa pode ser iniciada a partir de uma data. O sistema ajusta finais de semana para a próxima segunda-feira e considera dez dias úteis. As demandas pendentes entram automaticamente na Sprint, enquanto demandas elegíveis podem ser incluídas manualmente. O scope inicial corresponde à quantidade de demandas pendentes no início. A finalização exige confirmação e registra concluídas, pendentes e dados de encerramento.

O Burndown apresenta uma linha ideal e uma linha real reconstruída a partir do histórico de status. O cálculo considera a quantidade de demandas, e não os pontos estimados. Demandas em Deploy deixam de contar como trabalho restante, enquanto uma devolução de Testes para Desenvolvimento faz a demanda voltar a ser contabilizada.

A aplicação também apresenta histórico das movimentações das demandas e histórico das Sprints encerradas.

### 5.1 Aplicação dos conceitos de IA no Conecta

O projeto utiliza Python, Streamlit, SQLite, Pytest e GitHub Actions. A documentação do projeto registra o uso do GitHub Copilot para análise do código, apoio à implementação de funções e criação ou ampliação de testes automatizados, além do uso do ChatGPT para planejamento, requisitos e elaboração de prompts.

O GitHub Copilot foi utilizado para analisar a função `validar_mudanca_status()`, propor uma implementação independente e sugerir testes automatizados adicionais. Após revisão e aprovação humana, a implementação proposta foi incorporada ao corpo da função em `regras.py`, em 25/12/2026.

A função valida as transições entre as etapas do Kanban, permitindo somente o avanço para a etapa imediatamente seguinte e rejeitando saltos, retornos, permanência na mesma etapa, status inexistentes e entradas inválidas. A exceção de devolução de Testes para Desenvolvimento por bug permanece tratada em uma função separada.

O Copilot também apoiou a criação do arquivo `Tests/test_validar_mudanca_status_proposta.py`, contendo 91 testes complementares. Os testes originais de `Tests/test_regras.py` foram preservados.

O GitHub Copilot também foi utilizado na análise da função `calcular_linha_ideal_burndown(scope_inicial)`, responsável por gerar os 11 pontos da linha ideal do Burndown. O Copilot analisou a função existente e propôs uma implementação alternativa baseada nos requisitos funcionais. A implementação alternativa foi revisada, mas não incorporada, pois a implementação original já atendia aos requisitos. O Copilot também propôs testes automatizados adicionais, criados exclusivamente no arquivo `Tests/test_burndown_ideal_adicionais.py`. Os 19 testes adicionais foram aprovados, e os 32 testes originais foram preservados sem alterações.

As evidências de utilização do GitHub Copilot estão disponíveis no documento [Evidências de utilização do GitHub Copilot](documentacao/evidencias/Evidencias_Copilot.docx).

As sugestões geradas pela IA foram analisadas e validadas por testes automatizados. A responsabilidade pela revisão e pela confirmação das alterações permanece humana.

### 5.2 Testes e integração contínua

Os testes automatizados cobrem regras de negócio, banco de dados, cadastro completo, interface, Sprints, Burndown, bugs e histórico.

O workflow do GitHub Actions é executado em `push` e `pull_request`. Ele utiliza Ubuntu, configura Python 3.13, instala as dependências e executa `python -m pytest -v`.

Em 28/12/2026, a suíte completa de testes apresentou **358 testes aprovados, sem falhas, em 17,33 segundos**, na execução local do projeto.

### 5.3 Arquitetura e persistência de dados

O Conecta utiliza SQLite para armazenar as demandas, o histórico de movimentações e as informações das Sprints. A camada de persistência está organizada no arquivo `database.py`, responsável pela criação e manutenção das tabelas, execução das operações de cadastro, consulta e atualização, além do gerenciamento dos dados do Burndown.

As operações utilizam consultas SQL parametrizadas, controle de transações e restrições de integridade referencial, contribuindo para a consistência dos dados. O projeto também contempla mecanismos de migração e recuperação de registros, evitando a perda de informações em situações de conflito.

Essa organização separa as regras de negócio da camada de acesso aos dados, facilitando a manutenção, os testes automatizados e a evolução da aplicação.

### 5.4 Escopo do protótipo

O Conecta é um protótipo acadêmico. Não há integração real com Freshdesk ou Jira, nem deploy em ambientes corporativos.

A etapa Deploy representa apenas o status final do Kanban. O projeto não executa publicação externa nem integração com ferramentas de infraestrutura corporativa.

As 14 atividades descritas no fluxo de trabalho representam o contexto do processo acadêmico. Elas não são etapas adicionais do Kanban: o sistema utiliza exatamente as nove etapas oficiais descritas acima.

Os requisitos funcionais e não funcionais, assim como os detalhes do escopo, estão descritos no arquivo [DOCUMENTO_REQUISITOS.md](DOCUMENTO_REQUISITOS.md).

## 6. Como executar o Conecta

Esta seção apresenta as instruções para instalar as dependências, iniciar a aplicação e acessar o Conecta pelo navegador.

### 6.1 Pré-requisitos

Para executar o projeto, é necessário ter instalado:

- Python 3.13.
- Git.

### 6.2 Obter o projeto

Abra o terminal e execute:

```powershell
git clone https://github.com/soniaavila/AI-Driven-Software-Engineering.git
```

Entre na pasta criada:

```powershell
cd AI-Driven-Software-Engineering
```

### 6.3 Criar e ativar o ambiente virtual

Crie o ambiente virtual:

```powershell
python -m venv .venv
```

Ative o ambiente virtual no Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 6.4 Instalar as dependências

Com o ambiente virtual ativado, instale as dependências:

```powershell
python -m pip install -r requirements.txt
```

### 6.5 Iniciar a aplicação

Execute o comando:

```powershell
python -m streamlit run app.py
```

O Streamlit iniciará o servidor local e disponibilizará a aplicação no navegador.

Acesse o endereço:

```text
http://localhost:8501
```

### 6.6 Encerrar a aplicação

Para encerrar a execução, volte ao terminal onde o Streamlit está rodando e pressione `Ctrl + C`.

### 6.7 Executar os testes automatizados

Para executar a suíte de testes do projeto, utilize:

```powershell
python -m pytest Tests/ -v
```

O resultado da execução será apresentado no terminal, indicando os testes aprovados e eventuais falhas.

## 7. Considerações finais

A Inteligência Artificial representa uma evolução importante na Engenharia de Software, ampliando as possibilidades de automação e apoio às equipes de desenvolvimento.

Sua aplicação vai além da geração de código, alcançando atividades de análise de negócios, levantamento de requisitos, documentação, prototipação, testes e automação de entregas.

As experiências profissionais apresentadas demonstram que essas ferramentas já fazem parte da rotina de desenvolvimento e podem contribuir para melhorar a produtividade e apoiar a compreensão de sistemas.

Entretanto, produtividade não deve ser avaliada apenas pela velocidade de produção. É fundamental garantir que as soluções sejam compreendidas, testadas, seguras e adequadas às necessidades dos usuários.

O Conecta busca aplicar esses conceitos em um protótipo que represente o acompanhamento de demandas de TI, demonstrando como organização, automação, testes e Inteligência Artificial podem trabalhar em conjunto.

O principal aprendizado é que a IA deve trabalhar em parceria com os profissionais, potencializando suas capacidades e contribuindo para um processo de desenvolvimento mais eficiente, organizado e responsável.

## 8. Referências

### Artigos científicos

IGNÁCIO, Andrew Carvalho; OLIVEIRA, Lucas da Silva; FRANCEZ, Marcos Paulo Moraes. **Eficiência do uso da inteligência artificial no desenvolvimento de software**. *Advances in Global Innovation & Technology*, v. 2, n. 2, p. 6–16, mar. 2024. DOI: https://doi.org/10.29327/2384439.2.2-1. Disponível em: https://revista.fateczl.edu.br/index.php/git/article/view/69.

### Livros

PRESSMAN, Roger S.; MAXIM, Bruce R. **Engenharia de software: uma abordagem profissional**. 9. ed. Porto Alegre: AMGH, 2021.

### Documentação técnica e guias

GITHUB. **How to use GitHub Copilot for writing and explaining tests**. GitHub Features. Disponível em: https://github.com/features/copilot#writing-and-explaining-tests.

GITHUB. **Building and testing Python**. GitHub Docs. Disponível em: https://docs.github.com/en/actions/automating-builds-and-tests/building-and-testing-python.

PYTHON SOFTWARE FOUNDATION. **Python 3 Documentation**. Disponível em: https://docs.python.org/3/.

STREAMLIT. **Streamlit Documentation**. Disponível em: https://docs.streamlit.io/.

PYTEST. **pytest Documentation**. Disponível em: https://docs.pytest.org/en/stable/.

FOWLER, Martin. **Test Coverage**. 17 abr. 2012. Disponível em: https://martinfowler.com/bliki/TestCoverage.html.

### Vídeos e podcasts

DOGCODE. **GitHub Actions do Zero e na Prática**. YouTube. Disponível em: https://www.youtube.com/watch?v=MIVx1qniNKY.

ALURA. **IA para Devs: “Quando melhor dev você é, melhor você guia a IA”**. Hipsters.Talks, episódio 3. Participantes: Paulo Silveira e Sérgio Lopes. 4 set. 2025. Disponível em: https://www.alura.com.br/podcast/hipsterstech-ia-para-devs-quando-melhor-dev-voce-e-melhor-voce-guia-a-ia-ft-sergio-lopes-hipsters-talks-03-a9797.

### Materiais didáticos

UNIFECAF. **AI-Driven Software Engineering**. Unidade 1, Aula 1; Unidade 2, Aulas 5 e 6. Material didático da disciplina, 2026.