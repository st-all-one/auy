# auy — ecossistema: o que é crate próprio e o que é adotado

> **Estado:** proposta de arquitetura de sistemas. Não é contrato de implementação, não autoriza release.
> **Critério AIOA:** um crate próprio existe só quando há um **contrato canônico e invariantes transversais** a possuir. Protocolo aberto, codec, ORM, logger e engine vetorial são domínios maduros: auy configura e compõe, nunca reimplementa.
> **Núcleo inalterado:** `Operation + RequestContext + Artifact + Verify`. Os projetos abaixo ficam fora do core e entram por feature/adaptador no composition root.

## 1. Decisão final

| Necessidade | Adotar | Crate auy-owned | Por quê |
|---|---|---|---|
| OIDC/OAuth2 (Google, Apple, GitHub, Discord, gov.br) | [`openidconnect`](https://docs.rs/openidconnect/latest/openidconnect/), [`oauth2`](https://docs.rs/oauth2/latest/oauth2/), [`axum-login`](https://docs.rs/axum-login/latest/axum_login/) | `auth-auy` | O protocolo é maduro; o que falta é identidade verificada, `assurance`, typestate do fluxo e estados semânticos da sessão. |
| Roteamento SSR seguro | [`axum`](https://docs.rs/axum/latest/axum/), [`matchit`](https://docs.rs/matchit/latest/matchit/), [`TypedPath`](https://docs.rs/axum-extra/latest/axum_extra/routing/trait.TypedPath.html) | `router-auy` | O matcher é consolidado; auy possui `RouteSpec`, links tipados, registry fechado, headers/cookies canônicos. |
| Templates/SSR | [`askama`](https://askama.rs/en/stable/) (páginas), [`maud`](https://maud.lambda.xyz/) (componentes) | `template-auy` | Compile-time checked e sem VDOM; auy possui a fronteira `Markup`/`SanitizedHtml`, não um novo motor de template. |
| Imagem AVIF/WebP/JPEG | [`image`](https://docs.rs/image/latest/image/) + [`ravif`](https://docs.rs/ravif/latest/ravif/) + [`webp`](https://crates.io/crates/webp) | nenhum | O valor está no contrato do artefato (parâmetros versionados, hash dos bytes), não no codec. Fica em `auy gen`, no build. |
| Banco referencial | [SQLite](https://www.sqlite.org/) + [SQLx](https://docs.rs/sqlx/latest/sqlx/) ([`query!`](https://docs.rs/sqlx/latest/sqlx/macro.query.html)) | [`db-auy`](../../db-auy/README.md) (fronteira fina) | SQL e tipos checados no build, `:memory:` determinístico em teste, arquivo único na borda e domínio público. Decisão em [`decisions/db-primary-sqlite.md`](../decisions/db-primary-sqlite.md). |
| Engine SQLite-compatible opcional | [Turso](https://github.com/tursodatabase/turso) (MIT, compatível com SQLite, MVCC/CDC) e [Turso Sync](https://docs.turso.tech/sdk/rust/reference) | nenhum (mesma porta `db-auy`) | Troca de engine no papel `mundo`, nunca de contrato. Ainda não é 1.0, frontend Postgres é experimental e `push()`/`pull()` usa "last push wins": exige região dona por agregado. |
| Hot reload / watch | [`bacon`](https://dystroy.org/bacon/config/) ou [`notify`](https://docs.rs/notify/latest/notify/) | nenhum | É comando `auy dev`, não dependência de runtime; sem HMR/estado no cliente. |
| Busca vetorial local/edge | [`sqlite-vec`](https://github.com/asg017/sqlite-vec) (padrão), [`usearch`](https://docs.rs/usearch/latest/usearch/) e [Turso vetores exatos](https://github.com/tursodatabase/turso), SurrealDB vetor/híbrido (opcional) | `vector-auy` (contract-only) | A porta de relevância, isolamento de tenant, chaves sem PII e exatidão em teste são invariantes de produto; o motor é adaptador. |
| Log e telemetria | [`tracing`](https://docs.rs/tracing/latest/tracing/), [`tracing-subscriber`](https://docs.rs/tracing-subscriber/latest/tracing_subscriber/), [`opentelemetry`](https://docs.rs/opentelemetry/latest/opentelemetry/) + OTLP | `log-auy` (política fina) | LogTape é excelente em TS; em Rust o ecossistema já tem a API. Falta redaction fail-closed, pseudônimo HMAC e esquema de campos — isso é contrato. |
| Testes/cobertura | [`nextest`](https://nexte.st/), [`cargo-llvm-cov`](https://github.com/taiki-e/cargo-llvm-cov), [`insta`](https://insta.rs/docs/quickstart/), [`trybuild`](https://docs.rs/trybuild/latest/trybuild/), [`proptest`](https://docs.rs/proptest/latest/proptest/) | nenhum | São gates do `repo verify`/`auy verify`, não bibliotecas de produto. |
| Protocolo agêntico na página e no serviço | [WebMCP](https://webmachinelearning.github.io/webmcp) (experimental) e [MCP](https://modelcontextprotocol.io/specification/2026-07-28) via [`rmcp`](https://github.com/modelcontextprotocol/rust-sdk) | nenhum protocolo próprio; atributos em `html-auy`, política em `auy gen` | A página é a UI primária; ferramenta é projeção tipada da operação. Emissão e exposição detalhadas em [`06-webmcp-e-mcp.md`](06-webmcp-e-mcp.md). |

**Não criar:** codec de imagem, ORM, logger, engine vetorial, engine de hot reload, roteador próprio, segundo emissor de HTML/CSS. Cada um deles trocaria domínio maduro por manutenção permanente e abriria segunda verdade.

## 2. Projetos isolados propostos

| Projeto | Papel | Dono do contrato | Estado |
|---|---|---|---|
| [`auth-auy`](../../auth-auy/README.md) | identidade verificada e política de autenticação | `VerifiedIdentity`, `Assurance`, typestate do fluxo | proposta |
| [`router-auy`](../../router-auy/README.md) | rota tipada, registry fechado, headers/cookies | `RouteSpec`, `link`, política de resposta | proposta |
| [`template-auy`](../../template-auy/README.md) | composição SSR tipada sobre `html-auy` | `View`, `SanitizedHtml`, fronteira de escape | proposta |
| [`log-auy`](../../log-auy/README.md) | política de telemetria sobre `tracing` | `PolicyFields`, `RedactionPolicy`, `Pseudonym` | proposta |
| [`vector-auy`](../../vector-auy/README.md) | porta de relevância para IA local/edge | `VectorQuery`, `Hit`, `VectorIndex` | proposta |
| [`db-auy`](../../db-auy/README.md) | fronteira tipada com SQLite/SQLx | `QuerySpec`, `Tx`, `RecordRef`, jurisdição | proposta |

Cada projeto tem `MODULE.md` com dono, token, fronteira e invariantes; nenhum depende do `auy`. O framework apenas resolve adaptadores no composition root e agrega os gates. SurrealDB, Turso, Diesel e SeaORM ficam como alternativas registradas, não como caminho padrão.

## 3. O que fica no framework, não nos crates

- `auy gen`: manifesto de assets, `cdn.manifest.json`, `integrity`/`crossorigin`, derivados de imagem `ravif`/`image` com parâmetros versionados, golden e sidecar.
- `auy dev`: watch (`notify`/`bacon`), rebuild, restart atômico e recarga de navegador em modo dev — nunca em produção.
- `auy verify`: agrega `repo verify` dos crates, gates de rota/cache/SRI/telemetria, teste de remoção e medição real.
- `auy measure`: `target`, binário, dependências, cold start, p50/p95, bytes de resposta e decisões de cache; RUM escalar sem PII.

## 4. Regras de fronteira entre os projetos

1. Contrato não depende de implementação, framework, I/O ou contrato de outro módulo.
2. Caso de uso recebe portas prontas; `new`/`resolve`/`now`/`rand`/SQL fora do root.
3. Nenhum segredo, PII, id aleatório, timestamp gerado ou path absoluto em golden, `ctx`, erro ou log.
4. Uma verdade projetada em `semantic`/`json`/`trace`/`visual`/`voice`/`cli`; nenhum campo `a11y.*` ou `security.*`.
5. Toda invariante nova entra com sinal observável, erro acionável, população afetada, teste de remoção e medição antes/depois.
6. Dependência externa fica no papel `mundo`, atrás de feature; a árvore normal dos crates permanece mínima.
