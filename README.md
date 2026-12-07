# PETEATS - TP3

Aplicação em camadas integrada ao banco relacional PETEATS do TP2: SQL explícito em
arquivos `.sql` (sem ORM), repositórios, serviços transacionais, validação com Pydantic,
uma CLI (`argparse`) e uma API web (FastAPI) que reutilizam os mesmos serviços.

Domínio: tutores (`usuario`) cuidam de pets (`pet`, ligação N:N em `tutor_pet`), cada pet
tem um plano de dieta ativo (`plano_dieta`), e comedouros inteligentes (`dispositivo`)
gravam os eventos de consumo (`registro_consumo`).

## Requisitos

- [uv](https://docs.astral.sh/uv/) (instala o Python 3.12 indicado em `.python-version`, se for preciso)
- PostgreSQL 14 ou mais novo (local, na nuvem ou pelo Docker)
- Docker com Docker Compose, só se for usar a parte de Docker

## Instalação

```bash
uv sync --locked
```

O `uv.lock` está versionado, e `--locked` garante que o ambiente é recriado com exatamente
as mesmas versões. O comando `peteats` fica disponível com `uv run peteats ...`.

## Configuração do `.env`

A conexão é configurada apenas pelas variáveis `PG*`. Nenhuma senha fica no código.

```bash
cp .env.example .env    # depois edite o .env
```

| Variável     | Significado                         | Exemplo local |
|--------------|-------------------------------------|---------------|
| `PGHOST`     | Servidor do banco                   | `localhost`   |
| `PGPORT`     | Porta                               | `5432`        |
| `PGDATABASE` | Nome do banco                       | `peteats`     |
| `PGUSER`     | Usuário                             | `postgres`    |
| `PGPASSWORD` | Senha                               | *(a sua)*     |
| `PGSSLMODE`  | Opcional; `require` para a nuvem    |               |

O mesmo código roda em três ambientes, mudando só o `.env`:

- Banco local: valores da tabela acima. Crie o banco antes: `createdb peteats`.
- Banco na nuvem (Neon, Supabase, RDS etc.): use o host, o usuário e a senha do
  provedor e `PGSSLMODE=require`.
- Docker: o `compose.yaml` aponta `PGHOST` para o serviço `db` sozinho.

Variáveis de ambiente já definidas no shell têm prioridade sobre o `.env`.

## Criação e povoamento do banco

```bash
uv run peteats banco inicializar   # esquema, tabelas, restrições, índices e visão
uv run peteats banco povoar        # dados iniciais (opcional)
```

- Cada comando roda numa única transação: ou tudo é aplicado, ou nada.
- `inicializar` não sobrescreve o que já existe (`IF NOT EXISTS`, e a visão só é
  criada se ainda não existir). Para apagar e recriar o esquema, inclusive os dados, use
  a opção explícita `--recriar`.
- `povoar` não duplica dados (`ON CONFLICT DO NOTHING`) e ajusta as sequências
  `IDENTITY` ao maior ID existente. Pode ser executado várias vezes.

```text
$ uv run peteats banco inicializar
Esquema PETEATS criado.

$ uv run peteats banco inicializar
Esquema PETEATS já existia: objetos ausentes foram criados e nada foi sobrescrito. Use --recriar para apagar e recriar.

$ uv run peteats banco povoar
Dados iniciais carregados (registros já existentes foram mantidos).

$ uv run peteats banco inicializar --recriar
Esquema PETEATS apagado e recriado (todos os dados anteriores foram removidos).
```

## Linha de comando (CLI)

Formato: `peteats [--json] RECURSO AÇÃO [opções]`. Use `--help` em qualquer nível
(`uv run peteats pet listar --help`). O `--json` vem antes do recurso.

| Recurso       | Ações                                                                  |
|---------------|------------------------------------------------------------------------|
| `banco`       | `inicializar [--recriar]`, `povoar`                                    |
| `usuario`     | `criar`, `obter`, `listar`, `atualizar`, `remover`                     |
| `pet`         | `criar`, `obter`, `listar`, `atualizar`, `remover`, `cadastrar-completo` |
| `dispositivo` | `criar`, `obter`, `listar`, `atualizar`, `remover`                     |
| `dieta`       | `listar`, `substituir`                                                 |
| `consumo`     | `registrar`, `listar`                                                  |
| `relatorio`   | `resumo-pets`, `consumo-por-pet`, `comparativo-meta`, `consumo-por-tipo` |

Toda ação `listar` aceita `--pagina N` (começa em 1) e `--tamanho N` (1 a 100, padrão 20),
além de filtros opcionais: `usuario --nome/--email`, `pet --especie/--nome`,
`dispositivo --modelo/--firmware` e `consumo --pet-id/--dispositivo-id/--tipo`.

### Códigos de saída

| Código | Situação |
|--------|----------|
| 0 | Sucesso |
| 2 | Argumentos inválidos (`argparse`) |
| 3 | Dados inválidos (validação Pydantic ou CHECK do banco) |
| 4 | Registro não encontrado |
| 5 | Conflito: chave única, chave estrangeira ou regra de negócio |
| 6 | Banco indisponível ou esquema não criado |

### Exemplos

```text
$ uv run peteats pet listar --especie Cao --pagina 1 --tamanho 3
id_pet  nome  especie  raca              data_nascimento  peso_kg
------  ----  -------  ----------------  ---------------  -------
1       Thor  Cao      Labrador          2022-03-10       28.50
3       Bidu  Cao      Poodle            2021-11-20       8.10
5       Max   Cao      Golden Retriever  2020-01-15       31.20

$ uv run peteats usuario obter 1
id_usuario: 1
nome: Ana Souza
email: ana@email.com
telefone: 85990000001
data_criacao: 2026-09-01T08:00:00

$ uv run peteats --json dispositivo listar --modelo mini --tamanho 2
[
  {
    "id_dispositivo": 6,
    "mac_address": "00:1A:2B:3C:4D:06",
    "modelo": "PETEATS Mini",
    "firmware_versao": "1.0.0",
    "data_ativacao": "2026-09-03"
  },
  {
    "id_dispositivo": 7,
    "mac_address": "00:1A:2B:3C:4D:07",
    "modelo": "PETEATS Mini",
    "firmware_versao": "1.0.1",
    "data_ativacao": "2026-09-04"
  }
]

$ uv run peteats pet cadastrar-completo --tutor-id 1 --nome Kiko --especie Gato --meta-comida 60 --meta-agua 240
pet: {'id_pet': 11, 'nome': 'Kiko', 'especie': 'Gato', 'raca': None, 'data_nascimento': None, 'peso_kg': None}
tutor: {'id_usuario': 1, 'id_pet': 11, 'tipo_permissao': 'Principal', 'data_inicio': '2026-12-06'}
plano_dieta: {'id_dieta': 11, 'id_pet': 11, 'meta_comida_gramas': '60.00', 'meta_agua_ml': '240.00', 'data_vigencia': '2026-12-06', 'ativo': True}

$ uv run peteats relatorio consumo-por-pet --min-eventos 1 --consumo-minimo 100
id_pet  nome_pet  especie  total_eventos  total_consumido_gramas
------  --------  -------  -------------  ----------------------
9       Rex       Cao      1              160.00
5       Max       Cao      1              150.00
1       Thor      Cao      1              120.00
3       Bidu      Cao      1              100.00
```

Erros (mensagem em `stderr` e código de saída):

```text
$ uv run peteats usuario criar --nome Ana2 --email ana@email.com --hash-senha hash_1234
Erro de negócio/integridade: Já existe um usuário cadastrado com este e-mail.        # saída 5

$ uv run peteats usuario criar --nome X --email sem-arroba --hash-senha hash_1234
Erro de validação:
 - email: Informe um endereço de e-mail válido.                                     # saída 3

$ uv run peteats pet obter 999
Não encontrado: Pet não encontrado(a): 999.                                         # saída 4

$ uv run peteats dispositivo remover 1
Erro de negócio/integridade: Não é possível remover o dispositivo pois existem registros de consumo vinculados a ele.   # saída 5

$ uv run peteats pet cadastrar-completo --tutor-id 999 --nome Fantasma --especie Cao --meta-comida 60 --meta-agua 240
Erro de negócio/integridade: O usuário tutor informado não existe.                  # saída 5 (nada foi gravado)
```

## API web (FastAPI)

```bash
uv run uvicorn peteats.api:app --reload
```

A documentação interativa (Swagger) fica em <http://localhost:8000/docs>.

| Método | Rota | Descrição |
|--------|------|-----------|
| GET | `/health` | Verificação de saúde |
| POST / GET | `/usuarios` | Criar (201) / listar com `nome`, `email`, `pagina`, `tamanho` |
| GET / PATCH / DELETE | `/usuarios/{id}` | Obter / atualizar só os campos enviados / remover (204) |
| POST / GET | `/pets` | Criar / listar com `especie`, `nome`, `pagina`, `tamanho` |
| GET / PATCH / DELETE | `/pets/{id}` | Obter / atualizar / remover |
| POST | `/pets/completo` | Transação: pet + tutor + plano de dieta ativo |
| POST | `/tutores` | Vincular tutor a pet |
| POST / GET | `/dispositivos` | Criar / listar com `modelo`, `firmware_versao`, `pagina`, `tamanho` |
| GET / PATCH / DELETE | `/dispositivos/{id}` | Obter / atualizar / remover |
| GET | `/pets/{id}/dietas` | Planos de dieta do pet |
| PUT | `/pets/{id}/dieta-ativa` | Transação: desativa o plano atual e cria o novo |
| POST | `/consumos` | Registrar consumo |
| POST | `/consumos/lote` | Transação: lote de consumos (tudo ou nada) |
| GET | `/consumos` | Listar com `id_pet`, `id_dispositivo`, `tipo_alimento`, `pagina`, `tamanho` |
| GET | `/relatorios/resumo-pets` | Visão `vw_resumo_pet` (`especie` opcional) |
| GET | `/relatorios/consumo-por-pet` | LEFT JOIN + GROUP BY + HAVING (`minimo_eventos`, `consumo_minimo`) |
| GET | `/relatorios/comparativo-meta` | Consumo de ração × meta do plano ativo |
| GET | `/relatorios/consumo-por-tipo` | Média, máximo e mínimo por tipo (`minimo_registros`) |

Status HTTP: 201 criado, 204 removido, 404 não encontrado, 409 conflito
(chave única ou FK), 422 validação ou regra de negócio, 503 banco indisponível.
Os erros sempre vêm como `{"erros": [...]}`.

### Exemplos

```text
GET /pets?especie=Gato&pagina=1&tamanho=2  -> 200
[
  {"id_pet": 2, "nome": "Mimi", "especie": "Gato", "raca": "Siamês", "data_nascimento": "2023-05-14", "peso_kg": "4.20"},
  {"id_pet": 4, "nome": "Luna", "especie": "Gato", "raca": "Persa",  "data_nascimento": "2022-08-02", "peso_kg": "4.80"}
]

GET /usuarios/999  -> 404
{"erros": ["Usuário não encontrado(a): 999."]}

POST /usuarios {"nome": "Dup", "email": "ana@email.com", "hash_senha": "hash_1234"}  -> 409
{"erros": ["Já existe um usuário cadastrado com este e-mail."]}

POST /pets {"nome": "Rex", "especie": "Peixe", "peso_kg": -5}  -> 422
{"erros": ["Valor inválido para 'especie'. Valores aceitos: 'Cao' ou 'Gato'.",
           "O campo 'peso_kg' deve ser maior que 0."]}

DELETE /dispositivos/1  -> 409
{"erros": ["Não é possível remover o dispositivo pois existem registros de consumo vinculados a ele."]}

GET /relatorios/consumo-por-pet?minimo_eventos=1&consumo_minimo=150  -> 200
[
  {"id_pet": 9, "nome_pet": "Rex", "especie": "Cao", "total_eventos": 1, "total_consumido_gramas": "160.00"},
  {"id_pet": 5, "nome_pet": "Max", "especie": "Cao", "total_eventos": 1, "total_consumido_gramas": "150.00"}
]
```

Exemplo com `curl`:

```bash
curl -X POST http://localhost:8000/pets/completo -H "Content-Type: application/json" -d '{
  "id_usuario_tutor": 1,
  "pet": {"nome": "Kiko", "especie": "Gato"},
  "plano_dieta": {"meta_comida_gramas": 60, "meta_agua_ml": 240}
}'
```

## Docker

O `compose.yaml` tem dois serviços:

- `db`: PostgreSQL 17, com verificação de saúde (`pg_isready`) e um volume para os dados.
- `app`: imagem construída pelo `Dockerfile` com `uv sync --locked` a partir do
  `uv.lock`. Executa a API na porta 8000 e só sobe depois que o banco aceita conexões
  (`depends_on: condition: service_healthy`). Acessa o banco pelo nome do serviço
  (`PGHOST=db`).

O usuário, a senha e o nome do banco vêm do `.env` (`PGUSER`, `PGPASSWORD`, `PGDATABASE`).
Se `PGPASSWORD` estiver vazio, o Compose usa `postgres`. O `PGHOST` e o `PGPORT` do `.env`
são ignorados dentro do Compose.

```bash
cp .env.example .env                                   # se ainda não existir
docker compose up --build -d                           # sobe db e app

docker compose exec app peteats banco inicializar      # cria o esquema
docker compose exec app peteats banco povoar           # dados iniciais

docker compose exec app peteats pet listar --especie Cao
docker compose exec app peteats --json relatorio consumo-por-pet --min-eventos 1
```

A API fica publicada em <http://localhost:8000/docs>.

Para usar só a CLI, sem a API: `docker compose run --rm app peteats pet listar`.

| Porta na máquina | Serviço | Variável para trocar |
|------------------|---------|----------------------|
| 8000 | API | `API_PORTA_HOST` |
| 55432 | PostgreSQL do contêiner | `DB_PORTA_HOST` |

O banco do contêiner usa a porta 55432 da máquina para não conflitar com outro PostgreSQL
(o local na 5432 ou outros contêineres). Se a porta estiver ocupada, `docker compose up`
falha com `port is already allocated`: defina outra em `DB_PORTA_HOST` no `.env`.

```bash
docker compose logs -f app   # logs da API
docker compose down          # para tudo (os dados continuam no volume)
docker compose down -v       # para tudo e apaga o volume do banco
```

A aplicação continua funcionando fora do Docker, com o banco local ou na nuvem
(veja a configuração do `.env`).

## Testes

```bash
uv run pytest
```

Os testes rodam contra um PostgreSQL real, usando as variáveis `PG*` do `.env`. Cada
sessão cria um banco descartável (`peteats_test_<aleatório>`) e o apaga no final, então o
banco `peteats` nunca é tocado. O usuário precisa ter permissão `CREATEDB`.

| Arquivo | Cobertura |
|---------|-----------|
| `test_crud.py` | CRUD de usuário, pet e dispositivo (serviços, API e CLI) |
| `test_listagem.py` | Filtros e paginação (serviços, API e CLI), limites inválidos |
| `test_transacoes.py` | As 3 operações transacionais, com sucesso e falha verificando que nada foi gravado |
| `test_erros.py` | Tradução de UNIQUE, FK, CHECK; status 404/409/422; códigos de saída |
| `test_relatorios.py` | LEFT JOIN + GROUP BY + HAVING, visão `vw_resumo_pet` e demais relatórios |
| `test_banco.py` | `inicializar` sem sobrescrever, `--recriar`, entradas inválidas na CLI |

## Decisões de projeto

Camadas. A apresentação (`cli.py`, `api.py`) só valida a entrada com Pydantic e chama
os serviços. Os serviços abrem a conexão e a transação (`with conn.transaction():`) e
aplicam as regras de negócio. Os repositórios só executam SQL. Todo o SQL fica em
arquivos `.sql` em `src/peteats/sql/`, e não há ORM. A CLI e a API compartilham os mesmos
serviços, então o comportamento é idêntico nas duas.

SQL parametrizado. Todas as consultas usam parâmetros nomeados do Psycopg
(`%(nome)s`). Nenhum valor é concatenado no texto SQL.

Filtros opcionais e paginação no banco. Um filtro não informado é enviado como `NULL`,
e o SQL usa `(%(x)s IS NULL OR coluna = %(x)s)`. Assim, cada listagem tem um único arquivo
`.sql`, sem montar SQL dinamicamente. A paginação é feita com `LIMIT`/`OFFSET` no próprio
PostgreSQL. A ordenação é estável (pela chave primária ou por data), e o tamanho máximo de
página é 100.

Atualização parcial. Os serviços usam `model_fields_set` do Pydantic para saber quais
campos foram realmente enviados. Os campos `NOT NULL` usam `COALESCE`. Os campos que
aceitam `NULL` (telefone, raça, peso...) usam uma flag `atualizar_x`, para diferenciar
"não informado" de "apagar o valor".

Operações transacionais com regra de domínio.

- `pet cadastrar-completo` / `POST /pets/completo`: cria o pet, vincula o tutor e cria o
  plano de dieta ativo. A regra "o plano precisa de ao menos uma meta positiva" não é
  garantida por nenhum CHECK, porque cada meta isolada pode ser zero. Se ela falhar, ou se
  o tutor não existir, nada é gravado.
- `dieta substituir` / `PUT /pets/{id}/dieta-ativa`: desativa o plano ativo e cria o novo
  na mesma transação. Em caso de falha, o plano antigo continua ativo.
- `POST /consumos/lote`: insere vários eventos. Se qualquer um falhar, todos são revertidos.

Erros do banco → mensagens do domínio. Todas as restrições têm nome (`pk_*`, `uq_*`,
`fk_*`, `ck_*`), e `db.py` traduz pelo `constraint_name` (um campo estável) em exceções de
domínio (`Duplicidade`, `ReferenciaInvalida`, `DadosInvalidos`, `NaoEncontrado`,
`RegraNegocioError`). Elas viram status HTTP na API e códigos de saída na CLI. A FK
"registro ainda referenciado" (em um `DELETE`) é identificada pelo contexto da operação, e
não pelo texto da mensagem do PostgreSQL, que muda conforme o idioma do servidor.

Chaves. As chaves substitutas usam `GENERATED ALWAYS AS IDENTITY`, e as chaves
naturais são `UNIQUE` (e-mail do usuário, MAC do dispositivo). Um índice único parcial
(`uq_plano_dieta_pet_ativo`) garante no máximo um plano ativo por pet.

DDL seguro. `inicializar` não sobrescreve nada sem `--recriar`, e `--recriar` também
roda numa única transação: se a recriação falhar, o esquema antigo continua intacto. A
carga inicial usa IDs fixos com `OVERRIDING SYSTEM VALUE` e depois sincroniza as
sequências com `setval`, para que novos registros não colidam com os IDs da carga.

Configuração. A conexão é lida só das variáveis `PG*` (`python-dotenv`, sem
sobrescrever variáveis já definidas). Sem `PGPASSWORD`, a conexão é feita sem senha, e a
libpq ainda pode usar o `pgpass`.

## Estrutura do projeto

```text
src/peteats/
├── api.py                  # FastAPI (apresentação)
├── cli.py                  # argparse (apresentação)
├── schemas.py              # modelos Pydantic e mensagens em PT-BR
├── db.py                   # conexão, leitura de .sql, tradução de erros
├── services/               # transações e regras de negócio
├── repositories/           # execução dos arquivos .sql
└── sql/
    ├── ddl/                # esquema.sql, dados.sql, limpar.sql, remover_esquema.sql
    ├── consultas/          # CRUD e listagens
    └── relatorios/         # relatórios (inclui o LEFT JOIN + GROUP BY + HAVING)
tests/                      # pytest contra PostgreSQL real
Dockerfile, compose.yaml    # imagem com uv e orquestração db + app
pyproject.toml, uv.lock, .python-version, .env.example
```
