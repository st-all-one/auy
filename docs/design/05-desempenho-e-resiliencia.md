# auy — desempenho e resiliência por construção

> **Estado:** proposta de desenho. Não é contrato, não ativa gate, não publica número medido.
> **Norma:** `../AIOA-thesis/tese/`. Inventário canônico em `00-rascunho-de-decisoes.md`; este arquivo organiza ideias de desempenho, orçamento e defesa e diz **onde** cada uma pode ser possuída.
> **Regra de fronteira:** o framework não promete p75 de campo, capacidade fixa de requisições nem absorção de DDoS volumétrico. Ele possui o caminho curto, o orçamento executável e a falha barata; CDN, Collector e pessoas verificam o resto (`../AIOA-thesis/tese/25-limites-e-verificacao-humana.md:37-45`).

## 0. Veredito

O framework ajuda em duas frentes distintas:

1. **Desempenho:** elimina trabalho que não precisa existir — hidratação, template em runtime, transcode por requisição, minificação depois do render, parse de path próprio, cache imprevisível — e transforma o restante em orçamento e medição.
2. **Resiliência:** faz a rejeição barata acontecer **antes** da operação cara: registro fechado, validação no limite, política por requisição, chave de cache derivada, efeito idempotente e erro acionável.

A ordem do caminho é a própria defesa:

```mermaid
flowchart LR
  A[CDN/edge] --> B{304 em operação shared?}
  B -->|sim| C[304: zero origem, zero DB, zero render]
  B -->|não| D[registry fechado: op conhecida?]
  D -->|não| E[unmatched.operation + opções]
  D -->|sim| F[input validado + orçamento]
  F --> G[política por requisição]
  G --> H[caso de uso com portas]
  H --> I[artefato canônico + ETag]
  I --> J[headers/Vary/Cache-Control gerados]
```

## 1. Onde cada ideia pode ser possuída

| Dono | O que possui | O que não possui |
|---|---|---|
| `auy` núcleo / CLI | composition root, `operations`, envelope de erro, `gen`/`verify`/`measure`, `CacheKey`/`Vary` derivadas, orçamento declarado, ADRs e gates | HTML, CSS, SQL, cripto, engine de cache, logger |
| `auy-http` (feature do adaptador) | axum, rota projetada, headers/cookies canônicos, `If-None-Match`/`HEAD`, body limit, rate limit por política, TLS/HSTS | regra de negócio, autoridade implícita, ferramenta aberta |
| Crates isoladas | contrato e invariante de domínio: identidade, rota, view, storage, relevância, telemetria | framework, I/O no contrato, contrato de outro módulo |
| CDN / Collector | absorção volumétrica, cache de borda, `redactionprocessor`, WAF | autorização de efeito, correção de domínio |
| Consumidor | regras de negócio, populações afetadas, credenciais reais, amostragem com pessoas, jurisdição | substituir contrato por configuração paralela |

Nenhum campo `security.*`, `a11y.*` ou `universal.*` é criado: segurança e universalidade são propriedades de todas as projeções (`../AIOA-thesis/AGENTS.md:28-44`).

## 2. Desempenho objetivado

| Indicador | Mecanismo | Prova | Dono |
|---|---|---|---|
| **LCP** | Derivados AVIF/WebP/JPEG no build, `<picture>`/`SrcSet`/`Sizes`, `fetchpriority="high"` no herói e `loading="lazy"` abaixo da dobra (`01:187-189`); assets imutáveis com hash (`03:82`). | Golden de ordem de assets; `auy gen --check` byte a byte; TTFB p50/p95 com e sem revalidação. | `auy gen` + `html-auy` + CDN |
| **INP** | Sem VDOM, hidratação, ilhas ou estado serializado (`00:270`, `91:42`); `Partial`/`Swap` tipados (`00:131`); `askama` gera código no build. | Laboratório usa TBT como proxy; RUM escalar sem PII (`01:209`). Nunca prometer campo. | `template-auy` + `html-auy` |
| **CLS** | `width`/`height` obrigatórios, `font-display: swap`, `content-visibility` só com `contain-intrinsic-size`; preferências resolvidas no root antes da primeira pintura (`00:129`). | Teste de primeira pintura sem flashing (`00:303`); observação real permanece humana. | `html-auy` + root |
| **TTFB / cache** | `If-None-Match` e `HEAD` antes do caso de uso (`03` K6); `Cache-Control` por classe (`03` K7); `Vary` de subconjunto fechado (`03` K5). | Fake de porta conta zero chamadas em `304`; sessão diferente não compartilha cache. | `auy-http` + CDN |
| **Throughput** | Um binário por região, matcher estático, query compilada, sem transcode em requisição, transação por requisição no root, idempotência por `trace.signature` (`00:117`). | `auy measure` com carga sintética: p50/p95, erro, golden estável, zero efeito duplicado. | framework + `db-auy` |
| **CPU/RAM** | Core `no_std`/zero I/O (`00:267`), CLI fora da imagem, ordem determinística sem `HashMap` solto, costuras limitadas a três. | `auy measure`: binário, deps, cold start, RSS e alocações por request (campos propostos em `03` K9). | framework |

`Vary` live é vetor de fragmentação: se `User-Agent` ou `Accept-Language` arbitrário entrar na chave, o atacante destrói o hit rate e devolve carga à origem. Por isso K5 deriva a chave de campos declarados e nunca de sessão em cache compartilhado.

## 3. Defesa por superfície

| Superfície | Ameaça | Mecanismo possuído | Prova |
|---|---|---|---|
| Query string / GET URL | path traversal, open redirect, `javascript:`/`data:`, parâmetro como destino, mass assignment via query | `RouteSpec` + `TypedPath` + newtypes; operação desconhecida falha; `LUrl`/`ExternalUrl` validados; campos não declarados descartados (`01:95-115`) | `trybuild` para captura órfã; golden de 404/405 com opções |
| Formulário | CSRF, injeção HTML, colagem bloqueada, erro sem `lang` | `Input` validado no adaptador, CSRF por requisição no tipo do método, `Field`/`FieldState`, `:user-invalid`+`aria-invalid`, PRG (`01:104-115`) | e2e sem JS; golden do mesmo `<form>` com foco no primeiro inválido |
| Envio de requisição (saída) | SSRF, tool aberto, exfiltração, replay de efeito | nenhum `shell`/URL livre/caminho livre/credencial escolhida pelo chamador (`00:188`); descritor fixado por hash; `event_id = trace.signature` | `unmatched.operation` em ferramenta desconhecida; replay não duplica efeito |
| Headers | CRLF injection, CSP ausente, cache privado vazando PII, CORS permissivo | valores tipados e escapados; `Content-Security-Policy`, `Referrer-Policy`, `X-Content-Type-Options`, `frame-ancestors` derivados no adaptador; `Vary` fechado; `UseCredentials` só com origem explícita | golden de cabeçalhos em ordem fixa; teste com sessão variada |
| Cookies / sessão | fixation, hijack, CSRF, token em cliente | `__Host-`/`HttpOnly`/`Secure`/`SameSite`, jar assinado/privado no root, token em hash, autorização por requisição (`01:79-86`) | teste de rotação revogando token anterior; nenhum token em golden/`ctx`/log |
| SQL / storage | injeção, cross-tenant, jurisdiction bypass, commit parcial | `QuerySpec` com binds, `query!` em compile time, tabela/jurisdição do manifesto, `Tx` root-owned, `check()` antes de commit (`db-auy`) | schema drift falha no build; nenhum SQL em caso de uso; `secrets.absent` |
| HTML/CSS emitidos | XSS persistente, markup cru, SRI ausente, cloaking | `html!` tipado, sem `Raw`/`PreEscaped`/`safe`; `SanitizedHtml` só via sanitizador; `Integrity`+`CrossOrigin` em asset externo; `audit::check` | `trybuild` de sink cru; golden sem comentário/fingerprint; `sri.external` proposto |
| Vetores / IA | RAG poisoning, tenant cruzado, chave com PII, ferramenta aberta | `Namespace` do contexto autenticado, chave opaca, payload por contrato, schema versionado, prompt/descritor por hash, saída de modelo como dado (`vector-auy`) | exato em teste; nenhum hit entre tenants; nenhuma chave reconhecível em golden |
| Telemetria / logs | log injection, vazamento de PII, exaustão de disco por volume | allowlist fail-closed, `#[instrument(skip_all)]`, HMAC, subscriber só no binário, OTLP via Collector com `redactionprocessor` (`log-auy`) | campo desconhecido descartado; nenhum `Debug` de request; pseudônimo estável |
| Build / derivados | dependency poisoning, golden editado à mão, segredo em artefato | `Cargo.lock` e hashes fixados, `gen.only_path`, marcador `@generated`, `auy gen --check`, ADR para dependência nova | duas execuções byte-idênticas; `cargo deny/audit/machete`; `secrets.absent` |
| Cache CDN | cache poisoning, fragmentação por `Vary`, dados privados em cache compartilhado | hash no caminho, SRI, `CacheKey` derivada de conjunto fechado, `shared` opt-in com ADR (`03` K5/K11) | sessão diferente não compartilha; `304` não executa uso case |

## 4. Invasão, infecção, poisoning — como o desenho responde

- **Invasão** (bypass de auth, injeção, SSRF, hijack): a defesa é *autoridade por requisição* e *rejeição antes do efeito*. Contrato nomeia a operação; adaptador valida; destino autoriza (`../AIOA-thesis/AGENTS.md:40`). Nenhum guard global opaco, nenhuma ferramenta aberta, nenhum parâmetro escolhendo destino.
- **Infecção** (supply chain, markup cru, log/metric injection, artefato alterado): a defesa é *fronteira tipada + derivado verificado*. Sanitizador produz `SanitizedHtml`; gerador produz manifesto e golden; `gen --check` compara bytes; telemetria usa campos estruturados, nunca interpolação.
- **Poisoning** (RAG/vetor, prompt/descritor de ferramenta, schema, cache): a defesa é *proveniência e versionamento*. `namespace` vem do contexto, `schema_version` é selado na trilha, descritor e dependência são fixados por hash/commit, saída de modelo é dado e nunca autoridade (`../AIOA-thesis/AGENTS.md:156-162`).

A tese não prova resistência a ataque real (`../AIOA-thesis/tese/25-limites-e-verificacao-humana.md:41`): gates mostram forma, não ausência de explorabilidade. Teste adversarial por ameaça continua humano.

## 5. Gates — nenhum ativo

Nenhum gate específico de desempenho entra em `verify --strict` hoje. Os dois com sinal próprio são `budget.enforced` e `cache.key`: entram só com linha de base, ADR ligada ao diff e teste de remoção. `route.contract` e `form.csrf` pertencem ao inventário de gates base; `telemetry.fail_closed` e `vector.tenant` são reação a incidente, não caminho comum. O conjunto atual continua sendo os 14 gates base + condicionais (`../AIOA-thesis/AGENTS.md:107-129`).

## 6. Medição honesta

`auy measure` deve declarar `target_triple`, `binary_bytes`, `deps_normal`, `cold_start_ms`, `p50_ms`, `p95_ms`, `rss_bytes`, `allocations_per_request`, `error_rate`, `cache_hit_ratio`, `runner`, `git_sha` e população sintética (`03` K9 ampliado). Duas execuções com o mesmo golden; RUM escalar sem PII para campo. Número sem runner e commit é opinião (`91:13`).

## 7. Limites e próximos comandos

**Não prometido:** LCP/INP/CLS de campo, N req/s fixo, DDoS volumétrico, conformidade, correção de domínio, resistência a ataque real. Rate limit e WAF ficam no adaptador/CDN; o core não conhece IP, tenant ou janela.

**Próximos comandos:** converter L1–L5 do inventário em ADRs anexadas ao diff; implementar `budget.enforced` e `cache.key` com teste de remoção; rodar `auy measure` pela primeira vez com runner declarado; repetir `auy verify module=<id> --strict` duas vezes com o mesmo golden.

## 8. Wire

JSON é a única wire pública. `.proto`, gRPC e a feature `wire-proto` são extensões do consumidor: se um caso real medir ganho, o descritor é gerado por `auy gen` e nunca editado à mão. Não há protobuf no núcleo.
