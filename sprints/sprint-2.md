SPRINT 2 – CADERNETA DIGITAL DO COORDENADOR DE TURNO

Período: 28 de Novembro a 1 de Dezembro de 2026 (Semanas simuladas 3 e 4)

Nota de transparência: o planeamento desta sprint estava previsto para 28 de Novembro e foi registado em 29 de Novembro, através do pull request. A partir daqui, cada evento é registado no próprio dia, através de um pull request.

1. OBJECTIVO DA SPRINT 

Ter a aplicação a arrancar localmente com autenticação por palavra-passe e acesso por perfil, a gestão de turmas e o registo e consulta de alunos, para que a Sprint 3 possa começar a registar ocorrências.

2. PLANEAMENTO DA SPRINT 

Data do planeamento: 29 de Novembro de 2026

Issues escolhidas
Issue	Título	Responsável	Etiqueta
#1	Autenticação e gestão de permissões	[Elisa Amaro]	produto-minimo
#2	Gestão de turmas	[Diamonica da Silva]	produto-minimo
#3	Registo e consulta de alunos	[Diamonica da Silva e Elisa Amaro]	produto-minimo

As issues #4 (Registo de ocorrências escolares) e #5 (Associação de vários alunos a uma ocorrência) ficam para a Sprint 3, porque dependem dos alunos e das turmas.

Decisões de planeamento
Tecnologia: [1. Python + Flask: Utilizados para desenvolver o servidor web e as páginas da aplicação. Foram escolhidos por serem leves, exigirem pouco código e serem fáceis de explicar durante a defesa. A Vercel também oferece suporte.

2. SQLite: Utilizado para guardar os dados. Funciona através de um ficheiro local, sem necessidade de instalar ou configurar um servidor de base de dados. Assim, ambas conseguem executar o projecto apenas com Python.

3. Flask-SQLAlchemy: Utilizado para estabelecer a comunicação entre a aplicação e a base de dados. Permite trabalhar com SQLite e PostgreSQL sem precisar alterar o código principal. Na Sprint 5, será necessário alterar apenas a variável DATABASE_URL para configurar a base de dados na Vercel.

4. Flask-Login: Utilizado para gerir as sessões dos utilizadores, permitindo entrar, sair e manter a identificação de quem está autenticado. Também impede o acesso de contas desactivadas.

5. Flask-WTF (CSRF): Utilizado para proteger os formulários contra pedidos não autorizados enviados por sites externos em nome do utilizador.

6. Werkzeug: Utilizado para proteger as palavras-passe, guardando apenas o seu hash, em vez do texto original.

7. pytest: Utilizado para realizar testes automáticos e verificar o funcionamento da aplicação. O ficheiro tests/test_auth.py contém 16 testes.]

Divisão do trabalho: [Elisa Aamaro issue1 e parte da issue3, Diamonica da Silva issue2 e parte da issue3]
Ordem: primeiro a #1 (utilizadores e perfis), depois a #2 (turmas) e por fim a #3 (alunos, que precisam de uma turma).
Risco: são três issues numa sprint de 4 dias, e o planeamento foi feito no 2.º dia. Se a #3 não couber, volta à lista do produto e passa para a Sprint 3, sem ser dada como pronta.
Definição de Pronto (resumo)

3. REGISTOS DIÁRIOS 

Formato: o que fiz, o que vou fazer e que impedimentos tenho, por membro.

DIA 28 DE NOVEMBRO DE 2026

 «Não houve reunião diária registada neste dia.»]

DIA 29 DE NOVEMBRO DE 2026
Membro	O que fiz	O que vou fazer	Impedimentos
Diamonica Carolina da Silva	[PREENCHER]	[PREENCHER]	[PREENCHER ou «nenhum»]
Elisa Amaro Luqueni	[fiz complentamente o requesito da issue1]	[]	[o maior impedimento foi entender as linguagens escolhidas]
DIA 30 DE NOVEMBRO DE 2026
Membro	O que fiz	O que vou fazer	Impedimentos
Diamonica Carolina da Silva			
Elisa Amaro Luqueni			
DIA 1 DE DEZEMBRO DE 2026
Membro	O que fiz	O que vou fazer	Impedimentos
Diamonica Carolina da Silva			
Elisa Amaro Luqueni		(pretendia fazer o commit na issue3, mas estou dependente da issue2 que ainda não foi terminada, então estou trabalhando fora do github, mas acredito que esse requisito terá que passar para sprint3)

