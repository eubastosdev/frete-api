[Português](README.md) · **English**

# Frete API

A REST API built with **Python + FastAPI** that quotes road freight in Brazil. You send the postal codes (CEPs) and the cargo details; the API validates the addresses, finds the route, estimates tolls and applies a freight table based on the number of axles.

The same rules are also exposed as an **MCP** tool, so AI agents can request quotes without reimplementing the calculation.

## What it does

- Validates input with Pydantic
- Looks up postal codes on [ViaCEP](https://viacep.com.br)
- Gets distance, duration and a toll estimate from the Google Routes API
- Calculates freight per kilometer and number of axles, plus loading and unloading costs
- Requires a deadline for urgent shipments
- Protects the quote route and the MCP server with an API key
- Generates interactive documentation (Swagger) automatically

## How it works

```text
POST /cotacao
   │
   ├─ 1. validates the key and the cargo data
   ├─ 2. looks up origin and destination CEPs  →  ViaCEP
   ├─ 3. gets route, duration and tolls        →  Google Routes
   ├─ 4. applies the freight table             →  app/data/tabela_frete.json
   └─ 5. returns the detailed quote
```

### Pricing rule

```text
base freight = distance (km) × axle rate + loading and unloading
final quote  = base freight + estimated tolls
```

Example with 500 km and 3 axles:

```text
500 × 5.0977        = R$ 2,548.85
2,548.85 + 541.86   = R$ 3,090.71
```

The table covers vehicles with 2, 3, 4, 5, 6, 7 and 9 axles. Weight, declared value and number of packages are validated and returned in the response, but they do not affect the price yet.

> Tolls are an **estimate** from Google Routes. The amount charged to commercial vehicles depends on category, number of axles and toll operator.

## Tech stack

Python · FastAPI · Pydantic · HTTPX · MCP Python SDK · Pytest · Vercel

## Getting started

You need Python 3.12 or later and a [Google Routes API](https://developers.google.com/maps/documentation/routes) key.

```bash
git clone https://github.com/eubastosdev/frete-api.git
cd frete-api

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

pip install -r requirements.txt
```

Create a `.env` file in the project root:

```env
GOOGLE_MAPS_API_KEY=your-google-key
FRETE_API_KEY=a-secret-key-you-create
```

Both variables are required: the app will not start without them. Then run the server:

```bash
python -m uvicorn app.main:app --reload
```

The API runs at `http://127.0.0.1:8000`, with interactive docs at `http://127.0.0.1:8000/docs`.

## Endpoints

| Method | Route | Description |
| --- | --- | --- |
| `GET` | `/` | Welcome message |
| `GET` | `/health` | Health check |
| `POST` | `/cotacao` | Calculates a quote (requires the `X-API-Key` header) |
| `POST` | `/mcp/` | MCP server (Streamable HTTP; requires the key) |

### Example

Field names are in Portuguese:

| Field | Meaning |
| --- | --- |
| `cep_origem`, `cep_destino` | Origin and destination postal codes |
| `peso_total_kg` | Total weight in kg |
| `valor_declarado` | Declared value |
| `quantidade_volumes` | Number of packages |
| `numero_eixos` | Number of axles |
| `urgencia` | `normal` or `urgente` (urgent) |
| `data_limite` | Deadline, required when `urgencia` is `urgente` |

```bash
curl -X POST http://127.0.0.1:8000/cotacao \
  -H "Content-Type: application/json" \
  -H "X-API-Key: a-secret-key-you-create" \
  -d '{
    "cep_origem": "30130-010",
    "cep_destino": "01001-000",
    "peso_total_kg": 15000,
    "valor_declarado": 45000,
    "quantidade_volumes": 500,
    "numero_eixos": 3,
    "urgencia": "normal",
    "data_limite": null
  }'
```

The response includes the addresses, the route, the calculation breakdown and a summary. The values below are illustrative:

```json
{
  "resumo_cotacao": {
    "frete_base": 3514.94,
    "pedagio_estimado": 25.6,
    "valor_total_cotacao": 3540.54,
    "moeda": "BRL"
  }
}
```

### Errors

| Code | When it happens |
| --- | --- |
| `401` | The `X-API-Key` header is missing |
| `403` | The key is invalid |
| `422` | Invalid data, unknown postal code or no route found |
| `502` / `504` | ViaCEP or Google Routes failed or timed out |

## Using it with AI agents (MCP)

The MCP server publishes the `calcular_cotacao_frete` tool, which takes the same fields as `POST /cotacao`.

Every call needs the `FRETE_API_KEY`, in the `X-API-Key` header or as `Authorization: Bearer your-key`. Clients that only support OAuth or unauthenticated access cannot connect; in that case, use `POST /cotacao`.

Accepted hosts and origins are listed in `transport_security`, in `app/main.py`; if you deploy to another address, add your domain there.

## Tests

```bash
python -m pytest -v
```

There are 18 tests covering the calculation, data validation, API and MCP authentication, and the full endpoint. ViaCEP and Google Routes are mocked, so tests use no quota and no network. The environment variables must exist, but any value works.

## Project structure

```text
api/index.py          Vercel entry point
app/
├── main.py           FastAPI app and MCP mount
├── mcp_server.py     MCP quote tool
├── config.py         Environment variables
├── security.py       Key check for the API and MCP
├── data/             Freight table in JSON
├── models/           Input and output contracts (Pydantic)
├── routes/           /cotacao route
└── services/         Postal code, route, calculation and quote assembly
tests/                Automated tests
```

## Deploying to Vercel

1. Import the repository into Vercel.
2. In **Settings → Environment Variables**, create `GOOGLE_MAPS_API_KEY` and `FRETE_API_KEY`.
3. Deploy, then check `/health` and `/docs`.

Never commit the `.env` file; it is already in `.gitignore`.

## Next steps

- [ ] Structured logs
- [ ] Quote history in a database
- [ ] Toll data source built for commercial vehicles
- [ ] Automated freight table updates
- [ ] Monitoring

## Author

**Luiz** · [GitHub](https://github.com/eubastosdev) · [LinkedIn](https://www.linkedin.com/in/luiz-pereira-3803a4335)
