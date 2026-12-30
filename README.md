**Português** · [English](README.en.md)

# Frete API

API REST em **Python + FastAPI** que calcula cotações de frete rodoviário. Você informa os CEPs e os dados da carga; a API valida os endereços, descobre a rota, estima o pedágio e aplica a tabela de frete por número de eixos.

As mesmas regras também ficam disponíveis como ferramenta **MCP**, para que agentes de IA façam cotações sem reimplementar o cálculo.

## O que a API faz

- Valida os dados de entrada com Pydantic
- Consulta os CEPs no [ViaCEP](https://viacep.com.br)
- Obtém distância, duração e estimativa de pedágio na Google Routes API
- Calcula o frete por quilômetro e número de eixos, com custo de carga e descarga
- Exige data limite quando o envio é urgente
- Protege a rota de cotação e o servidor MCP com chave de API
- Gera documentação interativa (Swagger) automaticamente

## Como funciona

```text
POST /cotacao
   │
   ├─ 1. valida a chave e os dados da carga
   ├─ 2. consulta os CEPs de origem e destino  →  ViaCEP
   ├─ 3. calcula rota, duração e pedágio       →  Google Routes
   ├─ 4. aplica a tabela de frete              →  app/data/tabela_frete.json
   └─ 5. devolve a cotação detalhada
```

### Regra de cálculo

```text
frete base    = distância (km) × coeficiente do eixo + carga e descarga
cotação final = frete base + pedágio estimado
```

Exemplo com 500 km e 3 eixos:

```text
500 × 5,0977        = R$ 2.548,85
2.548,85 + 541,86   = R$ 3.090,71
```

A tabela atende veículos de 2, 3, 4, 5, 6, 7 e 9 eixos. O peso, o valor declarado e a quantidade de volumes são validados e devolvidos na resposta, mas ainda não alteram o preço.

> O pedágio é uma **estimativa** da Google Routes. O valor cobrado de veículos comerciais varia com a categoria, o número de eixos e a concessionária.

## Tecnologias

Python · FastAPI · Pydantic · HTTPX · MCP Python SDK · Pytest · Vercel

## Como executar

Você precisa do Python 3.12 ou superior e de uma chave da [Google Routes API](https://developers.google.com/maps/documentation/routes).

```bash
git clone https://github.com/eubastosdev/frete-api.git
cd frete-api

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

pip install -r requirements.txt
```

Crie um arquivo `.env` na raiz:

```env
GOOGLE_MAPS_API_KEY=sua-chave-do-google
FRETE_API_KEY=uma-chave-secreta-criada-por-voce
```

As duas variáveis são obrigatórias: sem elas a aplicação não inicia. Depois, suba o servidor:

```bash
python -m uvicorn app.main:app --reload
```

A API responde em `http://127.0.0.1:8000`, e a documentação interativa fica em `http://127.0.0.1:8000/docs`.

## Endpoints

| Método | Rota | Descrição |
| --- | --- | --- |
| `GET` | `/` | Mensagem de boas-vindas |
| `GET` | `/health` | Verificação de disponibilidade |
| `POST` | `/cotacao` | Calcula uma cotação (exige o cabeçalho `X-API-Key`) |
| `POST` | `/mcp/` | Servidor MCP (Streamable HTTP; exige a chave) |

### Exemplo

```bash
curl -X POST http://127.0.0.1:8000/cotacao \
  -H "Content-Type: application/json" \
  -H "X-API-Key: uma-chave-secreta-criada-por-voce" \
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

A resposta traz os endereços, a rota, o detalhamento do cálculo e um resumo. Os valores abaixo são ilustrativos:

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

### Erros

| Código | Quando acontece |
| --- | --- |
| `401` | O cabeçalho `X-API-Key` não foi enviado |
| `403` | A chave enviada é inválida |
| `422` | Dados inválidos, CEP inexistente ou rota não encontrada |
| `502` / `504` | O ViaCEP ou a Google Routes falhou ou demorou para responder |

## Uso com agentes de IA (MCP)

O servidor MCP publica a ferramenta `calcular_cotacao_frete`, que recebe os mesmos campos de `POST /cotacao`.

Toda chamada precisa da `FRETE_API_KEY`, no cabeçalho `X-API-Key` ou como `Authorization: Bearer sua-chave`. Clientes que só aceitam OAuth ou acesso sem autenticação não conseguem se conectar; nesse caso, use `POST /cotacao`.

Os domínios e as origens aceitos ficam na lista `transport_security`, em `app/main.py`; ao publicar em outro endereço, inclua o seu domínio ali.

## Testes

```bash
python -m pytest -v
```

São 18 testes, que cobrem o cálculo, a validação dos dados, a autenticação da API e do MCP e o endpoint completo. O ViaCEP e a Google Routes são simulados, então os testes não gastam cota nem usam a internet. As variáveis de ambiente precisam existir, mas podem ter qualquer valor.

## Estrutura

```text
api/index.py          Ponto de entrada para a Vercel
app/
├── main.py           Aplicação FastAPI e montagem do MCP
├── mcp_server.py     Ferramenta MCP de cotação
├── config.py         Variáveis de ambiente
├── security.py       Verificação da chave na API e no MCP
├── data/             Tabela de frete em JSON
├── models/           Contratos de entrada e saída (Pydantic)
├── routes/           Rota /cotacao
└── services/         CEP, rota, cálculo e montagem da cotação
tests/                Testes automatizados
```

## Deploy na Vercel

1. Importe o repositório na Vercel.
2. Em **Settings → Environment Variables**, crie `GOOGLE_MAPS_API_KEY` e `FRETE_API_KEY`.
3. Publique e confira `/health` e `/docs`.

Nunca versione o arquivo `.env`; ele já está no `.gitignore`.

## Próximos passos

- [ ] Logs estruturados
- [ ] Histórico de cotações em banco de dados
- [ ] Fonte de pedágio específica para veículos comerciais
- [ ] Atualização automatizada da tabela de frete
- [ ] Monitoramento

## Autor

**Luiz** · [GitHub](https://github.com/eubastosdev) · [LinkedIn](https://www.linkedin.com/in/luiz-pereira-3803a4335)
