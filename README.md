# CONECTA – Colaboração Inteligente
## Documento Inicial de Visão e Requisitos

**Projeto:** Conecta  
**Contexto:** Empresa do segmento de benefícios  
**Tipo de solução:** Ferramenta de colaboração e acompanhamento de atividades  
**Versão:** 1.0 – Levantamento inicial

### 1. Visão do produto

O Conecta será uma ferramenta de colaboração online destinada a organizar e acompanhar as atividades das equipes de tecnologia de uma empresa de benefícios.

A solução deverá facilitar a distribuição de demandas, a identificação dos responsáveis, o acompanhamento do andamento das atividades e a comunicação entre os profissionais envolvidos.

### 2. Problema identificado

A organização possui quatro equipes de desenvolvimento e diferentes profissionais envolvidos no ciclo de entrega de software.

A necessidade é melhorar a visibilidade das demandas, facilitar o acompanhamento do trabalho e apoiar a colaboração entre as equipes, evitando falta de informação, dificuldade de priorização e demora na identificação de impedimentos.

### 3. Estrutura organizacional considerada

A estrutura informada é composta por:

- 1 Product Owner (PO);
- 4 equipes de desenvolvimento;
- Aproximadamente 4 desenvolvedores por equipe;
- 1 profissional de QA por equipe;
- 1 profissional de UX por equipe;
- 1 líder técnico por equipe;
- 1 área de infraestrutura;
- 1 diretor.

### 4. Público e partes interessadas

**Usuários principais:**

- Colaboradores: profissionais que recebem, executam e atualizam atividades.
- Líderes: profissionais que acompanham as equipes, distribuem atividades e identificam impedimentos.

**Partes interessadas:**

- Product Owner: responsável pela visão, priorização e alinhamento das demandas do produto.
- Líderes técnicos: acompanham o desenvolvimento e apoiam decisões técnicas.
- QA: atua na qualidade e validação das entregas.
- UX: participa das atividades relacionadas à experiência do usuário.
- Infraestrutura: apoia as necessidades de ambientes e operação.
- Diretor: acompanha resultados e visão geral da operação.

### 5. Objetivo do sistema

Disponibilizar uma visão organizada das atividades das equipes, permitindo acompanhar responsáveis, prioridades, status e evolução das demandas.

### 6. Requisitos funcionais iniciais

| Código | Requisito |
|---|---|
| RF01 | O sistema deverá permitir cadastrar demandas e tarefas. |
| RF02 | O sistema deverá permitir identificar a equipe responsável. |
| RF03 | O sistema deverá permitir atribuir um responsável à atividade. |
| RF04 | O sistema deverá permitir definir prioridade. |
| RF05 | O sistema deverá permitir atualizar o status da atividade. |
| RF06 | O sistema deverá permitir consultar atividades por equipe. |
| RF07 | O sistema deverá permitir visualizar atividades em andamento e concluídas. |
| RF08 | O sistema deverá permitir identificar atividades impedidas ou atrasadas. |

### 7. Requisitos não funcionais iniciais

- RNF01 – Usabilidade: a interface deverá ser simples e intuitiva.
- RNF02 – Organização: as informações deverão ser apresentadas de forma clara.
- RNF03 – Segurança: o acesso deverá respeitar os perfis e permissões definidos.
- RNF04 – Manutenibilidade: o código deverá ser organizado para facilitar alterações futuras.
- RNF05 – Qualidade: as funcionalidades deverão possuir testes automatizados.

### 8. Escopo inicial do protótipo

O protótipo deverá demonstrar:

- Cadastro e consulta de tarefas;
- Organização por equipe;
- Atribuição de responsáveis;
- Priorização;
- Atualização de status;
- Execução automatizada de testes com GitHub Actions;
- Apoio do GitHub Copilot na geração e revisão de código e testes.

### 9. Objetivo da aplicação de IA

O GitHub Copilot será utilizado como assistente durante o desenvolvimento, apoiando a criação de código e testes automatizados.

O GitHub Actions será configurado para executar os testes a cada alteração enviada ao repositório.

A proposta é demonstrar como a combinação dessas ferramentas pode reduzir atividades repetitivas, antecipar a identificação de falhas e contribuir para a qualidade das entregas.

### 10. Pontos ainda pendentes de definição

- Como serão distribuídas e priorizadas as demandas?
- O PO terá acesso próprio ao sistema?
- Os líderes poderão visualizar todas as equipes ou apenas suas equipes?
- A infraestrutura e a diretoria terão acesso a painéis específicos?
- Será necessário registrar comentários e histórico das atividades?
