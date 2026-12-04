# nerdifica-api

API do [nerdifica.com](https://nerdifica.com), feita com FastAPI (Python 3.12). Hoje ela expõe o cálculo de
juros compostos; o site ainda calcula tudo no navegador, então a API fica pronta para ferramentas futuras
com cálculo no servidor.

O site fica em [`nerdifica-site`](https://github.com/nerdifica/nerdifica-site) e a infraestrutura (nginx,
TLS, deploy, auditoria de segurança) em [`nerdifica-infra`](https://github.com/nerdifica/nerdifica-infra).

## Estrutura

```
src/
  main.py          # app FastAPI, CORS, tratamento de erros, /health
  config.py        # configurações (variáveis de ambiente)
  core/            # exceções de domínio (NerdificaException)
  financas/        # um pacote por nicho: router, schemas e service
tests/             # pytest
Dockerfile         # imagem de produção (2 estágios)
requirements.lock  # dependências com hash (gerado com uv)
```

Cada nicho é um pacote com `router.py`, `schemas.py` e `service.py`. A lógica fica no `service`, sem
depender do FastAPI.

## Endpoints

| Método | Caminho | Descrição |
|---|---|---|
| `POST` | `/api/v1/financas/juros-compostos` | Corpo `{principal, rate, periods}`; resposta `{result, interest_earned}` |
| `GET` | `/health` | Healthcheck do contêiner. **Não** é exposto pelo nginx (só `/api/` é repassado) |
| `GET` | `/docs`, `/redoc`, `/openapi.json` | Desligados por padrão; só em desenvolvimento (`DOCS_ENABLED=true`) |

As entradas têm limites (`principal` maior que 0 e até 1e12, `rate` de 0 a 1000, `periods` de 0 a
1200, sem `NaN` nem infinito, sem campos extras). Fora disso a resposta é 422, e um resultado grande demais
também responde 422 em vez de erro 500.

## Variáveis de ambiente

Definidas em `.env.example` (valores de desenvolvimento).

| Variável | Padrão | Efeito |
|---|---|---|
| `SITE_NAME` | `Nerdifica` | Título da aplicação |
| `CORS_ORIGINS` | `["http://localhost:3000"]` | Origens permitidas (lista JSON). Só o método `POST` e o cabeçalho `Content-Type` são aceitos |
| `DOCS_ENABLED` | `false` | Liga `/docs`, `/redoc` e `/openapi.json` (só em desenvolvimento) |

Em produção, `SITE_NAME` e `CORS_ORIGINS` vêm do `docker-compose.yml` do `nerdifica-infra`.

## Desenvolvimento

```bash
pip install --require-hashes -r requirements.lock
pip install --no-deps -e .
pip install "pytest>=8" "httpx>=0.27"
uvicorn src.main:app --reload      # http://localhost:8000
pytest
```

Para regenerar o `requirements.lock`, use o comando indicado no comentário do `Dockerfile`.

## Docker

Imagem em dois estágios (`python:3.12-slim`): as dependências são instaladas só a partir do lockfile com
hash, o código fica com dono root e o contêiner roda como o usuário sem privilégios `api`, na porta 8000.
O `Dockerfile` aplica as atualizações de segurança do Debian e define o `HEALTHCHECK` em `/health`.

Em produção o contêiner roda com sistema de arquivos somente leitura, sem capabilities extras e com limite
de memória; a imagem é fixada pelo SHA do commit.

## CI e deploy (`.github/workflows/deploy.yml`)

- **Pull request para `master`:** `test` (pytest e `pip-audit --strict` sobre o `requirements.lock`). Nada é
  publicado.
- **Push em `master` (merge = deploy):**
  1. `build-and-push`: constrói a imagem, escaneia com o Trivy (CRITICAL e HIGH com correção disponível
     reprovam) e publica `ghcr.io/nerdifica/nerdifica-api` (privada) com as tags `latest` e `<sha>`;
  2. `deploy` (ambiente `production` do GitHub, só `master`): conecta por SSH como o usuário `deploy` e
     executa `api <sha>`. O servidor só aceita esse comando (comando forçado) e volta sozinho para o SHA
     anterior se o contêiner novo não subir saudável.
- As GitHub Actions estão fixadas por SHA de commit e o Dependabot (Actions, Docker e pip) as mantém
  atualizadas. O repositório tem secret scanning com push protection e proteção da branch master.
- O deploy usa o segredo `DEPLOY_SSH_KEY`, o segredo `DEPLOY_KNOWN_HOSTS` e a variável `DEPLOY_HOST`, no ambiente `production`.
