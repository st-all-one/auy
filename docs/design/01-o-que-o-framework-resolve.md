# auy — o que o framework precisa resolver pelo desenvolvedor

> **Estado:** aprofundamento da fase de desenho; complementa [`00-rascunho-de-decisoes.md`](00-rascunho-de-decisoes.md).
> **Referências:** dossiê auditável em [`../ref/00-quatro-referencias.md`](../ref/00-quatro-referencias.md) e núcleo mínimo em [`../ref/91-nucleo-minimo.md`](../ref/91-nucleo-minimo.md).
> **Premissa:** a tese AIOA é a norma; Hono é a medida de ergonomia, Topcoat a de convenção, Leptos a de co-localização, Laravel Rust a medida do que **não** incluir.

## 0. Veredito

O desenvolvedor deve precisar escrever **cinco coisas**: um caso de uso, um contrato de entrada, uma `View` com `html!`, uma folha com `css-auy` e uma prova. Tudo o mais — transporte, rota, contexto, sessão, CSRF, validação no limite, assets, ETag, golden, gates — é infraestrutura resolvida por `auy`.

A ergonomia alvo, na forma do Hono, é: **uma operação, um contexto, um documento, um comando de prova**. O hello world do Hono são três linhas (`https://hono.dev/docs:5-9`); o de `auy` deve ser igualmente curto, mas com a diferença decisiva de que a operação já é um token canônico, o contexto já é determinístico e a resposta já é um artefato verificável.

Isto não é "copiar o Hono". É pegar a **ergonomia** dele e recusar a frase "write your app as you like" (`docs/ref/samples/hono-best-practices.md:3`), porque a tese transforma a próxima ação correta em caminho único (`../AIOA-thesis/tese/01-tese.md:27`).

## 1. Os doze trabalhos do desenvolvedor

| # | Trabalho | O que ele quer escrever | O que não quer decidir | Referência | Decisão `auy` |
|---|---|---|---|---|---|
| 1 | Criar projeto | um módulo com dono e contrato | framework, runtime, template root | `topcoat new --recommended` (`docs/ref/samples/topcoat-llms.txt:9`) | scaffold gerado, sem trueza duplicada |
| 2 | Declarar rota | `operation` + verbo | path solto, regex, ordem de registro | `app.route` (`docs/ref/00-quatro-referencias.md:20`) | rota é projeção da operação (§4) |
| 3 | Receber entrada | struct tipada da operação | parse manual, validação repetida | `defineHandler` (`docs/ref/samples/hono-best-practices.md:8`) | `Input` validado no adaptador (§5) |
| 4 | Saber quem é o usuário | `current_user(ctx)` no ponto de uso | guard global opaco | `require_auth(cx)` (`docs/ref/00-quatro-referencias.md:93`) | política declarada por operação (§3) |
| 5 | Carregar dados | caso de uso com portas | ORM, SQL, relógio, id | `db()` em `#[server]` (`docs/ref/samples/leptos-server-functions.md:21`) | portas injetadas no root (§6) |
| 6 | Mutar estado | verbo de domínio com efeito declarado | transação escondida, efeito automático | `run.step` (`docs/ref/00-quatro-referencias.md:159`) | `dry-run` + confirmação (§6) |
| 7 | Gerar link interno | nome da operação + parâmetros | URL string, segmento trocado | `href!` (`docs/ref/00-quatro-referencias.md:120`) | construtor tipado do registro (§4) |
| 8 | Renderizar documento | `View` com `html!` | VDOM, hidratação, JSX, `raw` | Leptos e Hono rejeitados (§7) | `Page`/`Markup` como artefato |
| 9 | Estilizar | `StyleSheet` + tokens | cascata imprevisível, `!important` | `css-auy` (`../css-auy/AGENTS.md:57-85`) | `Composition`, `a11y` por último |
| 10 | Tratar erro | `{code, message, reproduce}` | try/catch, prosa, segredo no hint | `app.onError` (`docs/ref/00-quatro-referencias.md:24`) | envelope único (§2.6) |
| 11 | Testar | nome de comportamento + golden | subir servidor, suíte longa | `app.request()` (`docs/ref/00-quatro-referencias.md:24`) | `auy test` + `auy verify` (§8) |
| 12 | Operar e medir | `auy verify`, `auy measure` | painel cego, log sem idioma | `laravel route:list` (`docs/ref/00-quatro-referencias.md:163`) | comando único e telemetria sem PII (§8) |

A tese cobra que cada linha responda também "quem fica de fora?" (`../AIOA-thesis/tese/06-universalidade.md:5-16`). Na prática: rota que só existe no ponteiro exclui teclado e voz; validação que bloqueia colagem exclui quem usa gerenciador de senhas; erro sem `lang` exclui quem lê em outro idioma. A resposta muda o contrato, não um relatório.

## 2. A ergonomia em detalhe — o que copiar do Hono

### 2.1 Contexto por requisição, imutável no root

Hono instancia um `Context` por requisição e o mantém até a resposta (`docs/ref/samples/hono-context.md:3`); `c.set/c.get` transporta valores com vida limitada àquela request (`docs/ref/samples/hono-context.md:182-184`). É a melhor ideia do Hono para `auy` — com uma correção exigida pela tese: o objeto é **imutável** e resolvido no composition root antes da primeira pintura (`../AIOA-thesis/tese/03-modelo-de-modulo.md:120-123`).

Decisão: `RequestContext { lang, dir, motion, contrast, scale, input_media, session }` é dado determinístico. Nenhum handler escreve nele. `c.set` do Hono vira derivado explícito no root, não mutação no meio do caminho. Isto fecha a lacuna que o próprio Hono deixa: `Variables` sem generics perdem tipo e `c.var` não é autoridade (`docs/ref/00-quatro-referencias.md:22`).

### 2.2 Roteamento como chamada tipada

`app.get('/hello', ...)` e `app.route('/book', book)` são a superfície inteira do Hono (`docs/ref/00-quatro-referencias.md:18`). O equivalente em `auy` não é reimplementar `app.get`: é fazer com que a operação já carregue seu nome canônico e seu verbo. O desenvolvedor não escreve a URL; ele registra a operação e o adaptador projeta a rota. O custo evitado é o par de decisões "qual path?" e "qual verbo?" que hoje consome uma volta do agente.

### 2.3 Validação antes do caso de uso

Hono recomenda `defineHandler()` com Standard Schema e rejeita com `400` antes do handler (`docs/ref/samples/hono-best-practices.md:8`). Laravel Rust vai além: o tipo de input precisa declarar `anyone`, `authenticated` ou `authorize`, e sem isso não compila (`docs/ref/samples/laravel-validation.md:86`). Topcoat limita o corpo a 2 MiB por padrão (`docs/ref/00-quatro-referencias.md:96`).

Decisão: **um `Input` por operação**, validado no adaptador, com autorização declarada no mesmo tipo. Campos não declarados são ignorados, fechando mass-assignment. O caso de uso recebe o tipo já válido e nunca vê `Request`. O erro é o envelope da tese, não `400` solto.

### 2.4 Middleware ao lado do handler

A boa prática do Hono coloca o middleware de autenticação antes do handler dentro de `defineHandler()` (`docs/ref/00-quatro-referencias.md:20`). Isso evita o "middleware global que ninguém sabe por que roda". Em `auy`, a política entra na declaração da operação — o mesmo lugar onde o desenvolvedornomeia a entrada e a prova. Ordem global existe apenas no adaptador para concerns de transporte (timeout, compressão, headers), nunca para autoridade.

### 2.5 Links tipados e navegação

Topcoat tem `href!(handler, param: value)` (`docs/ref/00-quatro-referencias.md:120`); Laravel Rust gera a URL do handler com checagem em compile time (`docs/ref/00-quatro-referencias.md:156`); html-auy já valida rotas internas com `Href`/`LUrl` (`../html-auy/SKILL.md:172-189`). Decisão: um construtor de links derivado de `operations`, que devolve os tipos do html-auy. Nenhuma string de URL no código de UI. Isto elimina a classe de bug "renomeei a rota e o link ficou quebrado" sem scanner de arquivos.

### 2.6 Erro que já é o próximo comando

Hono tem `app.onError()` e `app.request()` (`docs/ref/00-quatro-referencias.md:24`), mas o erro é prosa. A tese exige `{code, message, reproduce, hint?, retryable?}` com `stdout` = dado e `stderr` = log (`../AIOA-thesis/SKILL.md:137-154`). Decisão: o adaptador mapeia o envelope para status HTTP sem criar segundo schema. `reproduce` contém um comando `auy run op=<id>` que existe. Redação acontece antes da projeção; a dica nunca repete segredo.

### 2.7 Teste sem subir servidor

`app.request(path, options)` do Hono e `Cx::new()` do Topcoat mostram que teste de borda não precisa de servidor (`docs/ref/00-quatro-referencias.md:24,108`). Laravel Rust vai mais longe com `#[laravel::test]` paralelo e app isolada (`docs/ref/00-quatro-referencias.md:163`). Decisão: `auy test module=X` roda o caso de uso com portas fakes e o adaptador com request sintética; `auy verify module=X` é o único sinal de pronto. Nenhum teste substitui `axe`/`sniff`/AT no navegador.

## 3. Autenticação e autorização — o aprofundamento

Esta é a área onde as quatro referências mais divergem e onde a tese é mais rigorosa.

| Referência | Mecanismo | Risco sob a tese |
|---|---|---|
| Hono | middleware `c.set('user', ...)` com `Variables` tipadas (`docs/ref/00-quatro-referencias.md:22`) | `c.var` é um saco mutável; confundir presença de valor com autoridade |
| Topcoat | `require_auth(cx)` chamado onde precisar, `#[memoize]` para deduplicar, token em hash no banco e cookie `__Host-` (`docs/ref/00-quatro-referencias.md:93,108`) | shards e procedures bypassam guards de página e exigem autorização própria (`docs/ref/samples/topcoat-llms.txt:88-92`) |
| Leptos | extractor de sessão dentro da server function (`docs/ref/00-quatro-referencias.md:139`) | `#[server]` é endpoint público: "not magic; syntax sugar for defining a public API" (`docs/ref/00-quatro-referencias.md:134`) |
| Laravel Rust | guard de sessão, provider `Users<User>` e `#[validate(authenticated)]` no input (`docs/ref/00-quatro-referencias.md:162`) | auth vira infraestrutura que o consumidor precisa conhecer antes da regra de negócio |

**Decisões `auy` para autenticação:**

1. **Autoridade não é contexto.** `RequestContext` carrega a identidade autenticada como dado; a decisão de autorizar mora na política declarada da operação e é executada no adaptador (`../AIOA-thesis/tese/00-resumo-executivo.md:40-50`). Contrato nomeia, adaptador valida, destino autoriza por requisição.
2. **Todo endpoint é público até prova em contrário.** A lição do Leptos vale aqui: uma operação registrada é chamável; não existe "rota interna confiável". Toda operação consequente passa por política, inclusive respostas parciais e chamadas de CLI/job.
3. **Helper no ponto de uso, não guard global.** `current_user(ctx)?` é chamado por quem precisa, com resolução determinística e memoizada por request apenas se houver medição de repetição. Isto copia Topcoat sem importar o runtime dele.
4. **Token em hash e cookie fechado.** `__Host-`/Secure/HttpOnly/SameSite, hash no store, `rotate` revoga o anterior; nenhum token cru em golden, `ctx`, log ou erro (`docs/ref/00-quatro-referencias.md:108`).
5. **Autenticação utilizável é contrato semântico.** paste e autofill permitidos, ≥64 caracteres, ≥10 tentativas, pelo menos dois meios, sem KBA, biometria única ou SMS único; estados `locked`, `expiring`, `expired`, `recovery-available`, `logged-out` viajam no `SemanticNode` com `lang` e próxima ação (`../AIOA-thesis/SKILL.md:190-200`, `../AIOA-thesis/tese/06-universalidade.md:111-117`).
6. **Efeito consequente não é efeito de login.** Publicar, cobrar, apagar, alterar permissão e deploy exigem `dry-run` com diff nomeado e confirmação (`../AIOA-thesis/AGENTS.md:28-44`). O framework não fornece uma tela de login pronta: fornece operações, estados e portas; o fluxo de UI é do consumidor.

A pergunta de exclusão desta camada é concreta: quem fica de fora se o único meio for SMS, se a senha não puder ser colada, se o erro não disser tentativas restantes ou se a sessão expirar sem saída nomeada? Se a resposta não alterou `SemanticNode` e `operations`, ainda não virou arquitetura.

## 4. Roteamento — o aprofundamento

| Decisão | Opções | Recomendação | Justificativa das referências |
|---|---|---|---|
| ROUTE-1: fonte da rota | arquivo de rotas · atributo na função · tabela `operations` | tabela `operations`; rota é projeção | Topcoat deriva URL da árvore de módulos sem scanner (`docs/ref/samples/topcoat-llms.txt:38-41`); Hono monta por recurso (`docs/ref/00-quatro-referencias.md:18`) |
| ROUTE-2: parâmetros | `&str` · tipo validado no limite · enum aberto | tipo validado no adaptador, antes do caso de uso | Hono infere `:id` como tipo literal (`docs/ref/00-quatro-referencias.md:18`); Topcoat `path_param!` com parsing (`docs/ref/samples/topcoat-llms.txt:43`) |
| ROUTE-3: ligação interna | string · construtor tipado | construtor tipado derivado da operação, devolvendo `Href`/`LUrl` | `href!` do Topcoat (`docs/ref/00-quatro-referencias.md:120`) + tipos do html-auy |
| ROUTE-4: colisão e não casado | fallback silencioso · 404/405 com opções | falha alto; `unmatched.operation` com lista de operações | Topcoat panica em duplicidade (`docs/ref/samples/topcoat-llms.txt:46`); Hono pode 404 silencioso se agrupado errado (`docs/ref/00-quatro-referencias.md:18`) |
| ROUTE-5: GET/POST | tudo POST · leitura GET, comando POST com CSRF | leitura GET, comando POST, 303 após sucesso | Topcoat faz POST/Redirect/GET com `see_other` (`docs/ref/samples/topcoat-llms.txt:47`); Leptos degrada `<Form>` para POST sem WASM (`docs/ref/00-quatro-referencias.md:139`) |
| ROUTE-6: cabeçalhos e cache | ad hoc · canônicos | `ETag` = sha256 dos bytes, `Vary` por idioma/preferências, `HEAD` derivado de `GET` | Hono trata HEAD no dispatch antes do match (`docs/ref/00-quatro-referencias.md:31`) |
| ROUTE-7: resposta parcial | motor próprio · tipos do html-auy | `Partial`/`Swap`/`RequestClass::vary`; nenhum script próprio | html-auy já modela (`../html-auy/crates/html-auy/src/response.rs:119-185`); Topcoat `#[shard]` exige autorização própria (`docs/ref/samples/topcoat-llms.txt:88-92`) |

Roteamento, aqui, não é "qual controller chamar": é **como o token canônico atravessa URL, operação, teste, golden e rótulo sem mudar de nome**. É o princípio do nome canônico aplicado à borda HTTP (`../AIOA-thesis/tese/02-principios.md:7-22`).

## 5. Input, validação e formulários

Hono valida antes do handler e devolve os valores já tipados como segundo argumento (`docs/ref/samples/hono-best-practices.md:8`). Laravel Rust declara autorização junto do input e ignora campos não declarados (`docs/ref/samples/laravel-validation.md:74-88`). Topcoat limita o corpo e usa `#[query_params]` com erro configurável (`docs/ref/samples/topcoat-llms.txt:46`). html-auy já emite `Field`, `FieldState`, `aria-describedby`, `aria-invalid` e CSRF no tipo do método (`../html-auy/SKILL.md:211-245`).

Decisões:

1. **Um `Input` por operação**, no papel de contrato, com regras e autorização declaradas. Nenhum `Request` cru entra no caso de uso.
2. **Validação no adaptador**, antes de qualquer efeito. Erro inválido devolve `422` com envelope e `FieldState`; conflito devolve `409`; não encontrado `404`. A tabela de status é fechada e versionada.
3. **CSRF por requisição** via porta `Csrf`; `Form::open` exige `CsrfToken` no tipo (`../html-auy/SKILL.md:222-235`). Replay não reutiliza token.
4. **PRG**: após mutação válida, `303` para a leitura; o golden compara a árvore semântica, não o DOM.
5. **Sem mass-assignment**: campo não declarado é descartado no limite, como no Laravel Rust (`docs/ref/samples/laravel-validation.md:88`).
6. **Sem segundo schema de erro**: o mesmo envelope serve CLI, HTTP e formulário; no formulário ele vira `SemanticNode` com `lang`, texto e foco no primeiro campo inválido.

A pergunta de exclusão: um campo que aceita apenas teclado físico, uma validação que bloqueia colagem, um erro que só aparece em cor — cada um exclui alguém. A resposta muda `FieldState` e o contrato de erro, não um checklist final.

## 6. Dados e efeitos

Leptos resolve a co-localização: dados e UI do mesmo feature ficam juntos (`docs/ref/samples/leptos-server-functions.md:17-31`). Topcoat resolve a repetição com `#[memoize]` por request (`docs/ref/samples/topcoat-llms.txt:83`). Laravel Rust resolve com ORM tipado e colunas checadas em compile time (`docs/ref/00-quatro-referencias.md:156`). A tese resolve de outro modo: **o caso de uso recebe portas injetadas; persistência é adaptador interno do papel mundo; tabela tem dono; `now()` e `rand()` não aparecem no caso de uso** (`../AIOA-thesis/tese/03-modelo-de-modulo.md:70-100`).

Decisão `auy`:

- co-localização sim — contrato, verbo e teste na mesma unidade de mudança;
- ORM no núcleo não — o consumidor escolhe o driver; a transação por requisição é uma porta no root, com `seam` se houver troca real;
- memoização por request só com gatilho medido de chamada repetida, e nunca como esconderijo de estado de domínio;
- eventos declarados com `listeners`/`order`, `event_id = trace.signature`, reemissão sem segundo efeito (`docs/ref/00-quatro-referencias.md:163`);
- workflows duráveis e filas são **diferidos** — o modelo de `run.step` do Laravel Rust é útil, mas entra só com evidência de escala ou de residência, por ADR (`../AIOA-thesis/tese/16-adocao-e-limites.md:31-42`).

## 7. Renderização, interação e CSS

As quatro referências convergem para uma mesma tentação — tornar a página viva — e divergem no custo:

- Hono oferece JSX no servidor, mas com `dangerouslySetInnerHTML` e URLs não validadas (`docs/ref/00-quatro-referencias.md:25`);
- Leptos hidrata a árvore inteira, com bugs documentados quando HTML e WASM divergem (`docs/ref/00-quatro-referencias.md:137`);
- Topcoat compila expressões para JS e roda shards/procedures no servidor, com Autorização explícita exigida em cada endpoint (`docs/ref/samples/topcoat-llms.txt:88-92`);
- Laravel Rust entrega Inertia/SPA com bundle Node e live props por WebSocket (`docs/ref/00-quatro-referencias.md:163`).

`auy` rejeita as quatro como default. O documento é `Page`/`Markup` do html-auy: bytes determinísticos, escape por contexto, `Field` derivando semântica, `SemanticNode` como base de `visual`, `voice` e `cli` (`../html-auy/README.md:96-107`). O CSS é `StyleSheet`/`Composition` do css-auy, com `a11y` sempre por último e sem `without_a11y()` (`../css-auy/AGENTS.md:46-55,57-85`). Interatividade sem recarregar usa `Partial`/`Swap` do html-auy; qualquer JavaScript do consumidor fica sob CSP e não é parte do contrato do framework.

Contraste composto, alvo de toque, foco não obscurecido e reflow **não** viram tipo: são `axe`, `sniff` e amostragem com tecnologia assistiva (`../AIOA-thesis/tese/06-universalidade.md:121-131`). Gate verde prova forma e conteúdo, não uso real.

## 8. CLI, integração e agent-first

Hono entrega `AGENTS.md` no scaffold (`https://hono.dev/docs:9`); Topcoat entrega `new`, `dev`, `fmt` e `l10n check` (`docs/ref/samples/topcoat-llms.txt:9,32`); Laravel Rust embarca `AGENTS.md`, skills e a doc exata da versão do `Cargo.lock` (`docs/ref/00-quatro-referencias.md:163`); Leptos coordena dois binários com `cargo-leptos` (`docs/ref/00-quatro-referencias.md:139`).

Decisão: `auy` tem **um** binário com `gen|index|ctx|test|verify|run|replay|measure`, envelope idêntico, exits congelados, conjuntos fechados e `--all` obrigatório para varredura global (`../AIOA-thesis/AGENTS.md:89-104`). O scaffold é gerado, nunca escrito à mão; a documentação de uma versão viaja com o crate, não em wiki solta. Cada gate entra com sinal, erro acionável, população beneficiada, teste de remoção e medição antes/depois (`../AIOA-thesis/tese/02-principios.md:35-52`).

Caminho de ouro para o desenvolvedor, em seis comandos:

```text
auy ctx module=<id> --brief        # entrada, operação, prova, dono
auy test module=<id>               # vermelho → verde
auy gen --check                    # derivados byte-idênticos
auy verify module=<id> --strict    # único sinal de pronto, duas vezes
auy run op=<id> --projection semantic
auy measure                        # execução real, runner declarado
```

## 8A. DoD de entrega — minificada, anônima, acessível, encontrável, rápida

A tese mede forma; o pacote final é a forma observável. Nenhum projeto é entregue se um destes itens faltar. Cada item tem comando, golden ou gate. Quando a capacidade não existe no vocabulário tipado dos crates, o bloqueio está em `docs/design/02-limitacoes-upstream.md` e é resolvido no crate de origem — nunca contornado aqui.

> A frente de CDN/edge — chave de cache, revalidação `304`, manifesto de assets imutáveis e regras geradas para o CDN — é detalhada em [`03-cdn-e-edge.md`](03-cdn-e-edge.md). Este documento continua definindo o que o desenvolvedor escreve; o outro define o que a infraestrutura resolve.

### 8A.1 Minificada por construção

O `html-auy` não tem opção de whitespace: a fonte é ignorada e a ordem de atributos, classes e assets é determinística (`../html-auy/docs/design/09-desempenho-e-cache.md:37-40`, `../html-auy/docs/design/13-decisoes.md:156`). O `css-auy` emite uma folha canônica sem comentários (`../css-auy/docs/design/04-determinismo.md:18,38`). O critério é `auy gen --check`: bytes idênticos e ETag estável. Rodar minifier depois do render é proibido — muda o ETag e desloca a verdade para fora do gerador.

### 8A.2 Anonimizada sem apagar semântica

Definição operacional: saem build id, hash de binário, id de sessão, nonce, `data-version`, caminho absoluto, fingerprint de framework e comentário (`../html-auy/docs/design/09-desempenho-e-cache.md:34-36`). Permanecem `id`, `for`, `aria-describedby`, `lang`, `dir` e `@id` de JSON-LD: são contrato de acessibilidade e de dado estruturado. Anonimizar não é esconder conteúdo visível nem enganar crawler — isso é cloaking. A tese trata texto como dado e efeito como declaração explícita; os dois não se confundem.

### 8A.3 Sem comentários expostos

O macro `html!` não emite comentário HTML (`../html-auy/docs/design/02-tipos-e-contextos.md:70`) e o emissor CSS não emite comentário (`../css-auy/docs/design/04-determinismo.md:18,38`). Não existe flag para ligar comentários em produção: depuração acontece no diff, ligada à ADR, não no bytes da resposta.

### 8A.4 Sempre acessível

`SemanticNode` é a única fonte de significado; `Alt`, `FieldState`, `role="alert"`, `lang` e `dir` derivam dele (`../html-auy/docs/design/02-tipos-e-contextos.md:42,50`). Formulário inválido re-renderiza o mesmo `<form>` com `aria-invalid`/`aria-describedby` e foco no primeiro campo, nunca uma página genérica (`../html-auy/docs/design/07-js-e-assets.md:184-194`). Não há modo "normal" que desligue acessibilidade; a camada `a11y` do CSS é a última da composição.

### 8A.5 SEO profundo como projeção, não como texto solto

`ShellData` + `SemanticNode` + `JsonLd::try_graph` projetam, nesta ordem, charset, viewport, título, descrição, Open Graph, canonical, manifest, `hreflang`, hints, CSS, script de módulo com `defer` e JSON-LD (`../html-auy/docs/design/06-shell-e-tema.md:48-59`). `canonical` e `hreflang` são absolutos; sitemap e robots.txt derivam do registro de operações, não de uma lista editada à mão. Google não garante rich result e exige que o dado estruturado represente conteúdo visível e completo: nada de texto oculto, palavra-chave repetida ou marcação irrelevante. `robots` tipado depende de U4.

### 8A.6 Imagens de 360 px a 2k

O build produz derivados AVIF, WebP e JPEG em 360, 480, 720, 1080, 1440, 1920 e 2048 px, nomeados por hash. O markup usa `<picture>` com `<source type>` e `SrcSet`/`Sizes`; `Alt`, `width` e `height` são obrigatórios (`../html-auy/spec/elements.toml:547-575`). A LCP recebe `fetchpriority="high"` e `loading="eager"`; abaixo da dobra, `loading="lazy"` — nunca os dois no mesmo elemento. `content-visibility` só entra acompanhado de `contain-intrinsic-size`, para não destruir o CLS. Formato tipado depende de U3. "Mínima perda de qualidade visual" vira limiar medido (SSIM, PSNR ou VMAF) mais teto de bytes por projeto; sem limiar, fica `aberto`, não prometido.

### 8A.7 PWA e mobile

`delivery.pwa` permanece `bloqueado` enquanto U1 e U2 não entrarem no `html-auy`: não há `<install>` improvisado, script inline, nem `data-*` de contorno. Manifesto, service worker e ícones usam a projeção tipada do tema, com `/sw.js` e `/manifest.webmanifest` em URL fixa, `no-cache` + ETag e sem `skipWaiting()` no install (`../html-auy/docs/design/07-js-e-assets.md:218-242`). Instalação só por consentimento do navegador, com fallback oculto quando não suportado.

### 8A.8 Áudio, PDF, CSV, tabelas e docs

Um pipeline de build por MIME produz derivados imutáveis: áudio com `Track::captions` e transcrição, `preload="metadata"`; PDF com metadados removidos e tagging quando exigido; CSV com UTF-8 determinístico e `.br`/`.gz` pré-comprimidos; tabela como HTML semântico com `th`/`scope`; docs como páginas tipadas versionadas por hash. Nenhuma conversão acontece por requisição, e nenhum derivado entra no registro sem texto alternativo equivalente.

### 8A.9 Gates condicionais propostos

| Gate | Sinal observável | Erro quando falta | Teste de remoção |
|---|---|---|---|
| `delivery.canonical` | bytes canônicos, sem build id, sessão, nonce ou comentário, ETag estável | golden contém fingerprint ou ETag muda entre builds | remover o gate e rodar `auy gen --check` duas vezes: deve divergir |
| `delivery.discoverable` | head completo, JSON-LD representando conteúdo visível, canonical e hreflang absolutos, sitemap | meta duplicado, dado oculto ou URL relativa | remover e comparar golden com Rich Results Test |
| `delivery.perceptual` | três formatos por imagem, `Alt`, dimensões, prioridade na LCP e lazy abaixo da dobra | imagem sem `Alt` ou `srcset` sem `sizes` | remover e medir LCP e CLS no laboratório |
| `asset.pipeline` | derivados com hash, compressão no build, legendas e transcrição | conversão durante a requisição ou derivado sem texto alternativo | remover e observar a requisição converter arquivo |
| `delivery.pwa` | PWA tipada, URL fixa e instalação consentida | U1 ou U2 abertos | remover e verificar que nenhum markup cru aparece no golden |

### 8A.10 O que não é prometido

CWV de campo dependem de rede, dispositivo e interação: o laboratório usa TBT como proxy de INP e RUM é obrigatório; LCP ≤ 2,5 s, INP ≤ 200 ms e CLS ≤ 0,1 são metas medidas no p75, não selo automático. Google não garante rich result. Qualidade de imagem sem métrica não é afirmação. Conformidade regulatória, leitura por tecnologia assistiva real e resistência a ataque continuam sob responsabilidade humana, como manda a tese.

## 9. O que não copiar — e o custo evitado

| Não copiar | De quem | Custo evitado |
|---|---|---|
| `c.set/c.get` mutável como autoridade | Hono | Estado implícito e confusão entre presença e permissão |
| "Write your app as you like" | Hono | Duas formas corretas e erro por palpite |
| JSX com HTML cru | Hono | Sink cru e segunda verdade de HTML |
| `$(...)`, `signal`, `#[shard]`, `#[procedure]` | Topcoat | Runtime no browser e revalidação de input client |
| Hidratação, ilhas, `<Routes/>` no cliente | Leptos | WASM, bugs de hidratação, estado serializado |
| `#[server]` que esconde endpoint público | Leptos | API implícita sem política declarada |
| ORM, filas, workflows, mail e broadcast no núcleo | Laravel Rust | Infraestrutura que o consumidor precisa aprender antes da regra de negócio |
| Inertia/SPA com bundle Node | Laravel Rust | Quebra do HTML como artefato e do default sem JavaScript |
| `a11y.*`, `security.*` e modo paralelo | todos | Duas verdades: "normal" e "acessível" |

## 10. Próximas decisões a fechar

As decisões que ainda não podem ser fechadas por leitura estão em `docs/design/00-rascunho-de-decisoes.md` §6. As que bloqueiam esta camada:

| Decisão | Evidência que a fecha |
|---|---|
| C1 — adapter HTTP default | micro-benchmark de requisição → resposta, contagem de dependências e tempo de `verify --strict` |
| D2 — dono único do `SemanticNode` | ADR + teste de conversão entre o nó do html-auy e o do css-auy |
| G3 — implementação default de login | decisão com populações afetadas; recomendação atual é fornecer só operações e estados |
| G4 — propagação de confirmação sem segundo schema | campo `confirm` tipado na operação + golden por verbo |
| H4 — gates específicos do framework | teste de remoção para `route.contract`, `preferences.resolved`, `form.csrf`, `boundary.http` |

Nenhuma delas entra em `verify` antes do teste de remoção. O recorte mínimo já verificado está em `../ref/91-nucleo-minimo.md`: `Operation + RequestContext + Artifact + Verify`, suficiente para as vinte perguntas de suficiência sem coluna ou crate novo no `auy`; as lacunas dos crates de origem ficam em `docs/design/02-limitacoes-upstream.md`.
