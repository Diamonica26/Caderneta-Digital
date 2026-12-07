# DOCUMENTO DE REQUISITOS – CADERNETA DIGITAL DO COORDENADOR DE TURNO

**Projecto:** Engenharia de Software I, Lab #02
**Grupo:** [PREENCHER: turma e número do grupo]
**Membros:** Diamonica Carolina da Silva (Product Owner e Developer) · Elisa Amaro Luqueni (Scrum Master e Developer)
**Versão:** 1.0

> **Nota de transparência.** Este documento devia ter ficado pronto na Sprint 1 (24 a 27 de Novembro de 2026). Foi escrito em 7 de Dezembro de 2026, durante a Sprint 4, e a data real do registo é a do pull request [PREENCHER: link e data]. Os pontos marcados como **proposta** são decisões do grupo que o Product Owner deve confirmar com o coordenador de turno.

---

## 1. Introdução

### 1.1 Objectivo

Este documento descreve o que a Caderneta Digital deve fazer e com que qualidade. Parte dos 15 pedidos do coordenador de turno e dos três cenários de utilização do enunciado, e acrescenta os actores, os perfis, os requisitos não funcionais, as histórias de utilizador com critérios de aceitação e o diagrama de casos de uso.

### 1.2 Âmbito

Aplicação web, usável no computador e no telemóvel, para o coordenador de turno de uma instituição de ensino médio técnico-profissional gerir alunos, turmas, ocorrências escolares, medidas aplicadas, contactos com encarregados e reuniões de acompanhamento.

### 1.3 Fontes

- Enunciado do Lab #02, secção 3 (Objectivo) e secção 4 (Pedidos do coordenador de turno e cenários de utilização).
- Produto mínimo obrigatório (cinco módulos) da mesma secção.
- Sommerville, *Software Engineering*, capítulos 3, 4 e 5.

### 1.4 Os três cenários de utilização

1. **Discussão no intervalo.** Três alunos de turmas diferentes envolvem-se numa discussão, com um professor e um funcionário a assistir. O coordenador regista o que aconteceu, quem esteve envolvido e quem testemunhou.
2. **Acompanhamento.** Uma semana depois, o coordenador quer saber se a medida aplicada a um dos alunos foi cumprida e se o encarregado de educação já foi contactado.
3. **Fim do trimestre.** A direcção pede um resumo das ocorrências por turma.

---

## 2. Actores e perfis de utilizador

### 2.1 Utilizadores do sistema (perfis)

| Perfil | Quem é | O que faz na aplicação |
|---|---|---|
| **Administrador** | Pessoa responsável pela configuração da aplicação | Cria e gere utilizadores e perfis; configura turnos, cursos, classes e turmas; pode também registar alunos |
| **Coordenador de turno** | Utilizador principal, que acompanha os alunos do turno | Regista alunos, encarregados, ocorrências, testemunhas, medidas, contactos e reuniões; consulta o histórico e os relatórios |
| **Direcção** | Responsável da escola que acompanha os resultados | Só consulta: histórico dos alunos e relatórios; não altera dados |

### 2.2 Actores externos (não entram na aplicação)

| Actor | Papel no processo |
|---|---|
| **Professor ou funcionário** | Pode ser interveniente ou testemunha de uma ocorrência; é registado pelo coordenador |
| **Encarregado de educação** | É contactado e informado; o coordenador regista os contactos feitos |
| **Aluno** | É o objecto do registo (envolvido numa ocorrência, sujeito a medidas); não tem conta |

### 2.3 Permissões por perfil (proposta)

| Funcionalidade | Administrador | Coordenador de turno | Direcção |
|---|---|---|---|
| Entrar e sair | Sim | Sim | Sim |
| Gerir utilizadores e perfis | Sim | Não | Não |
| Gerir turnos, cursos, classes e turmas | Sim | Sim | Não |
| Registar e consultar alunos | Sim | Sim | Não |
| Registar e associar encarregados | Não | Sim | Não |
| Registar ocorrências, associar alunos e testemunhas | Não | Sim | Não |
| Registar medidas e acompanhar o cumprimento | Não | Sim | Não |
| Registar contactos com encarregados | Não | Sim | Não |
| Agendar reuniões e receber lembretes | Não | Sim | Não |
| Consultar o histórico do aluno | Não | Sim | Só ver |
| Gerar relatórios e indicadores | Não | Sim | Só ver |

---

## 3. Requisitos funcionais

A coluna «Prioridade» separa o **produto mínimo** (os cinco módulos obrigatórios) do que fica como **extra**, para ser feito se houver tempo.

| ID | Requisito | Pedido de origem | Prioridade |
|---|---|---|---|
| RF01 | O sistema deve permitir entrar com utilizador e palavra-passe | Gerir utilizadores e permissões | Produto mínimo |
| RF02 | O sistema deve limitar cada página e acção ao perfil autorizado | Gerir utilizadores e permissões | Produto mínimo |
| RF03 | O administrador deve poder criar, editar e desactivar utilizadores e atribuir-lhes um perfil | Gerir utilizadores e permissões | Produto mínimo |
| RF04 | O utilizador deve poder terminar a sessão | Gerir utilizadores e permissões | Produto mínimo |
| RF05 | O sistema deve permitir gerir turnos, cursos, classes e turmas | Gerir turnos, cursos, classes e turmas | Produto mínimo |
| RF06 | O sistema deve permitir registar, editar e consultar alunos, cada um numa turma | Registar e consultar alunos | Produto mínimo |
| RF07 | O sistema deve permitir pesquisar alunos por nome e filtrar por turma | Registar e consultar alunos | Produto mínimo |
| RF08 | O sistema deve permitir registar encarregados de educação e associá-los a um ou mais alunos | Registar e associar encarregados | Extra |
| RF09 | O sistema deve permitir registar uma ocorrência com data, hora, local e descrição detalhada do que aconteceu | Registar ocorrências; descrever os acontecimentos | Produto mínimo |
| RF10 | O sistema deve permitir associar dois ou mais alunos, mesmo de turmas diferentes, à mesma ocorrência | Associar vários alunos a uma ocorrência | Produto mínimo |
| RF11 | O sistema deve permitir registar testemunhas e intervenientes de uma ocorrência, com o papel de cada um | Registar testemunhas e intervenientes | Produto mínimo (parte do registo de ocorrências) |
| RF12 | O sistema deve permitir registar medidas e decisões ligadas a uma ocorrência e a um aluno, com responsável e data | Registar medidas e decisões | Produto mínimo |
| RF13 | O sistema deve permitir indicar se uma medida está pendente, cumprida ou não cumprida, e listar as pendentes | Acompanhar o cumprimento das medidas | Produto mínimo |
| RF14 | O sistema deve permitir registar contactos com encarregados (data, forma de contacto e resumo) | Registar contactos com encarregados | Extra |
| RF15 | O sistema deve permitir agendar reuniões com data, hora e participantes | Agendar reuniões | Extra |
| RF16 | O sistema deve mostrar lembretes dentro da aplicação | Enviar notificações e lembretes | Extra (só dentro da aplicação) |
| RF17 | O sistema deve mostrar o histórico individual de um aluno, com ocorrências e medidas por ordem de data | Consultar o histórico individual | Produto mínimo |
| RF18 | O sistema deve mostrar o número de ocorrências por turma num período escolhido | Gerar relatórios e indicadores | Extra |

---

## 4. Requisitos não funcionais

| ID | Categoria | Requisito | Como se verifica |
|---|---|---|---|
| RNF01 | Usabilidade | As tarefas principais (por exemplo, registar uma ocorrência) fazem-se em poucos passos, com nomes claros nos menus e nos botões | Teste com a colega, sem ajuda |
| RNF02 | Usabilidade | As mensagens de erro explicam o que está errado e como corrigir | Testar campos vazios e inválidos |
| RNF03 | Usabilidade | A aplicação funciona no computador e no telemóvel, com o ecrã a adaptar-se à largura | Testar nos dois e registar no relatório de testes |
| RNF04 | Acessibilidade | O contraste entre texto e fundo é de pelo menos 4,5:1 (nível AA das WCAG 2.1) | Verificar as cores com um medidor de contraste |
| RNF05 | Acessibilidade | Toda a aplicação pode ser usada só com o teclado, com o foco sempre visível | Percorrer as páginas só com a tecla Tab |
| RNF06 | Acessibilidade | Todos os campos têm etiqueta, e as imagens que transmitem informação têm texto alternativo | Revisão das páginas |
| RNF07 | Segurança | As palavras-passe são guardadas só como hash, nunca em texto simples | Ver a base de dados |
| RNF08 | Segurança | O acesso por perfil é verificado no servidor, e não só escondendo ligações | Testar o endereço de uma página de outro perfil |
| RNF09 | Segurança | A mensagem de erro do início de sessão não diz se falhou o utilizador ou a palavra-passe | Testar com dados errados |
| RNF10 | Segurança | Os formulários estão protegidos contra pedidos forjados (CSRF) e a sessão pode ser terminada | Testes automáticos |
| RNF11 | Protecção de dados | Os testes e a demonstração usam só dados fictícios (Lei n.º 22/11, de 17 de Junho) | Revisão dos dados de teste |
| RNF12 | Portabilidade | A aplicação arranca localmente seguindo o README, e a base de dados pode ser trocada sem reescrever o código, para permitir a publicação | Seguir o README num computador limpo |
| RNF13 | Manutenibilidade | O código está em ramos, revisto por outro membro, com testes automáticos | Histórico do GitHub |
| RNF14 | Fiabilidade | Os campos obrigatórios são validados antes de guardar, e os dados guardados não se perdem ao fechar a aplicação | Testes de registo e consulta |

---

## 5. Histórias de utilizador e critérios de aceitação

Formato: «Como *tipo de utilizador*, quero *acção*, para *benefício*». Cada história vai para uma issue do GitHub.

Estado do quadro em 7 de Dezembro de 2026: as issues #1, #2, #3, #4, #5 e #7 correspondem às histórias indicadas abaixo. A #6 tem o mesmo título da #5 e parece ser uma duplicada. As histórias marcadas «ainda não existe (criar)» precisam de uma issue cada, e o número deve ser preenchido quando forem criadas.

### 5.1 Resumo e ligação às issues

| ID | História | Requisitos | Sprint prevista | Issue |
|---|---|---|---|---|
| US01 | Entrar e sair | RF01, RF04 | 2 | #1 Autenticação e gestão de permissões |
| US02 | Acesso por perfil | RF02 | 2 | #1 Autenticação e gestão de permissões |
| US03 | Gerir utilizadores e perfis | RF03 | 2 | #1 Autenticação e gestão de permissões |
| US04 | Gerir turnos, cursos, classes e turmas | RF05 | 2 | #2 Gestão de turmas |
| US05 | Registar e consultar alunos | RF06, RF07 | 2 | #3 Registo e consulta de alunos |
| US06 | Registar uma ocorrência escolar | RF09 | 3 | #4 Registo de ocorrências escolares |
| US07 | Associar vários alunos a uma ocorrência | RF10 | 3 | #5 Associação de vários alunos a uma ocorrência |
| US08 | Registar testemunhas e intervenientes | RF11 | 3 | ainda não existe (criar) |
| US09 | Registar medidas e decisões | RF12 | 4 | #7 Registo de medidas aplicadas |
| US10 | Acompanhar o cumprimento das medidas | RF13 | 4 | ainda não existe (criar) |
| US11 | Consultar o histórico do aluno | RF17 | 4 | ainda não existe (criar) |
| US12 | Interface usável e acessível | RNF01 a RNF06 | 4 | ainda não existe (criar) |
| US13 | Registar e associar encarregados | RF08 | 5 | ainda não existe (criar) |
| US14 | Registar contactos com encarregados | RF14 | 5 | ainda não existe (criar) |
| US15 | Agendar reuniões e receber lembretes | RF15, RF16 | 5 | ainda não existe (criar) |
| US16 | Relatório de ocorrências por turma | RF18 | 5 | ainda não existe (criar) |

### 5.2 Produto mínimo

| ID | História de utilizador | Critérios de aceitação |
|---|---|---|
| **US01** | **Entrar e sair**<br>Como utilizador registado, quero entrar com o meu utilizador e a minha palavra-passe, para que só pessoas autorizadas acedam à Caderneta. | ☐ Com dados correctos, o utilizador entra e vê o seu nome e o seu perfil.<br>☐ Com dados errados, aparece uma mensagem que explica o problema, sem dizer qual dos campos falhou.<br>☐ Uma conta desactivada não consegue entrar.<br>☐ O utilizador consegue terminar a sessão, e depois já não acede às páginas internas. |
| **US02** | **Acesso por perfil**<br>Como administrador, quero que cada perfil só veja e faça o que lhe é permitido, para proteger os dados dos alunos. | ☐ Sem sessão, qualquer página interna leva ao início de sessão.<br>☐ Um perfil sem permissão que escreve o endereço de outra página recebe a mensagem de acesso negado.<br>☐ O menu mostra só os módulos do perfil do utilizador.<br>☐ As permissões seguem a tabela da secção 2.3. |
| **US03** | **Gerir utilizadores e perfis**<br>Como administrador, quero criar utilizadores e atribuir-lhes um perfil, para que cada pessoa tenha a sua conta. | ☐ O administrador cria, edita e desactiva utilizadores.<br>☐ O nome de utilizador é único e a palavra-passe tem pelo menos 8 caracteres.<br>☐ O administrador não pode desactivar a sua própria conta.<br>☐ As palavras-passe ficam guardadas só como hash. |
| **US04** | **Gerir turnos, cursos, classes e turmas**<br>Como coordenador de turno, quero registar turnos, cursos, classes e turmas, para organizar os alunos. | ☐ É possível criar, editar e consultar turmas.<br>☐ Cada turma fica associada a um turno, a um curso e a uma classe.<br>☐ Não se podem criar duas turmas iguais.<br>☐ Os campos obrigatórios têm etiqueta e mensagens de erro claras. |
| **US05** | **Registar e consultar alunos**<br>Como coordenador de turno, quero registar e consultar alunos, para os identificar rapidamente. | ☐ É possível registar um aluno (dados fictícios) e associá-lo a uma turma existente.<br>☐ Não é possível registar dois alunos com o mesmo número de processo.<br>☐ Há pesquisa por nome e filtro por turma.<br>☐ A lista funciona no computador e no telemóvel. |
| **US06** | **Registar uma ocorrência escolar**<br>Como coordenador de turno, quero registar uma ocorrência com a descrição detalhada do que aconteceu, para ter o registo guardado e consultável. | ☐ A ocorrência tem data, hora, local e descrição.<br>☐ Os campos obrigatórios são validados antes de guardar.<br>☐ A ocorrência guardada aparece numa lista e pode ser aberta para consulta.<br>☐ Só o coordenador de turno consegue registar ocorrências. |
| **US07** | **Associar vários alunos a uma ocorrência**<br>Como coordenador de turno, quero associar vários alunos à mesma ocorrência, para registar um acontecimento que envolveu mais do que um aluno. | ☐ É possível associar dois ou mais alunos, mesmo de turmas diferentes.<br>☐ Um aluno não pode ser associado duas vezes à mesma ocorrência.<br>☐ A ocorrência aparece no histórico de cada um dos alunos associados. |
| **US08** | **Registar testemunhas e intervenientes**<br>Como coordenador de turno, quero registar as testemunhas e os intervenientes de uma ocorrência, para ter um registo completo do que aconteceu. | ☐ É possível acrescentar professores, funcionários ou alunos, cada um com o seu papel (interveniente ou testemunha).<br>☐ Aparecem na consulta da ocorrência.<br>☐ Uma ocorrência pode ficar sem testemunhas. |
| **US09** | **Registar medidas e decisões**<br>Como coordenador de turno, quero registar as medidas e as decisões tomadas numa ocorrência, para ficarem documentadas. | ☐ Cada medida fica ligada a uma ocorrência e a um aluno.<br>☐ Tem descrição, data e responsável.<br>☐ Aparece na consulta da ocorrência. |
| **US10** | **Acompanhar o cumprimento das medidas**<br>Como coordenador de turno, quero ver se uma medida foi cumprida, para saber o que ainda está pendente. | ☐ Cada medida tem estado: pendente, cumprida ou não cumprida.<br>☐ É possível alterar o estado e acrescentar uma nota.<br>☐ Há uma lista das medidas pendentes. |
| **US11** | **Consultar o histórico do aluno**<br>Como coordenador de turno ou membro da direcção, quero consultar o histórico de um aluno, para ver as ocorrências e as medidas que teve. | ☐ Mostra as ocorrências e as medidas do aluno, por ordem de data.<br>☐ Permite abrir cada ocorrência.<br>☐ A direcção só pode ver, e não alterar.<br>☐ Os outros perfis não acedem. |
| **US12** | **Interface usável e acessível**<br>Como utilizador, quero uma interface fácil de usar e acessível, para trabalhar sem dificuldades no computador e no telemóvel. | ☐ O contraste entre texto e fundo é de pelo menos 4,5:1.<br>☐ Toda a aplicação pode ser usada só com o teclado, e o foco é visível.<br>☐ Todos os campos têm etiqueta e os erros explicam como corrigir.<br>☐ A interface foi testada no computador e no telemóvel, e o resultado está no relatório de testes. |

### 5.3 Extras (se houver tempo)

| ID | História de utilizador | Critérios de aceitação |
|---|---|---|
| **US13** | **Registar e associar encarregados**<br>Como coordenador de turno, quero registar os encarregados de educação e associá-los aos alunos, para saber a quem contactar. | ☐ Cada encarregado fica associado a um ou mais alunos.<br>☐ Um aluno pode ter mais do que um encarregado.<br>☐ Os contactos (telefone) são fictícios nos testes. |
| **US14** | **Registar contactos com encarregados**<br>Como coordenador de turno, quero registar os contactos feitos com os encarregados, para saber se foram informados. | ☐ Cada contacto tem data, forma de contacto e resumo.<br>☐ A informação aparece no histórico do aluno. |
| **US15** | **Agendar reuniões e receber lembretes**<br>Como coordenador de turno, quero agendar reuniões e ver lembretes, para não me esquecer de acompanhamentos. | ☐ É possível agendar uma reunião com data, hora e participantes.<br>☐ Os lembretes aparecem dentro da aplicação. |
| **US16** | **Relatório de ocorrências por turma**<br>Como membro da direcção, quero um resumo das ocorrências por turma, para acompanhar o trimestre. | ☐ Mostra o número de ocorrências por turma num período escolhido.<br>☐ A direcção só pode ver, e não alterar. |

---

## 6. Ordem da lista do produto e justificação

| Sprint | Histórias | Porquê nesta ordem |
|---|---|---|
| 2 | US01 a US05 | Tudo o resto depende de utilizadores com perfil, de turmas e de alunos. Sem isto não se regista nada |
| 3 | US06 a US08 | É o pedido central do coordenador (cenário 1) e depende dos alunos |
| 4 | US09 a US12 | Fecha o produto mínimo: as medidas, o histórico e a verificação de usabilidade e acessibilidade |
| 5 | US13 a US16 | Não fazem parte do produto mínimo; só se houver tempo |

**Acrescentado (proposta).** O perfil **Direcção** não está nos 15 pedidos, mas o cenário 3 mostra que a direcção precisa de consultar resumos sem alterar dados. Também acrescentámos o **papel** de cada pessoa na ocorrência (interveniente ou testemunha), porque o cenário 1 distingue os dois.

**Limitado (proposta).** O pedido «enviar notificações e lembretes» fica limitado a lembretes **dentro da aplicação**. O envio por e-mail ou SMS exige serviços externos que não cabem em 20 dias nem se podem usar com dados reais.

**Adiado.** Encarregados, contactos, reuniões e relatórios (US13 a US16) ficam para o fim, porque não pertencem aos cinco módulos obrigatórios. Não foram rejeitados.

---

## 7. Diagrama de casos de uso

![Diagrama de casos de uso da Caderneta Digital](casos-de-uso.png)

### 7.1 Lista de casos de uso

| ID | Caso de uso | Actores | Requisitos |
|---|---|---|---|
| UC01 | Autenticar-se | Administrador, Coordenador, Direcção | RF01, RF04 |
| UC02 | Gerir utilizadores e perfis | Administrador | RF03 |
| UC03 | Gerir turnos, cursos, classes e turmas | Administrador, Coordenador | RF05 |
| UC04 | Registar e consultar alunos | Administrador, Coordenador | RF06, RF07 |
| UC05 | Registar e associar encarregados | Coordenador | RF08 |
| UC06 | Registar ocorrência escolar | Coordenador | RF09 |
| UC07 | Associar vários alunos à ocorrência | (incluído em UC06) | RF10 |
| UC08 | Registar testemunhas e intervenientes | (incluído em UC06) | RF11 |
| UC09 | Registar medidas e decisões | Coordenador | RF12 |
| UC10 | Acompanhar o cumprimento das medidas | Coordenador | RF13 |
| UC11 | Registar contactos com encarregados | Coordenador | RF14 |
| UC12 | Agendar reuniões e receber lembretes | Coordenador | RF15, RF16 |
| UC13 | Consultar o histórico do aluno | Coordenador, Direcção | RF17 |
| UC14 | Gerar relatórios e indicadores | Coordenador, Direcção | RF18 |

Relações «include»: **UC06 inclui UC07 e UC08**. Uma ocorrência só fica completa com os alunos associados (UC07), e as testemunhas e os intervenientes (UC08) fazem parte do mesmo registo.

### 7.2 Especificação do caso de uso UC06 · Registar ocorrência escolar (cenário 1)

| Campo | Descrição |
|---|---|
| **Actor principal** | Coordenador de turno |
| **Pré-condições** | O coordenador tem sessão iniciada; os alunos e as turmas já estão registados |
| **Fluxo principal** | 1. O coordenador escolhe «Nova ocorrência». 2. Indica data, hora e local. 3. Escreve a descrição detalhada. 4. Associa os alunos envolvidos (UC07). 5. Acrescenta as testemunhas e os intervenientes, com o papel de cada um (UC08). 6. Guarda. 7. O sistema mostra a ocorrência registada |
| **Fluxos alternativos** | 6a. Falta um campo obrigatório: o sistema indica qual e como corrigir, e mantém o que já foi escrito. 4a. O aluno não existe: o coordenador regista-o primeiro (UC04) |
| **Pós-condições** | A ocorrência fica guardada e aparece no histórico de cada aluno associado |
| **Regras** | Uma ocorrência tem pelo menos um aluno; um aluno não se repete na mesma ocorrência |

### 7.3 Especificação do caso de uso UC10 · Acompanhar o cumprimento das medidas (cenário 2)

| Campo | Descrição |
|---|---|
| **Actor principal** | Coordenador de turno |
| **Pré-condições** | Existe pelo menos uma medida registada (UC09) |
| **Fluxo principal** | 1. O coordenador abre a lista de medidas pendentes ou o histórico do aluno. 2. Escolhe a medida. 3. Altera o estado para cumprida ou não cumprida. 4. Acrescenta uma nota. 5. Guarda |
| **Fluxos alternativos** | 1a. Quer ver também os contactos com o encarregado: abre o histórico do aluno (UC13), onde aparecem os contactos (UC11) |
| **Pós-condições** | O estado e a nota ficam guardados e visíveis no histórico |

---

## 8. Dúvidas para o coordenador de turno

Enviar no grupo de WhatsApp, cada uma com uma captura de ecrã e indicando o grupo e o pedido a que se refere.

1. Os três perfis (Administrador, Coordenador de turno e Direcção) e as permissões da secção 2.3 estão certos?
2. Que dados deve ter um aluno além do nome, do número de processo e da turma?
3. As ocorrências têm tipo ou gravidade (por exemplo, leve, grave)? Se sim, quais?
4. Quem pode ver a descrição completa de uma ocorrência: só o coordenador, ou também a direcção?
5. Os lembretes dentro da aplicação são suficientes, ou precisa de aviso por e-mail ou SMS?
