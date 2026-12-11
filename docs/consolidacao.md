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
