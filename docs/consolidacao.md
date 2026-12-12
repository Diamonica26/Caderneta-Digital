# Consolidação das issues da Caderneta Digital

## Ordem das fontes

A base de aplicação foi `Caderneta-Digital-main (2).zip`, complementada pela issue 3. Foram preservadas as alterações de gestão escolar da issue 4 e o histórico de alunos e a associação de vários alunos da issue 5. A correção de login foi adaptada à estrutura de perfis já usada no projeto.

## Requisitos integrados

- Issues 4 e 5: registo e gestão de alunos/turmas, ocorrências com vários alunos, consulta de participantes e histórico por aluno.
- Issue 7: medidas associadas a uma ocorrência e a um aluno interveniente, com data e estado de cumprimento.
- Issue 20: histórico cronológico com ocorrências e medidas, abertura das ocorrências e consulta para Direcção. O perfil Administrador não tem acesso a esse histórico.
- Issue 21: participantes adicionais professores, funcionários ou alunos, como intervenientes ou testemunhas opcionais; apenas Coordenador de turno pode registar ou remover.
- Correção: entrada separada para Administrador, validação de perfil e folhas de estilo responsivas.

As estruturas de ocorrência e aluno das issues 4 e 5 continuam a ser a fonte de verdade. Os campos `local`, `tipo` e `alunos` de alguns testes da correção pertencem a outro desenho de dados e não foram introduzidos porque substituiriam os campos, relações e ecrãs já usados pelas issues 4 e 5.

## Execução

Instala as dependências de `requirements.txt`, configura o `.env` conforme `.env.example` e inicia com `python run.py`. O comando de criação de utilizadores aceita agora os perfis Administrador, Coordenador de turno e Direcção.

## Correcções posteriores à consolidação

- **Login:** os testes que ainda faziam entrar o Administrador por `/login` foram actualizados para `/admin/login`.
- **Issue 3 restaurada:** a ligação do nome do aluno para a sua ficha (listas de alunos e de turma), o estilo da ficha e os testes da consulta de aluno e dos duplicados tinham ficado de fora.
- **Permissões:** o Administrador deixa de aceder às ocorrências (lista, registo, ficha) e ao histórico do aluno, e deixa de ver as respectivas ligações. A Direcção consulta só o histórico e a ficha da ocorrência.
- **Medidas:** só se aplicam a alunos intervenientes da ocorrência, e a descrição tem um máximo de 1000 caracteres. O nome dos participantes adicionais tem um máximo de 120.
- **Apresentação:** o tipo e o estado das medidas aparecem com a acentuação correcta.
- **Testes novos** (`tests/test_issues_7_20_21.py`) para as issues 7, 20 e 21.
