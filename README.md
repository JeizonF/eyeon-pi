# Nome do projeto:
EyeOn Lab

# Tema escolhido:
Sistema de cadastro de usuários e avaliação dos testes do dispositivo EyeOn (projeto integrador: "EyeOn - Dispositivo para auxiliar na socialização de pessoas com deficiência motora e/ou na fala baseado no movimento dos olhos"). Disciplina âncora: Programação de Sistemas para Internet (PSI).

# Orientador:
Francisco das Chagas Souza Junior

# Integrantes do grupo:
### Jeizon Gomes da Silva Filho
### Athila Raffael Silva Batista
### Gabriel Medeiros Dantas

# Descrição do sistema:
O EyeOn Lab permite cadastrar os usuários que testam o dispositivo EyeOn e registrar a avaliação de cada sessão de teste: o tipo de movimento testado (piscada, esquerda, direita, cima, baixo ou normal), o total de tentativas, os acertos, o que falhou e como melhorar. O sistema calcula a assertividade de cada avaliação e exibe um resumo por tipo de teste, mostrando primeiro os movimentos que mais precisam de melhoria.

# Entidades do sistema:
## (OBS) PK se refere a PrimaryKey, FK se refere a ForeignKey para fins de abreviação e a setinha se refere à coluna de origem da ForeignKey.

### Usuario
- `id` (Integer, PK)
- `nome` (String)
- `idade` (Integer)
- `condicao` (String)
- `data_cadastro` (Date)

### Avaliacao
- `id` (Integer, PK)
- `data_teste` (Date)
- `tipo_teste` (String)
- `total_tentativas` (Integer)
- `acertos` (Integer)
- `observacoes` (Text)
- `sugestao_melhoria` (Text)
- `usuario_id` (Integer, FK -> usuario.id)

# Explicação do relacionamento 1:N:
- 1 usuário pode ter 0 ou mais (N) avaliações ao longo do tempo, enquanto cada avaliação pertence a exatamente 1 usuário.

# Instruções para instalar dependências:
- 1: Criar o ambiente virtual. `py -m venv env`
- 2: Ativar o ambiente. `.\env\scripts\activate`
- 3: Instalar as dependências. `pip install -r requirements.txt`

# Instruções para criar ou popular o banco:
- Para criar e popular o banco basta utilizar o comando `python seed.py` após ter realizado a instalação das dependências. Os dados são fictícios e o comando pode ser repetido sem duplicar registros.

# Instruções para executar o sistema:
- Para executar o sistema basta utilizar o comando `flask run --debug` e copiar o endereço do servidor que aparece no prompt de comando.

# Testes:
- `pytest -v` (9 testes; usam um banco temporário e não alteram o `database.db`).

# Estrutura (MVC):
- `models/`: entidades (Usuario, Avaliacao) com SQLAlchemy.
- `blueprints/`: rotas/controladores e templates de cada parte (usuario, avaliacao, resumo).
- `services/`: lógica de negócio, validações e acesso ao banco.
- `templates/` e `static/`: layout base e estilos.
- `database.py`: engine, Base e `nova_sessao()`.
- `docs/DOSSIE.md`: dossiê técnico (Parte 1).

# Uso de IA:
## [ ] Não utilizamos IA generativa.
## [X] Utilizamos IA generativa e descrevo abaixo como foi utilizada.

# Descrição do uso, se houver:
- Utilizamos IA generativa para fazer o front das páginas, algumas partes dos services para agilizar o básico, 2 linhas no model, todo o seed e outas partes que estão descritas no código.
- Tudo foi descrito no código
