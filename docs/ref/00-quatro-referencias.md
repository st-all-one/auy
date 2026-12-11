# Dossiê — o que quatro frameworks resolvem pelo desenvolvedor

> **Estado:** dossiê de referência, não normativo. A norma do `auy` continua em `docs/design/00-rascunho-de-decisoes.md` e na tese AIOA.
> **Contrato de citação:** `URL:linha` para página lida via leitor de texto; `docs/ref/samples/arquivo:linha` para sample byte-idêntico; `não verificado` para o que não foi lido. Numeração de `URL:linha` pode mudar entre fetchs; a numeração dos samples é fixada por hash em [`samples/MANIFEST.md`](samples/MANIFEST.md).
> **Verificação:** `python3 docs/ref/verificar.py [--online]` — conferes samples, citações locais, tabelas e trechos verbatim.

## 0. Superfície medida

| Sistema | Natureza da promessa | Fontes primárias lidas | Sample fixado | Estado observado |
|---|---|---|---|---|
| Hono | "small, simple, ultrafast web framework built on Web Standards"; `hono/tiny` com menos de 14 kB e zero dependências (`https://hono.dev/docs:3,9`) | índice, `api/context`, `api/routing`, `guides/best-practices`, `guides/rpc`, `concepts/middleware`, `concepts/stacks` | `hono-context.md`, `hono-best-practices.md` | estável; `guides/routing` retornou 404, usei `api/routing` (`não verificado` quanto ao guia) |
| Topcoat | "server-rendered web framework"; componentes async produzem HTML e expressões compilam para Rust + JS sem WASM no cliente (`docs/ref/samples/topcoat-llms.txt:3`) | `llms.txt` e docs linkadas via índice, blog de anúncio, docs.rs | `topcoat-llms.txt` | experimental, breaking changes (`https://docs.rs/topcoat/latest/topcoat/:39`) |
| Leptos | Uma árvore reativa Rust compartilhada entre servidor e navegador; SSR/hidratação e `#[server]` como RPC (`https://book.leptos.dev/server/25_server_functions.html:3`) | livro oficial, README, capítulos de SSR, router, forms, islands, extractors | `leptos-server-functions.md` | estável; números de WASM/TTFB são afirmações do guia, não medição própria |
| Laravel Rust | "full-stack, batteries-included web framework", beta 0.x, com models, filas, workflows e Inertia (`https://laravel.com/rust:3,21`) | README do branch `0.x`, página do produto, blog de anúncio, docs.rs, docs de validação/routing/models | `laravel-validation.md` | beta; benchmarks internos (18x, 62 ms, 16 MB) são `não verificado` independentemente |

## 1. Hono — a referência principal de ergonomia

**Frase-síntese:** "Hono makes easy things easy and hard things easy" (`https://hono.dev/docs/concepts/stacks:3`). O complemento honesto está em `docs/ref/samples/hono-best-practices.md:3`: "Hono is very flexible. You can write your app as you like" — é exatamente o ponto que a AIOA condiciona: liberdade sem caminho de ouro vira duas formas corretas e decisão por palpite.

### Mecanismos observáveis

1. **Superfície pequena.** `app.get/post/put/delete`, `all`, `on`, `use`, `route`, `basePath`, `notFound`, `onError`, `fetch`, `request` são a API (`https://hono.dev/docs/api/hono:14-27`). Um hello world cabe em três linhas (`https://hono.dev/docs:5-9`).
2. **Rota por recurso e parâmetro tipado.** `app.route('/book', book)` monta uma instância; `:id` vira tipo literal inferido (`https://hono.dev/docs/api/routing:119-137`, `https://hono.dev/docs:219`). O custo é a ordem de registro: agrupamento mal ordenado pode gerar 404 silencioso (`https://hono.dev/docs/api/routing:269`).
3. **Contexto por requisição.** Um `Context` nasce por request e vive até a resposta; `c.req`, `c.json`, `c.html`, `c.status`, `c.header`, `c.set/c.get/c.var` (`docs/ref/samples/hono-context.md:3`). Valores `Variables` são tipados via generics, mas o objeto é um saco mutável com vida limitada à request (`docs/ref/samples/hono-context.md:182-184,236-238`).
4. **Middleware cebola.** Handler retorna `Response`; middleware chama `await next()` ou encerra antes. Ordem de registro define o antes e o depois (`https://hono.dev/docs/concepts/middleware:5-9,37-39`). Exceções caem em `app.onError()`; `next()` não lança, o que dispensa try/catch por padrão (`https://hono.dev/docs/concepts/middleware:77`).
5. **Validação fina antes do handler.** O validador embutido é "muito fino" (`https://hono.dev/docs/guides/validation:3`); a boa prática atual usa `defineHandler()` com Standard Schema e rejeita com `400` antes de rodar a regra (`docs/ref/samples/hono-best-practices.md:8`). Middleware de autenticação fica **ao lado do handler**, não espalhado globalmente (`https://hono.dev/docs/guides/best-practices:59-72`).
6. **RPC por tipo compartilhado.** `export type AppType = typeof route`; `hc<AppType>(url)` infere entrada e saída, incluindo status explícitos (`https://hono.dev/docs/guides/rpc:3-9,105,164-169`). Custo: monorepo com `strict: true`, `c.notFound()` não infere e deve virar `c.json(..., 404)` (`https://hono.dev/docs/guides/rpc:9,213`).
7. **Roteadores trocáveis.** `RegExpRouter` compila um regex único; `SmartRouter`, `LinearRouter` e `PatternRouter` cobrem outros regimes (`https://hono.dev/docs/concepts/routers:9-17,36-48`). Alegação de velocidade é da documentação, não medida aqui.
8. **Teste sem servidor externo.** `app.request(path, options)` devolve `Response` (`https://hono.dev/docs/api/hono:128-140`), com `app.notFound`/`app.onError` no topo (`https://hono.dev/docs/api/hono:36,53,66`).

### Trecho verbatim

`https://raw.githubusercontent.com/honojs/website/main/docs/api/context.md:13-19`

```ts
app.get('/hello', (c) => {
  const userAgent = c.req.header('User-Agent')
  // ...
  // ---cut-start---
  return c.text(`Hello, ${userAgent}`)
  // ---cut-end---
})
```

`https://raw.githubusercontent.com/honojs/website/main/docs/guides/best-practices.md:14-24`

```ts
app.post(
  '/books',
  defineHandler({
    json: z.object({ title: z.string(), author: z.string() }),
  })(async (c, { json }) => {
    // `json` is `{ title: string; author: string }`
    const book = await db.books.create(json)
    c.status(201)
    return book
  })
)
```

### Vereditos

| Mecanismo | Veredito | Razão |
|---|---|---|
| Handler pequeno com contexto implícito por request | **incorpora** | Reduz decisão: o desenvolvedor recebe entrada tipada e contexto já resolvido |
| Rota como chamada tipada e montagem por recurso | **incorpora** | Casa com operação nomeada e token canônico da tese |
| `defineHandler` com validação antes do handler | **incorpora** | É exatamente "contrato nomeia, adaptador valida" |
| Middleware ao lado do handler | **condiciona** | Útil para autenticação, mas ordem global não pode virar autoridade implícita |
| `Context` mutável `c.set/c.get` | **condiciona** | O conceito de request-scoped entra; a mutabilidade vira `RequestContext` imutável no root |
| RPC para cliente Web | **rejeita** como superfície de produto | Nosso default é documento completo; o análogo é registro tipado para CLI/testes, não cliente JS |
| JSX/HTML no servidor com `dangerouslySetInnerHTML` | **rejeita** | Reintroduz second truth de HTML e sink cru (`https://hono.dev/docs/guides/jsx:175-189`) |
| "Write your app as you like" | **rejeita** | A tese exige um caminho de ouro e `gen.only_path`, não flexibilidade ritualizada |

### Lacunas

`https://hono.dev/docs/guides/routing` retornou 404; usei `https://hono.dev/docs/api/routing`. Numerações de `hono.dev` vêm de markdown negociado, não de commit fixado; o repo `honojs/hono` não foi lido (`não verificado`). Benchmarks e limites de tamanho são afirmações da documentação. O custo real de RPC em monorepo grande não foi medido.

## 2. Topcoat — convenção e contexto por tipo

**Promessa central:** o desenvolvedor escreve `async fn` com `&Cx`; rota, view, assets, sessão e runtime vêm do framework. A diferença em relação ao Leptos é deliberada: HTML é sempre produzido no servidor e a interatividade é Rust compilado para JavaScript, sem client WASM (`docs/ref/samples/topcoat-llms.txt:3`).

### Mecanismos observáveis

1. **Roteamento por árvore de módulos.** `module_router!()` mapeia o módulo que o contém para `/`; descendentes viram segmentos kebab-case; `mod` é a única declaração, sem varredura de filesystem e sem nome de função na URL (`docs/ref/samples/topcoat-llms.txt:38-41`). `#[page]` é GET, `#[route(POST)]` serve `IntoResponse`, `#[layout]` e `#[layer]` tratam casca e interceptação (`docs/ref/samples/topcoat-llms.txt:42-45`).
2. **`Cx` por tipo exato.** `context::<T>(cx)`, `try_context`, `cx.with(value)` cria filha que sombreia sem apagar; valores compartilhados entre requests entram no builder do router (`docs/ref/samples/topcoat-llms.txt:76-83`). A filosofia é "functions, not middlewares": `require_auth(cx)` é chamado onde precisar e `#[memoize]` deduplica por request (`https://raw.githubusercontent.com/tokio-rs/topcoat/main/docs/context.md:176,216,252`).
3. **`href!` tipado.** Links internos são gerados a partir do handler e dos parâmetros; nomes de rota não aparecem como string solta (`docs/ref/samples/topcoat-llms.txt:45`). Duplicidade de path + método panic; trailing slash redireciona (`docs/ref/samples/topcoat-llms.txt:46`).
4. **Extratores com limite.** `Form` lê query em GET/HEAD e corpo urlencoded nos demais; `Json` para API; limite padrão de 2 MiB configurável por `BodyLimit` (`docs/ref/samples/topcoat-llms.txt:46-47`).
5. **Sessão segura por construção.** `CookieLayer`, `session::start/token_hash/stop/refresh/rotate`; o cookie é `__Host-`/Secure/HttpOnly/SameSite=Lax, o banco guarda hash SHA-256, nunca token cru (`https://raw.githubusercontent.com/tokio-rs/topcoat/main/docs/session.md:9,13-17,25,72,88`).
6. **CLI e preset.** `topcoat new app --recommended` gera router, Toasty/SQLite, runtime, Tailwind, UI, fontes e exemplo; `topcoat dev` reconstrói e recarrega; `topcoat fmt` formata dentro das macros; `topcoat l10n check` valida chaves (`docs/ref/samples/topcoat-llms.txt:9,32`).
7. **Runtime é opt-in.** `$(...)`, `@event`, `:attr`, `#[procedure]` e `#[shard]` existem, mas exigem script no `<head>`, `RuntimeLayer` e bundle; shards e procedures bypassam guards de página e exigem autorização própria (`docs/ref/samples/topcoat-llms.txt:85-92`).

### Trecho verbatim

`https://raw.githubusercontent.com/tokio-rs/topcoat/main/llms.txt:14-27`

```rust
use topcoat::{Result, context::Cx, router::{module_router, page}, view::{View, view}};

#[tokio::main]
async fn main() {
    topcoat::start(module_router!().build()).await.unwrap();
}

#[page]
async fn home(cx: &Cx) -> Result<impl View> {
    Ok(view! {
        <!DOCTYPE html>
        <html><head>topcoat::dev::script()</head><body><h1>"Hello"</h1></body></html>
    })
}
```

### Vereditos

| Mecanismo | Veredito | Razão |
|---|---|---|
| Rota derivada da árvore de módulos, sem scanner | **incorpora** | É maior localidade e casa com `MODULE.md` por módulo |
| `&Cx` obrigatório e helpers no ponto de uso | **incorpora** | Mantém autoridade explícita e composition root auditável |
| `href!` para links internos | **incorpora** | Equivale a `Href`/`LUrl` validados do html-auy, sem string solta |
| `#[memoize]` por request | **condiciona** | Determinístico e útil; entra só com gatilho de chamada repetida medido |
| Token de sessão em hash + cookie `__Host-` | **incorpora** | Casa com redação e menor privilégio da tese |
| `topcoat fmt` e `l10n check` como comandos de ouro | **incorpora** | Um caminho gerado, erro acionável, sem edição manual de derivado |
| `$(...)`, `signal`, `#[shard]`, `#[procedure]` | **rejeita** | Exige runtime no browser e revalidação de input client; html-auy é artefato |
| `view!`/`#[component]` próprios | **rejeita** | Segunda sintaxe de HTML ao lado de `html!` |

### Lacunas

`docs/router/content/forms.md` retornou 404; formulários vieram de `content.md` e do índice. Validação profunda e integração Toasty estão no roadmap (`https://docs.rs/topcoat/latest/topcoat/:236`). Não li o código dos crates; assinaturas além das citadas ficam `não verificado`. Artigo de setembro de 2026 sobre servidores e `cli fmt` não foram abertos.

## 3. Leptos — co-localização e o custo da hidratação

**Promessa observável:** `#[server]` gera um endpoint HTTP POST com argumentos URL-encoded e retorno JSON, e substitui o corpo por um stub fetch no browser; a função pode ser chamada dos dois lados (`https://book.leptos.dev/server/25_server_functions.html:3`). O próprio livro avisa: "server functions are not magic; they're syntax sugar for defining a public API" (`https://book.leptos.dev/server/25_server_functions.html:49`).

### Mecanismos observáveis

1. **Co-localização por feature.** O exemplo coloca `add_todo` e `BusyButton` no mesmo `todo.rs`, em vez de separar "frontend", "backend" e contrato (`https://book.leptos.dev/server/25_server_functions.html:14-30`). O custo evitado é o terceiro artefato: a API contract.
2. **Grafo reativo, não VDOM.** Signals → memos → effects; efeitos são folhas e o sistema existe para executá-las o mínimo (`https://raw.githubusercontent.com/leptos-rs/book/main/src/appendix_reactive_graph.md:1-100`).
3. **SSR/hidratação.** `<Routes/>` é o mesmo nos dois lados; a navegação subsequente vira SPA sem round-trip (`https://raw.githubusercontent.com/leptos-rs/book/main/src/ssr/22_life_cycle.md:14-36`). Bugs de hidratação ocorrem quando o HTML gerado diverge do esperado pelo WASM (`https://raw.githubusercontent.com/leptos-rs/book/main/src/ssr/24_hydration_bugs.md:35-90`).
4. **Cinco modos de streaming.** sync, async, in-order, out-of-order com `<template>` + script e partially-blocked com `Resource::new_blocking`, que funciona sem JS (`https://raw.githubusercontent.com/leptos-rs/book/main/src/ssr/23_ssr_modes.md:1-130`). O modo mais restritivo vence em rotas aninhadas (`:95-110`).
5. **Extractors.** `leptos_axum::extract` e `leptos_actix::extract` trazem Query, Method, ConnectionInfo, headers, cookies e pool para dentro da server function (`https://book.leptos.dev/server/26_extractors.html:15-120`).
6. **Forms degrade-first.** `<Form method=GET>` mantém estado na URL; `<ActionForm>` casa nomes de campos com argumentos e degrada para POST HTML sem WASM (`https://book.leptos.dev/router/20_form.html:1-60`, `https://book.leptos.dev/progressive_enhancement/action_form.html:1-45`).
7. **Islands.** Invertem o default para HTML + `#[island]` opt-in; o guia reporta redução de WASM de 274 kB para 24 kB no exemplo (`https://book.leptos.dev/islands.html:1-130`) — número do guia, não medido aqui.
8. **Quirks reais.** `serde_qs` não lida bem com opcionais e enums tuple; `isize/usize` quebram entre WASM 32-bit e servidor 64-bit (`https://book.leptos.dev/server/25_server_functions.html:95-130`).

### Trecho verbatim

`https://raw.githubusercontent.com/leptos-rs/book/main/src/server/25_server_functions.md:19-31`

```rust
#[server]
pub async fn add_todo(title: String) -> Result<(), ServerFnError> {
    let mut conn = db().await?;

    match sqlx::query("INSERT INTO todos (title, completed) VALUES ($1, false)")
        .bind(title)
        .execute(&mut conn)
        .await
    {
        Ok(_row) => Ok(()),
        Err(e) => Err(ServerFnError::ServerError(e.to_string())),
    }
}
```

### Vereditos

| Mecanismo | Veredito | Razão |
|---|---|---|
| Co-localização de código de dados e de UI por feature | **incorpora** | Reduz descoberta; casa com "um caso de uso por arquivo, teste colocalizado" |
| `server fn` como endpoint explícito e tipado | **condiciona** | O conceito entra como operação registrada; a macro que esconde a API pública sai |
| Formulário que degrada para POST HTML | **incorpora** | Default sem JS do html-auy exige exatamente isso |
| `Resource`/`Suspense` com fallback bloqueante no `<head>` | **condiciona** | Útil como "esqueleto + fragmento diferido"; requer decisão sobre `Partial` do html-auy |
| `#[island]`, `hydrate_islands()`, `<Routes/>` no cliente | **rejeita** | Exige WASM e hidratação pontual, proibido pelo contrato do html-auy |
| `<ActionForm>` com estado reativo | **rejeita** | Acopla a operação a `Action`/signals, criando dois meios de verdade |
| `serde_qs` como contrato de fio | **rejeita** | Quirks documentados; o envelope estruturado da tese é a fronteira |

### Lacunas

`docs.rs/leptos` e `leptos.dev` não verificados nesta leitura. Não li implementação de `leptos_axum`/`leptos_actix`. Números de WASM/TTFB são do guia. Compatibilidade de fragmentos diferidos com html-auy depende de decisão futura.

## 4. Laravel Rust — o extremo "batteries included"

**Promessa:** "Routing, typed models, queues, durable workflows, auth, and Inertia, all designed to work as one cohesive framework" (`https://laravel.com/rust:21`). Estado: beta 0.x (`https://laravel.com/blog/introducing-laravel-for-rust:29`), crate único `laravel` com módulos `auth`, `queue`, `workflow`, `console` etc. (`https://docs.rs/laravel-rust/latest/laravel/:73,78`).

### Mecanismos observáveis

1. **Validação e autorização no input.** `#[laravel::input(fills = Post)]` com `#[validate(...)]`; o handler só roda depois da validação; campos não declarados são ignorados, fechando mass-assignment (`docs/ref/samples/laravel-validation.md:74-88`). Todo tipo validado precisa dizer quem pode submeter: `anyone`, `authenticated` ou `authorize`; sem isso não compila (`docs/ref/samples/laravel-validation.md:86`).
2. **Roteamento com binding de modelo.** Handlers async recebem extractors; um argumento `User` faz model binding com 404 automático; grupos `web`/`api` aplicam sessão+CSRF ou prefixo (`https://raw.githubusercontent.com/laravel/rust-framework/0.x/docs/routing.md:33,43,53,68`).
3. **Models tipados em compile time.** `#[model]` mapeia struct para tabela; colunas com `eq/ne/lt/gt`, combináveis por `& | !`; erro de tipo falha o build (`https://raw.githubusercontent.com/laravel/rust-framework/0.x/docs/models.md:49,92,101,498`).
4. **Migrations e filas.** Arquivos Rust compilados no binário, tabela de controle, schema para Postgres/MySQL/SQLite, forward-only (`https://raw.githubusercontent.com/laravel/rust-framework/0.x/docs/migrations.md:27,45,90,95`). `Queueable` + `#[job(tries = 3)]` com chips de retry e batches (`https://raw.githubusercontent.com/laravel/rust-framework/0.x/docs/queues.md:62,323,589`).
5. **Workflows duráveis.** `run.step`/`run.sleep`, cada avanço é um job com checkpoints persistidos; sleep não segura worker (`https://raw.githubusercontent.com/laravel/rust-framework/0.x/docs/workflows.md:39,71,73`).
6. **Inertia e broadcasting.** `inertia::render` passa props a React/Vue/Svelte sem API JSON; `defer` e live props (`https://raw.githubusercontent.com/laravel/rust-framework/0.x/docs/inertia.md:39,72,241,951`). `#[event(broadcast(private = "..."))]` com autorização em `channels.rs` (`https://raw.githubusercontent.com/laravel/rust-framework/0.x/docs/broadcasting.md:75,135,194`).
7. **CLI e config.** Binário sem args serve HTTP; `laravel serve`, `route:list`, `#[command]` descoberto automaticamente (`https://raw.githubusercontent.com/laravel/rust-framework/0.x/docs/console.md:29,33-36,46,80`). `#[config::section]` valida `.env` no boot e lista erros (`https://raw.githubusercontent.com/laravel/rust-framework/0.x/docs/configuration.md:19,74,120-126`).
8. **Agent-first.** Cada app novo vem com `AGENTS.md`, skills e a documentação exata da versão do `Cargo.lock` dentro do crate (`https://laravel.com/rust:53`).

### Trecho verbatim

`https://raw.githubusercontent.com/laravel/rust-framework/0.x/docs/validation.md:74-81`

```rust
#[laravel::input(fills = Post)]
#[validate(anyone)]
pub struct StorePost {
    #[validate(required, max_length(255), unique(Post::title))]
    title: String,
    #[validate(required)]
    body: String,
}
```

### Vereditos

| Mecanismo | Veredito | Razão |
|---|---|---|
| Input tipado com validação e autorização antes do handler | **incorpora** | É o "adaptador valida" da tese, com erro estruturado; exige `lang` no erro |
| Campo não declarado é ignorado | **incorpora** | Fecha mass-assignment sem config |
| Binding de modelo na assinatura do handler | **condiciona** | Prático, mas o framework não pode possuir o ORM; entrada vem por contrato do módulo dono |
| `route:list` e config validada no boot | **incorpora** | Comando determinístico e falha antes do erro |
| AGENTS.md e docs versionadas no crate | **incorpora** | Casa com `ctx` orçado e token canônico; sem duplicar contrato |
| ORM, filas, workflows, mail, broadcasting no mesmo crate | **rejeita** | Aumenta superfície e obriga o consumidor a aprender infraestrutura antes da regra de negócio |
| Inertia/SPA com bundle Node | **rejeita** | Conflita com HTML como artefato e com zero JS por default |
| Benchmarks internos como promessa | **rejeita** | `não verificado` independentemente; a tese exige medição real e runner declarado |

### Lacunas

Não li implementação dos fontes além de docs e README. Números de performance são de benchmark interno/página de marketing. Compatibilidade com html-auy/css-auy não foi verificada: Laravel Rust usa Inertia/SPA ou views MiniJinja. Assinaturas completas além dos trechos lidos ficam `não verificado`. Branch `0.x` é beta.

## 5. Matriz: quem resolve o quê

| Trabalho do desenvolvedor | Hono | Topcoat | Leptos | Laravel Rust |
|---|---|---|---|---|
| Dizer "esta URL chama esta operação" | `app.get/post`, `app.route` | `module_router!`, `#[page]` | `<Routes/>`, `path!` | `route.get`, binding de modelo |
| Receber entrada validada sem boilerplate | `defineHandler` + Standard Schema | `#[query_params]`, `Form`, `BodyLimit` | extractors + argumentos de `#[server]` | `#[laravel::input]`, `Valid<T>` |
| Saber quem é o usuário nesta request | `c.set/c.get`, middleware ao lado | `require_auth(cx)`, `#[memoize]` | extractor de sessão na server fn | guard de sessão + provider `Users<User>` |
| Gerar link interno sem string solta | parâmetros inferidos em `app.route` | `href!(handler, param: value)` | `<A>` do router | URL gerada por handler |
| Renderizar documento | `c.html`/JSX no servidor | `view!` + `#[component]` | `view!` + hidratação | Inertia ou views Jinja |
| Interagir sem recarregar | middleware/JS do consumidor | `$(...)`, `#[shard]`, `#[procedure]` | signals, `<ActionForm>` | live props + Reverb |
| Tratar erro pré-handler | `400` do validador, `app.onError` | `ok_or_not_found`, error boundary | `ServerFnError`, `FromServerFnError` | erros estruturados da validação |
| Provar sem subir servidor | `app.request()` | `Cx::new()` e testes de view | testes do livro, SSR/hydrate | `#[laravel::test]` paralelo |
| Caminho de ouro para projeto novo | `npm create hono` + AGENTS.md | `topcoat new --recommended` + `dev` | `cargo-leptos` | `laravel new --rust` + skills |

Leitura da matriz para `auy`: as quatro resolvem o mesmo trabalho com superfícies muito diferentes. Hono ganha em ergonomia imediata e contrato pequeno; Topcoat ganha em convenção e contexto por tipo; Leptos ganha em co-localização; Laravel Rust ganha em completude. `auy` deve pegar **a ergonomia do Hono, a convenção do Topcoat e a co-localização do Leptos**, e rejeitar a completude do Laravel Rust — porque a tese mede custo de contexto por decisão correta, não quantidade de recursos incluídos.

## 6. Lacunas gerais

1. Nenhuma das quatro referências foi lida em código-fonte integral; assinaturas além dos trechos citados são `não verificado`.
2. Numerações de `hono.dev`, `book.leptos.dev`, `laravel.com` e `docs.rs` vêm de markdown negociado e podem mudar; apenas os samples têm hash fixado.
3. Não foram reproduzidos benchmarks, tamanhos de bundle,WASM ou medições de TTFB.
4. Não foi medido o custo real de inferência de tipos (RPC do Hono, `href!` do Topcoat, extractors do Leptos) em projeto grande com agentes em contexto limpo.
5. A tradução "mecanismo da referência → API do `auy`" é proposta de arquitetura, não feature existente em nenhum dos quatro sistemas.
