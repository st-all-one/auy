# auy — WebMCP e MCP são extensões, não núcleo

> **Estado:** recorte mínimo. WebMCP é experimental (Chrome 149/Edge 150, `document.modelContext`); MCP de backend é estável e adotado via [`rmcp`](https://github.com/modelcontextprotocol/rust-sdk). Nenhum dos dois é promessa de release.

## 1. Uma operação, duas projeções

WebMCP é nativo da página e mantém o humano no loop; MCP de backend é serviço para plataformas de IA. Não se substituem (`../../ai-guides/protocols/webmcp_guide/02-motivacao-atuacao-vs-tools.md:28-49`). Nos dois casos a ferramenta é projeção da tabela `operations`: `name`/`toolname` é o `id`, o schema vem do contrato, a descrição é derivada do `MODULE.md` e o efeito consequente exige `dry-run` + confirmação.

Descritor de ferramenta, metadado e saída de modelo são **dados, nunca autoridade** (`../AIOA-thesis/draft/ai-optimized-architecture/auy/01-filosofia.md:22-24`). Nenhum agente nomeia destino, URL livre, credencial ou permissão. Leitura e escrita passam pelo mesmo caso de uso da UI; o adaptador valida e o destino autoriza por requisição.

## 2. Fronteira

- `html-auy` emite `toolname`/`tooldescription`/`toolparamdescription` no markup; `auy gen` emite o registro imperativo quando não há formulário.
- `router-auy` serve o endpoint same-origin; `exposedTo`/`fromOrigins` saem do manifesto e só aceitam origens seguras (`../../ai-guides/protocols/webmcp_guide/05-api-imperativa.md:111-121`).
- `auth-auy` decide efeito consequente; `log-auy` marca UGC com `untrustedContentHint` e redige antes de qualquer telemetria.
- Se uma ferramenta não casa com operação registrada, a emissão falha: nunca ação padrão.

## 3. O que fica fora do framework

CDN multi-provedor, service workers, descoberta JIT, negociação OAuth detalhada, orçamentos de caracteres, evals com modelo fixado e `expectedCall` são decisões do consumidor com caso de uso real (`../../ai-guides/protocols/webmcp_guide/09-seguranca.md:272-283`, `../../ai-guides/protocols/webmcp_guide/10-testes-e-avaliacoes.md:77-100`). O framework guarda apenas a regra de projeção e a fronteira acima; um protocolo novo entra por ADR ligada ao diff, sem segundo registro de ferramentas.

## 4. Gates

Nenhum. Não existe `mcp.*` ou `webmcp.*` no catálogo de gates. Se um incidente ou medição provar sinal não coberto pelos testes da operação, aí sim uma ADR propõe gate — com linha de base e teste de remoção.

**Próximo comando:** `python3 docs/ref/verificar.py`. Só depois de um consumidor real: gerar as projeções com `auy gen --check` e validar em navegador com origin trial.
