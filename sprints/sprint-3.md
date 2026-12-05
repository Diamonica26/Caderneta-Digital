Sprint 3

Período: 2 a 5 de Dezembro de 2026

1. Planeamento (2 Dez)
Objectivo da Sprint: Trabalhar na issue3, issue4 e issue5

Tecnologia

Flask + SQLite, com SQLAlchemy (a base de dados escolhe-se pela variável DATABASE_URL).

Equipa e responsáveis
Product Owner: Diamonica da Silva
Scrum Master: Elisa Amaro
Developers: Diamonica da Silva e Elisa Amaro
Issues da Sprint:

#3	Registo e consulta de alunos: responsável Elisa Amaro

#4 Registo de ocorrencias escolares: responsavel Elisa Amaro

#5 Associação de vários alunos a uma ocorrencia: responsavel Elisa Amaro

2. Reuniões diárias
2 de Dezembro
- O que foi feito: Trabalho na issue #3 (registo e consulta de alunos). Verificou-se que o registo de alunos, a associação a uma turma, a actualização de dados e a prevenção de duplicados por número de processo já existiam, da issue #2. Foi desenvolvida a página de consulta dos dados de cada aluno e a regra que recusa registos duplicados com o mesmo nome e data de nascimento. Os testes automáticos passaram e o ramo `feat/issue-3-consulta-alunos` foi enviado para o GitHub.
- O que vai ser feito: Não houve planeamento do dia em reunião.
- Impedimentos: Nenhum registado.

3 de Dezembro
Não se realizou reunião diária neste dia.
- O que foi feito: Trabalho na issue #4 (registo de ocorrências escolares). Foi desenvolvido o registo de uma ocorrência com data, descrição detalhada, alunos intervenientes e testemunhas (alunos ou outras pessoas), a lista de ocorrências com filtros por aluno e por período, e a ficha de cada ocorrência. O ramo `feat/issue-4-ocorrencias` foi enviado para o GitHub.
- O que vai ser feito: Não houve planeamento do dia em reunião.
- Impedimentos: O pull request da issue #3 ainda não tinha sido aprovado nem integrado na `main`. Por isso, o ramo da #4 foi criado a partir do ramo da #3 e o seu pull request tem como base esse ramo.

4 de Dezembro

5 de Dezembro
 Não se realizou reunião diária neste dia.
- O que foi feito: Trabalho na issue #5 (associação de vários alunos a uma ocorrência). A selecção de vários alunos, de turmas diferentes, e a sua associação à mesma ocorrência já existiam da #4. Foi acrescentado o histórico de ocorrências na ficha de cada aluno, com ligação para a ficha de cada ocorrência, e um botão que abre o formulário de nova ocorrência com o aluno já seleccionado. O ramo `feat/issue-5-associacao-alunos` foi enviado para o GitHub.
- O que vai ser feito: Fecho da Sprint 3 (revisão, retrospectiva, contribuições e métricas) no `sprint-3.md`.
- Impedimentos:  Os pull requests das issues #3 e #4 não foram aprovados até ao fim da Sprint, por isso nenhum foi integrado na `main`. O pull request da #5 depende do da #4, e o da #4 depende do da #3, pelo que as três issues ficaram em revisão.

3. Revisão da Sprint (5 Dez)

A revisão foi feita por Elisa Amaro, sem reunião com a Diamoniva da Silva, a partir do estado das issues e dos pull requests no GitHub.

4. Retrospectiva (5 Dez)
- O que correu bem: As três issues foram desenvolvidas e enviadas para o GitHub, cada uma no seu ramo e com o seu pull request, com testes automáticos.
- O que pode melhorar: Não se realizaram reuniões diárias. Os pull requests das #3 e #4 não foram revistos a tempo, o que obrigou a encadear os ramos (#5 sobre #4, e #4 sobre #3).
- Acções para a próxima Sprint: Fazer uma reunião curta por dia, combinar um prazo para a revisão de cada pull request, e registar o planeamento no primeiro dia da Sprint.
5. Contribuições (5 Dez)
Membro	Contribuição
Diamonica da Silva	
Elisa Amaro	[Desenvolvimento de toda sprint 3]
6. Métricas (5 Dez)



7. Etiqueta (5 Dez)
