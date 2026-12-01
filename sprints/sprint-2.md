# Sprint 2 — Caderneta Digital

**Período:** 28 de novembro a 1 de dezembro de 2026  
**Objectivo:** Ter a aplicação a arrancar no computador, com entrada por palavra-passe e perfis, gestão de turmas e registo e consulta de alunos.

## 1. Decisão tecnológica e ambiente de desenvolvimento

Após conversarmos e analisarmos as opções disponíveis, decidimos em conjunto utilizar as seguintes tecnologias para o desenvolvimento da Caderneta Digital:

- **Linguagem de programação:** Python.
- **Framework:** Flask 3.
- **Base de dados:** SQLite.
- **ORM:** Flask-SQLAlchemy (SQLAlchemy).
- **Autenticação e gestão de sessões:** Flask-Login.
- **Protecção de formulários:** Flask-WTF.
- **Frontend:** HTML, CSS e JavaScript.
- **Motor de templates:** Jinja2.
- **Testes automatizados:** Pytest.

### Justificação da escolha

Escolhemos estas tecnologias por serem adequadas ao desenvolvimento da aplicação, relativamente simples de utilizar e compatíveis com os conhecimentos e recursos disponíveis para ambas as integrantes da equipa.

O SQLite permite armazenar os dados localmente, enquanto o Flask e o SQLAlchemy facilitam o desenvolvimento da aplicação e a comunicação com a base de dados.

### Ambiente de desenvolvimento

As duas integrantes conseguiram executar a aplicação nos respectivos computadores, confirmando que o ambiente de desenvolvimento está preparado para dar continuidade à Sprint 2.

**Decisão:** ambas concordamos em manter esta stack tecnológica durante o desenvolvimento do projecto.

## 2. Issues da Sprint e ordem de execução

A ordem definida para a implementação é:

1. **Issue #1 — Autenticação e gestão de permissões.**
2. **Issue #2 — Gestão de turmas.**
3. **Issue #3 — Registo e consulta de alunos.**

A ordem é importante porque o registo dos alunos depende da existência de turmas.

## 3. Divisão do trabalho

Divisão proposta pela equipa:

- **Diamonica:** Issue #2 e, em seguida, Issue #3.
- **Elisa:** Issue #1 e, em seguida, apoio à Issue #3.

Cada integrante deve também rever o pull request da colega. A contribuição e as revisões efectivamente realizadas serão registadas na secção 9, com os respectivos links.

## 4. Fluxo de trabalho por issue

Para cada issue, a equipa seguirá este processo:

1. Mover o cartão para **Em curso** no quadro.
2. Criar um ramo específico para a issue, por exemplo `feat/login`, `feat/turmas` ou `feat/alunos`.
3. Fazer commits com mensagens claras.
4. Enviar o ramo para o GitHub (`git push -u origin nome-do-ramo`).
5. Abrir um pull request e incluir `Closes #n` na descrição, substituindo `n` pelo número da issue.
6. Solicitar a revisão da colega e mover o cartão para **Em revisão**.
7. A colega analisa os ficheiros alterados e regista a decisão: **Approve**, **Comment** ou **Request changes**.
8. Fazer o merge apenas depois da aprovação.
9. Actualizar o cartão para **Concluído** depois do merge.

## 5. Critérios para considerar uma issue concluída

Uma issue só será considerada concluída quando:

- Cumprir os critérios de aceitação definidos na issue;
- O pull request tiver sido revisto e aprovado pela colega;
- A funcionalidade funcionar no computador, seguindo as instruções do README;
- A interface tiver sido testada no computador e no telemóvel;
- Forem utilizados apenas dados fictícios.

## 6. Reuniões diárias

Registar uma entrada por pessoa em cada dia de trabalho, com três pontos: o que fez, o que vai fazer e os impedimentos. Cada registo deve ser submetido através de um pull request no próprio dia.

**Nota:** preencher apenas com actividades e impedimentos que realmente aconteceram. Não inventar reuniões, tarefas ou resultados.

### 29 de novembro de 2026

**Diamonica**
- O que fiz:
- O que vou fazer:
- Impedimentos:

**Elisa**
- O que fiz:
- O que vou fazer:
- Impedimentos:

### 30 de novembro de 2026

**Diamonica**
- O que fiz:
- O que vou fazer:
- Impedimentos:

**Elisa**
- O que fiz:
- O que vou fazer:
- Impedimentos:

### 1 de dezembro de 2026

**Diamonica**
- O que fiz:
- O que vou fazer:
- Impedimentos:

**Elisa**
- O que fiz:
- O que vou fazer:
- Impedimentos:

## 7. Revisão da Sprint e retorno do Product Owner

No último dia, a equipa deve enviar ao coordenador, por WhatsApp, imagens ou um vídeo de 1 a 2 minutos a demonstrar as funcionalidades que estiverem efectivamente a funcionar.

- **Material enviado:** A preencher.
- **Data do envio:** A preencher.
- **Retorno recebido:** A preencher.
- **Alterações ou observações a considerar:** A preencher.

Se não houver resposta do coordenador, registar que o Product Owner o representou, conforme definido no guia da Sprint.

## 8. Retrospectiva

Preencher no encerramento da Sprint, com base no que realmente aconteceu.

### O que correu bem

- A preencher.

### O que precisamos de melhorar

- A preencher.

### O que vamos mudar na Sprint 3

- A preencher.

## 9. Contribuições e revisões

Registar os links dos pull requests efectivamente criados e das revisões feitas.

| Integrante 

 Diamonica 
 Elisa 

## 10. Medidas de fluxo

Preencher com dados reais do quadro e do histórico dos pull requests.

- **Trabalho em curso (WIP) máximo observado:** A preencher.
- **Débito (número de issues concluídas):** A preencher.
- **Idade do item mais antigo em curso:** A preencher.
- **Tempo de ciclo das issues concluídas:** A preencher.

## 11. Encerramento e release

Depois do merge final:

1. Confirmar que o código integrado na branch `main` está funcional.
2. Criar a etiqueta `sprint-2`.
3. Em **Releases**, seleccionar **Create a new release**.
4. Definir a tag como `sprint-2` e o target como `main`.

- **Link da release:** A preencher após a criação.

## 12. Utilização de Inteligência Artificial

Se forem utilizadas ferramentas de IA durante o desenvolvimento ou a documentação, registar onde foram utilizadas e confirmar as respostas antes de as aplicar.



