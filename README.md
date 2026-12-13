# Caderneta-Digital

A Caderneta Digital do Coordenador de Turno é uma aplicação web responsiva desenvolvida no âmbito da unidade curricular de Engenharia de Software I, do curso de Engenharia Informática do ISPTEC.

O projecto tem como finalidade centralizar e facilitar a gestão das informações relacionadas com os alunos, turmas e ocorrências escolares, permitindo ao Coordenador de Turno acompanhar as situações registadas e consultar o histórico individual dos alunos.

A aplicação pretende substituir a utilização dispersa de cadernos, documentos e folhas de cálculo por uma solução tecnológica organizada e acessível através do computador ou telemóvel.

Objectivos

- Facilitar a gestão de alunos e turmas.
- Permitir o registo e acompanhamento de ocorrências escolares.
- Registar as medidas aplicadas aos alunos.
- Consultar o histórico individual dos alunos.
- Centralizar as informações necessárias ao trabalho do Coordenador de Turno.

Funcionalidades principais

A versão mínima do produto deverá incluir:

1. **Autenticação:** acesso ao sistema através de palavra-passe e de acordo com o perfil do utilizador.
2. **Gestão de turmas e alunos:** registo e gestão das informações das turmas e dos alunos.
3. **Registo de ocorrências:** possibilidade de registar ocorrências escolares e associar vários alunos à mesma ocorrência.
4. **Medidas aplicadas:** registo das medidas tomadas em relação às ocorrências.
5. **Histórico do aluno:** consulta do histórico individual de cada aluno.

Outras funcionalidades poderão ser acrescentadas de acordo com as prioridades definidas pela equipa.

Tecnologias e ferramentas

- **Git:** controlo de versões.
- **GitHub:** alojamento do repositório e colaboração entre os membros.
- **GitHub Projects:** organização e acompanhamento das tarefas através do Kanban.
- **Scrum:** organização do desenvolvimento em Sprints.
- **Inteligência Artificial:** ferramenta de apoio à pesquisa, compreensão e resolução de dúvidas.

Metodologia de trabalho

O desenvolvimento será organizado utilizando Scrum em combinação com Kanban.

O projecto será dividido em cinco Sprints, com duração de quatro dias cada.

 Sprint 1 : 24–27 de Novembro de 2026 
 Sprint 2 : 28 de Novembro–1 de Dezembro de 2026 
 Sprint 3 : 2–5 de Dezembro de 2026 
 Sprint 4 : 6–9 de Dezembro de 2026 
 Sprint 5 : 10–13 de Dezembro de 2026 

O acompanhamento das tarefas será realizado no GitHub Projects, através das seguintes colunas:

- A Fazer
- Em curso
- Em revisão
- Concluído

Organização do repositório

A estrutura do repositório será organizada de forma a facilitar o acompanhamento do projecto, incluindo a documentação do processo e os registos das Sprints.

```text
Caderneta-Digital/
│
├── README.md
├── processo.md
│
└── sprints/
    ├── sprint-1.md
    ├── sprint-2.md
    ├── sprint-3.md
    ├── sprint-4.md
    └── sprint-5.md
```

Equipa de desenvolvimento

Product Owner: Diamonica da Silva
Scrum Master: Elisa Amaro
Developers: Diamonica da Silva e ELisa Amaro

Links do projecto

- **Repositório GitHub:** https://github.com/Diamonica26/Caderneta-Digital
- **GitHub Projects:** https://github.com/users/Diamonica26/projects/1

## Instalação e execução

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows (em Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
flask --app run criar-utilizador
python run.py
```

A aplicação fica em http://127.0.0.1:5000. O Administrador entra em http://127.0.0.1:5000/admin/login.
Os testes automáticos correm com `python -m pytest`.

## Publicação na Vercel

1. Importar o repositório na Vercel.
2. Criar uma base de dados PostgreSQL (Neon) em *Storage* e ligá-la ao projecto, o que define `DATABASE_URL`.
3. Definir a variável `SECRET_KEY` com um valor longo e aleatório.
4. Publicar (*Redeploy*). As tabelas são criadas no primeiro arranque.
5. Criar os utilizadores com `flask --app run criar-utilizador`, com `DATABASE_URL` a apontar para a base de dados da Vercel.

Usar apenas dados fictícios.

## Relatório de testes da interface (12 de Dezembro de 2026)

Verificações automáticas, feitas com um navegador (Chromium) e apoio de Inteligência Artificial, só com dados fictícios.

| Verificação | Resultado |
|---|---|
| Testes automáticos (`pytest`) | 124 passaram |
| Contraste dos pares de cores de texto e fundo | Entre 4,68:1 e 15,15:1 (mínimo exigido: 4,5:1) |
| Campos com etiqueta (10 páginas do coordenador) | Sem campos por etiquetar |
| Ecrã de computador (1366 px) | 10 páginas sem deslocamento horizontal da página |
| Ecrã de telemóvel simulado (375 px) | 10 páginas sem deslocamento horizontal da página |
| Navegação com a tecla Tab | Todos os elementos das 10 páginas foram alcançados, com foco visível |
| Imagens informativas | A aplicação não usa imagens |
| Teste num telemóvel físico | Por fazer |

