# API de Controle de Dieta

API REST desenvolvida com Python e Flask para registrar e gerenciar refeições diárias. O projeto oferece operações CRUD, validação dos dados e persistência em banco de dados SQLite usando Flask-SQLAlchemy.

## Funcionalidades

- Registrar uma refeição com nome, descrição, data/hora e indicação de dieta.
- Listar todas as refeições cadastradas.
- Consultar uma refeição específica pelo ID.
- Atualizar todos os campos ou somente os campos desejados.
- Remover uma refeição.
- Persistir os dados em SQLite, criando o banco automaticamente na primeira execução.
- Validar os campos recebidos e retornar respostas HTTP adequadas.

## Tecnologias

- Python 3.10 ou superior
- Flask
- Flask-SQLAlchemy
- SQLite
- python-dotenv
- pytest (testes)

## Estrutura do projeto

    controle-dieta-flask/
    ├── app/
    │   ├── __init__.py
    │   ├── extensions.py
    │   ├── models.py
    │   └── routes.py
    ├── tests/
    │   ├── conftest.py
    │   └── test_meals.py
    ├── instance/             # criada automaticamente
    ├── .env.example
    ├── .gitignore
    ├── config.py
    ├── requirements.txt
    ├── requirements-dev.txt
    └── run.py

## Como executar

### 1. Criar ambiente virtual

No Windows:

    python -m venv .venv
    .venv\Scripts\activate

No Linux ou macOS:

    python3 -m venv .venv
    source .venv/bin/activate

### 2. Instalar as dependências

    pip install -r requirements-dev.txt

### 3. Configurar o ambiente

Opcionalmente, copie o arquivo .env.example para .env. Por padrão, o projeto usa SQLite e cria o banco em instance/diet.db automaticamente. Não é necessário instalar ou configurar um servidor de banco de dados.

### 4. Iniciar a API

    python run.py

A API ficará disponível em http://localhost:5000. Para verificar se está online, acesse http://localhost:5000/health.

## Rotas

| Método | Endpoint | Descrição | Sucesso |
| --- | --- | --- | --- |
| POST | /meals | Cadastra uma refeição | 201 |
| GET | /meals | Lista todas as refeições | 200 |
| GET | /meals/:id | Busca uma refeição pelo ID | 200 |
| PUT | /meals/:id | Substitui os dados de uma refeição | 200 |
| PATCH | /meals/:id | Atualiza somente os campos enviados | 200 |
| DELETE | /meals/:id | Remove uma refeição | 200 |
| GET | /health | Verifica se a API está online | 200 |

## Exemplo de cadastro

Requisição:

    POST http://localhost:5000/meals
    Content-Type: application/json

Corpo JSON:

    {
      "name": "Almoço",
      "description": "Arroz, feijão, frango grelhado e salada",
      "date_time": "2026-12-07T12:30:00-03:00",
      "is_diet": true
    }

Resposta (201 Created):

    {
      "id": 1,
      "name": "Almoço",
      "description": "Arroz, feijão, frango grelhado e salada",
      "date_time": "2026-12-07T15:30:00Z",
      "is_diet": true,
      "created_at": "2026-12-07T15:30:00Z"
    }

As datas devem ser enviadas no formato ISO 8601. Quando houver fuso horário, a API converte o valor para UTC antes de salvar e retorna as datas com o sufixo Z. Uma data sem fuso horário é interpretada como UTC.

## Exemplos de uso

Listar todas as refeições:

    curl http://localhost:5000/meals

Consultar uma refeição específica:

    curl http://localhost:5000/meals/1

Atualizar somente a descrição:

    curl -X PATCH http://localhost:5000/meals/1 \
      -H "Content-Type: application/json" \
      -d "{\"description\":\"Salada, arroz integral e peixe\"}"

Substituir todos os dados da refeição:

    curl -X PUT http://localhost:5000/meals/1 \
      -H "Content-Type: application/json" \
      -d "{\"name\":\"Jantar\",\"description\":\"Sopa de legumes\",\"date_time\":\"2026-12-07T19:00:00-03:00\",\"is_diet\":true}"

Excluir uma refeição:

    curl -X DELETE http://localhost:5000/meals/1

## Validações

- name é obrigatório, deve conter texto e aceita até 120 caracteres.
- description deve ser um texto. Pode ser vazio.
- date_time é obrigatório e deve ser uma data/hora válida em ISO 8601.
- is_diet é obrigatório na criação e deve ser um valor booleano JSON: true ou false.
- Campos extras ou desconhecidos são rejeitados.
- Um ID inexistente retorna 404.
- Dados inválidos retornam 400.

## Executar os testes

Com o ambiente virtual ativado:

    pytest -v

Os testes usam um banco SQLite temporário, separado do banco de desenvolvimento.
