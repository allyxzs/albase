<div align="center">
  <img src="static/assets/albase-mark.svg" width="66" alt="Marca AlBase" />
  <h1>AlBase</h1>
  <p><strong>Uma base clara para os dados do seu produto.</strong></p>
  <p>API REST e painel para cadastrar, consultar, atualizar e excluir usuários e produtos.</p>
  <p>
    <img src="https://img.shields.io/badge/API-FastAPI-526958?style=flat-square" alt="FastAPI" />
    <img src="https://img.shields.io/badge/dados-SQLite-887756?style=flat-square" alt="SQLite" />
    <img src="https://img.shields.io/badge/interface-HTML%20%2F%20CSS%20%2F%20JS-9b7059?style=flat-square" alt="HTML, CSS e JavaScript" />
  </p>
</div>

---

## Um olhar por dentro

Uma interface de trabalho com tons de papel, verde mineral e argila. O painel é servido pela própria API, e todas as ações de cadastro usam os mesmos endpoints que sua aplicação pode consumir.

<p align="center">
  <img src="https://raw.githubusercontent.com/allyxzs/albase/main/docs/previews/albase-overview.png" width="100%" alt="Prévia do painel de visão geral do AlBase" />
</p>

### Pessoas e produtos

| Diretório de usuários | Catálogo de produtos |
| --- | --- |
| ![Prévia do diretório de usuários](docs/previews/albase-users.png) | ![Prévia do catálogo de produtos](docs/previews/albase-products.png) |

### Uma volta pelo painel

<p align="center">
  <img src="https://raw.githubusercontent.com/allyxzs/albase/main/docs/previews/albase-tour.gif" width="100%" alt="Animação com o painel, usuários e produtos do AlBase" />
</p>

> As imagens e o GIF são prévias visuais da interface, geradas pelo projeto. Eles mostram o desenho do painel; os dados em execução vêm da API e do SQLite.

## O que vem no AlBase

- **API REST versionada** em `/api/v1`, com documentação interativa em `/docs` e esquema OpenAPI em `/openapi.json`.
- **CRUD completo** para usuários e produtos: criar, consultar um registro, listar, atualizar campos com `PATCH` e excluir.
- **Busca, filtros e paginação** por texto e estado; filtros de categoria e estoque baixo para produtos.
- **Regras de consistência:** e-mail e SKU únicos, campos obrigatórios, preços e quantidades não negativos.
- **Banco SQLite** com índices de busca, chaves inteiras, journal WAL e atualizações transacionais.
- **Painel web** para explorar, filtrar, ordenar, criar, editar e remover registros sem sair do navegador.
- **Visão geral** com totais, unidades, alerta de estoque e categorias mais presentes.
- **Exportação completa** de usuários e produtos para JSON.
- **Respostas de erro consistentes**, com código legível e mensagens de validação.
- **Docker Compose** para executar o serviço com o banco persistido em volume.
- **Sem frameworks no navegador** e sem fontes remotas obrigatórias; o painel é servido pela API.

## Comece em alguns minutos

Requisitos: Python 3.10 ou superior e pip.

```bash
cd albase
python -m venv .venv
```

Ative o ambiente virtual:

```bash
# macOS / Linux
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1
```

Instale as dependências e inicie o serviço:

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

Abra `http://127.0.0.1:8000` para o painel ou `http://127.0.0.1:8000/docs` para experimentar a API. As tabelas são criadas no primeiro início. Por padrão, os dados ficam em `data/albase.db`.

Para aceitar chamadas de um painel JavaScript servido em outra origem, configure a lista explícita de origens permitidas antes de iniciar a API:

```bash
ALBASE_CORS_ORIGINS=http://localhost:5173 uvicorn main:app --reload
```

Em PowerShell, use `$env:ALBASE_CORS_ORIGINS="http://localhost:5173"` antes do comando. Sem essa variável, o navegador usa apenas a origem do próprio AlBase.

Para abrir o painel com registros fictícios de exemplo:

```bash
python scripts/seed_demo.py
```

O script é opcional e seguro para rodar mais de uma vez: e-mails e SKUs existentes não são duplicados. Os nomes e endereços `.example` são dados inventados para demonstração.

### Com Docker

```bash
docker compose up --build
```

O painel ficará em `http://localhost:8000`, a documentação em `http://localhost:8000/docs`, e o volume `albase-data` mantém o arquivo SQLite entre reinicializações.

## Rotas da API

| Método | Rota | Ação |
| --- | --- | --- |
| `GET` | `/api/v1/health` | Estado do serviço |
| `GET` | `/api/v1/overview` | Indicadores do painel |
| `GET` | `/api/v1/export` | Exporta todos os registros em JSON |
| `GET` | `/api/v1/users` | Lista e pesquisa usuários |
| `POST` | `/api/v1/users` | Cadastra usuário |
| `GET` | `/api/v1/users/{id}` | Consulta usuário |
| `PATCH` | `/api/v1/users/{id}` | Atualiza campos do usuário |
| `DELETE` | `/api/v1/users/{id}` | Exclui usuário |
| `GET` | `/api/v1/products` | Lista, pesquisa e filtra produtos |
| `POST` | `/api/v1/products` | Cadastra produto |
| `GET` | `/api/v1/products/{id}` | Consulta produto |
| `PATCH` | `/api/v1/products/{id}` | Atualiza campos do produto |
| `DELETE` | `/api/v1/products/{id}` | Exclui produto |

### Campos

| Recurso | Campos aceitos | Valores de estado |
| --- | --- | --- |
| Usuário | `name`, `email`, `role`, `status` | `active`, `invited`, `paused` |
| Produto | `name`, `sku`, `category`, `price`, `stock`, `status` | `active`, `draft`, `archived` |

E-mail é normalizado para minúsculas. SKU aceita letras, números, ponto, hífen, barra e sublinhado. Preço é informado em reais com até duas casas decimais.

### Criar registros

```bash
curl -X POST http://127.0.0.1:8000/api/v1/users \
  -H 'Content-Type: application/json' \
  -d '{"name":"Joana Martins","email":"joana@exemplo.com","role":"designer","status":"active"}'
```

```bash
curl -X POST http://127.0.0.1:8000/api/v1/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"Caderno Aurora","sku":"AUR-001","category":"Papelaria","price":48.90,"stock":42}'
```

### Buscar e paginar

```text
GET /api/v1/users?q=joana&status=active&sort=name&limit=20&offset=0
GET /api/v1/products?q=aurora&category=Papelaria&sort=price_low
GET /api/v1/products?low_stock=true
```

`limit` aceita de 1 a 100. `offset` começa em zero. Listas retornam `data`, `total`, `limit`, `offset` e `has_more`.

### Atualizar e remover

```bash
curl -X PATCH http://127.0.0.1:8000/api/v1/products/1 \
  -H 'Content-Type: application/json' \
  -d '{"price":52.50,"stock":37}'

curl -X DELETE http://127.0.0.1:8000/api/v1/users/1
```

Uma atualização pode enviar somente os campos que mudaram. Uma exclusão retorna `204 No Content`.

### Formato de resposta e erros

Um usuário criado retorna `201 Created`:

```json
{
  "id": 1,
  "name": "Joana Martins",
  "email": "joana@exemplo.com",
  "role": "designer",
  "status": "active",
  "created_at": "2026-12-13T12:30:00Z",
  "updated_at": "2026-12-13T12:30:00Z"
}
```

Erros usam o mesmo formato. Valores inválidos incluem a lista `fields`; registros duplicados retornam `409 Conflict` e IDs ausentes retornam `404 Not Found`.

```json
{
  "error": {
    "code": "CONFLICT",
    "message": "Este SKU já está cadastrado.",
    "fields": null
  }
}
```

## Estrutura

```text
./
├── main.py                     # API FastAPI, rotas e lógica de consulta
├── database.py                 # Conexão, schema, índices e transações SQLite
├── schemas.py                  # Validação de entrada e modelos de resposta
├── requirements.txt
├── requirements-dev.txt
├── static/
│   ├── index.html               # Painel web
│   ├── styles.css               # Identidade visual responsiva
│   ├── app.js                   # Interações e consumo da API
│   └── assets/albase-mark.svg   # Símbolo do AlBase
├── scripts/
│   ├── seed_demo.py              # Dados fictícios opcionais
│   └── create_previews.py        # Recria as prévias do README
├── docs/previews/               # Prévia PNG e animação GIF
├── Dockerfile
├── compose.yaml
└── LICENSE
```

Para recriar os PNGs e o GIF, instale também as dependências visuais de desenvolvimento e execute o script:

```bash
pip install -r requirements-dev.txt
python scripts/create_previews.py
```

## Dados e limites desta versão

O AlBase usa SQLite e salva uma base local em `data/albase.db`. Configure `ALBASE_DB_PATH` para indicar outro arquivo. WAL e transações ajudam a manter leituras e escritas consistentes neste formato de execução.

Esta versão não tem login, papéis de acesso, sincronização entre instalações ou migrações automáticas entre versões do schema. Use-a em desenvolvimento ou em um ambiente confiável; antes de expor a API a usuários ou à internet, adicione autenticação e controle de acesso adequados ao seu produto.

## Tecnologias

Python, FastAPI, Pydantic, SQLite, HTML, CSS e JavaScript nativo.

## Licença

MIT. Consulte [LICENSE](LICENSE).
