# auy

Framework Rust full-stack, server-side e o menos invasivo possível, sob a tese AIOA.

**Caminho único — o que 80% dos consumidores usam:** escrever uma operação (`Operation`), um contexto imutável (`RequestContext`), um artefato (`Page`/`Markup` + `StyleSheet`) e um comando de prova (`auy verify module=X --strict`). Rota, link, golden e ferramenta são projeções da operação; o resto é infraestrutura resolvida pelo framework.

**O framework não possui:** interpretador de HTML, emissor de CSS, store de sessão, ORM, rota mágica, protocolo agêntico ou promessa de CWV/resistência a ataque. SQLite + SQLx é o default de persistência; JSON é a única wire pública. Tudo o mais é extensão do consumidor com ADR ligada ao diff.

Leitura na ordem:

- [rascunho de decisões](docs/design/00-rascunho-de-decisoes.md) — inventário e critério de gate
- [o que o framework resolve](docs/design/01-o-que-o-framework-resolve.md) — ergonomia e caminho de desenvolvimento
- [núcleo mínimo verificado](docs/ref/91-nucleo-minimo.md) — corte que já basta para as perguntas de suficiência
- [desempenho, orçamento e defesa](docs/design/05-desempenho-e-resiliencia.md)
- [WebMCP e MCP: extensão opcional](docs/design/06-webmcp-e-mcp.md)
- [integração profunda com IA](docs/design/07-integracao-ia-profunda.md) — operações, portas e proveniência para agente, RAG, MCP, AG-UI e HITL

Extensões com dono e gatilho medido: [CDN/edge](docs/design/03-cdn-e-edge.md), [ecossistema e engines](docs/design/04-ecossistema.md), [limitações upstream](docs/design/02-limitacoes-upstream.md).

Decisões ligadas ao diff: [SQLite como banco primário](decisions/db-primary-sqlite.md) · [cache compartilhado](decisions/K-public-cache.md) · [SRI em assets externos](decisions/K11-sri-external.md).
