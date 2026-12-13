# SPRINT 5 – CADERNETA DIGITAL DO COORDENADOR DE TURNO

**Período:** 10 a 13 de Dezembro de 2026 (Semanas simuladas 9 e 10)

**Registo no GitHub:** o planeamento foi registado a 10 de Dezembro de 2026 (commit `fde455d`, ramo `doc/sprint-5`). Os registos dos dias 12 e 13 e as secções 4 a 8 foram escritas a 13 de Dezembro, a partir do histórico do Git e do GitHub, e não no próprio dia de cada acontecimento.

## 1. OBJECTIVO DA SPRINT

Concluir o produto mínimo, com o registo de ocorrências com vários alunos e testemunhas, as medidas com acompanhamento do cumprimento, o histórico do aluno e uma interface acessível testada no computador e no telemóvel, e entregar o README, o relatório e a documentação completos até 13 de Dezembro.

## 2. PLANEAMENTO DA SPRINT

**Data do planeamento:** 10 de Dezembro de 2026

### Issues escolhidas

Os números e títulos abaixo seguem os testes e o código do repositório; confirmar contra as issues no GitHub.

| Issue | Tema | Concluída por |
|---|---|---|
| #7 | Registo de medidas aplicadas | PR #26 |
| #22 | Acompanhamento do cumprimento das medidas | PR #26 |
| #20 | Consulta do histórico do aluno | PR #26 |
| #21 | Registo de testemunhas e intervenientes (professores, funcionários e alunos) | PR #26 e PR #30 (acrescentar aluno a uma ocorrência já registada) |
| Interface usável e acessível | Contraste, etiquetas, teclado e telemóvel | PR #26 e PR #28 |

Issues vindas das sprints anteriores: a #7 (medidas) foi antecipada na Sprint 4 e só ficou concluída nesta sprint. As issues #3, #4 e #5 (Sprint 3) foram integradas na `main` a 12 de Dezembro.

### Tarefas de documentação e entrega

- Completar o README (instalação, manual do utilizador e relatório de testes).
- Completar o `processo.md`.
- Escrever o relatório em PDF, com as 14 actividades, as fontes e as evidências do Scrum, do Kanban e do Git.
- Enviar o e-mail com o assunto e o nome do ficheiro no formato pedido, até 13 de Dezembro às 23h59.

### Decisões de planeamento

- **Ordem:** primeiro as ocorrências com vários alunos (#4 e #5), porque as medidas, as testemunhas e o histórico dependem delas. A interface acessível fecha a sprint.
- **Fora do âmbito (salvo se sobrar tempo):** encarregados de educação, contactos, reuniões e lembretes, e relatórios por turma.
- **Risco:** muitas funcionalidades em 4 dias, e a sprint termina na data da entrega. Se alguma não couber, fica fora do produto e não se dá como pronta.

### Definição de Pronto

Cada issue só é concluída se cumprir os critérios de aceitação, tiver pull request revisto por outra pessoa, funcionar localmente seguindo o README, ter sido verificada no computador e no telemóvel e usar dados fictícios.

## 3. REGISTOS DIÁRIOS

Formato: o que fiz, o que vou fazer e que impedimentos tenho, por membro.

### DIA 10 DE DEZEMBRO DE 2026

| Membro | O que fiz | O que vou fazer | Impedimentos |
|---|---|---|---|
| Diamonica Carolina da Silva | Registei o planeamento da Sprint 5 (commit `fde455d`) | Concluir as funcionalidades das medidas | Sem registo |
| Elisa Amaro Luqueni | Sem registo | Sem registo | Sem registo |

### DIA 11 DE DEZEMBRO DE 2026

Sem registo no próprio dia. Não houve reunião diária registada.

### DIA 12 DE DEZEMBRO DE 2026

| Membro | O que fiz | O que vou fazer | Impedimentos |
|---|---|---|---|
| Diamonica Carolina da Silva | Fechei as funcionalidades de medidas, histórico e intervenientes, corri os 124 testes, testei no computador e abri o PR #26 | Preparar a publicação na Vercel | O Python não estava instalado. Registo feito a 13 de Dezembro |
| Elisa Amaro Luqueni | Foram integrados na `main` os pull requests pendentes das sprints anteriores (#8, #9, #13, #15 e #16) | Fechar as issues #20 e #21 e os testes | Pull requests por rever. Registo feito a 13 de Dezembro |

### DIA 13 DE DEZEMBRO DE 2026

| Membro | O que fiz | O que vou fazer | Impedimentos |
|---|---|---|---|
| Diamonica Carolina da Silva | Preparei o código para a Vercel e apliquei o novo visual (PR #28) | Publicar e testar na Vercel | O PR precisava de revisão e merge |
| Elisa Amaro Luqueni | Acrescentei a possibilidade de juntar um aluno a uma ocorrência já registada (PR #30) e os testes das issues #7, #20 e #21 (PR #31); publiquei a aplicação na Vercel com base de dados PostgreSQL (Neon), criei os utilizadores e testei-a no computador e num iPhone 15 | Fechar o relatório e o envio | A ligação à base de dados exigiu configurar as variáveis na Vercel |

## 4. REVISÃO DA SPRINT

**Data:** 13 de Dezembro de 2026

**O que foi demonstrado:** o produto mínimo completo, com os cinco módulos (autenticação por perfis, turmas e alunos, ocorrências com vários alunos, medidas aplicadas e histórico do aluno), 177 testes automáticos a passar e a aplicação publicada em https://caderneta-digital-peach.vercel.app, com dados fictícios.

**Demonstração enviada ao coordenador de turno:** [PREENCHER: se enviaram imagens ou vídeo, e a data; se não, escrever «não enviada»]

**Retorno recebido:** [PREENCHER. Se não houver retorno, escrever: «Não houve retorno, por isso o Product Owner representou o coordenador de turno.»]

**Alterações à lista do produto:** ficam para versões seguintes os encarregados de educação e os contactos, as reuniões, os lembretes e os relatórios por turma.

## 5. RETROSPECTIVA DA SPRINT

**Data:** 13 de Dezembro de 2026

**O que correu bem:** a retoma do trabalho e a conclusão dos cinco módulos, com testes automáticos e a aplicação publicada.

**O que pode ser melhorado:** não acumular trabalho para o fim da sprint e rever cada pull request antes do merge. Os registos diários e as revisões de código ficaram incompletos.

**O que levamos para trabalhos futuros:** limitar o trabalho em curso, combinar um prazo de 24 horas para rever cada pull request e registar o trabalho no próprio dia.

**Desafio a vigiar (`processo.md`):** a falta de experiência com as ferramentas e o processo (cartões parados, registos por preencher e pedidos de integração acumulados). A 12 de Dezembro havia 7 cartões em curso, o que mostra o problema que o limite de trabalho em curso pretende evitar.

## 6. CONTRIBUIÇÃO DOS MEMBROS

**Diamonica Carolina da Silva**
- **Contribuição:** fecho do produto mínimo (PR #26), preparação para a Vercel e novo visual (PR #28). Usei IA (Claude) para o código, os testes e a orientação.
- **Revisão de código feita a um colega:** [PREENCHER: link]

**Elisa Amaro Luqueni**
- **Contribuição:** acrescentar aluno a uma ocorrência (PR #30), testes das issues #7, #20 e #21 (PR #31), publicação na Vercel com PostgreSQL (Neon) e fecho do relatório. Usei IA (Claude) para código, testes e orientação nos passos de publicação.
- **Revisão de código feita a um colega:** [PREENCHER: link]

## 7. MEDIDAS DE FLUXO

| Medida | Valor | Como se calcula |
|---|---|---|
| Trabalho em curso (WIP), máximo atingido | 7 (quadro de 12 de Dezembro) | Maior número de cartões ao mesmo tempo em curso e em revisão |
| Débito (itens concluídos na sprint) | 8 (#3, #4, #5, #7, #20, #21, #22 e #23) | Número de cartões concluídos |
| Idade do item mais antigo ainda em curso | Nenhum em curso no fim da sprint | Data de hoje menos a data de início |
| Tempo de ciclo: issue #1 | 3 dias (29/11 a 01/12) | Data de fim menos data de início, contando também o dia de início |
| Tempo de ciclo: issue #4 | 10 dias (03/12 a 12/12) | Igual |
| Tempo de ciclo: issue #5 | 8 dias (05/12 a 12/12) | Igual |

**Interpretação:** o código era escrito num dia ou dois, mas esperava muito tempo até ser integrado: a revisão e o merge foram o estrangulamento. O débito concentrou-se nesta última sprint, o que aumentou o risco. Numa próxima iteração, limitaríamos o trabalho em curso e marcaríamos um prazo de 24 horas para rever cada pull request.

## 8. ETIQUETA DA SPRINT

```bash
git tag sprint-5 c5a6f41
git push --tags
```

**Estado:** criada, sobre o commit `c5a6f41` (13 de Dezembro de 2026, merge do PR #28).

## 9. LISTA DE ENTREGA FINAL

- [x] Os cinco módulos funcionam localmente, seguindo o README
- [ ] README com instalação, manual do utilizador, relatório de testes e utilizadores de teste
- [ ] processo.md completo, sem campos por preencher
- [x] Etiquetas sprint-1 a sprint-5 na main
- [ ] Ficheiros sprints/sprint-1.md a sprint-5.md completos
- [ ] Todas as issues têm sprint atribuída e estão ligadas a pull requests revistos
- [ ] O quadro é público e o judsonp tem permissão Write
- [ ] Vistas «Lista do produto» e «Sprint actual»
- [x] Interface testada no computador e no telemóvel (iPhone 15, Safari)
- [x] Todos os dados são fictícios
- [ ] Relatório em PDF com as 14 actividades, as fontes e as imagens de evidência
- [ ] E-mail com o assunto e o nome do ficheiro no formato pedido, enviado até 13 de Dezembro às 23h59
