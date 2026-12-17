# auy — rascunho de decisões da fase de desenho

> **Estado:** rascunho de análise. Não é contrato, não é `MODULE.md`, não autoriza implementação.
> **Filosofia:** toda a tese em `../AIOA-thesis/tese/`. `draft/` e `draft/reference/` são inspiração, nunca norma.
> **Partes integrantes:** `../html-auy` (HTML como artefato) e `../css-auy` (CSS como artefato).
> **Contrato de citação:** `caminho:linha` = trecho lido nesta fase; `não verificado` = não lido. Citações de scouts foram lidas por agente dedicado e estão marcadas como tal onde a decisão depende delas.

## 0. Veredito de partida

O recorte que satisfaz a tese e as duas bibliotecas **não é "mais um framework web"**. É um núcleo de composição AIOA: `Operation`, `RequestContext`, `Artifact`, `Verify` e um envelope de erro. Isso é o que 80% dos consumidores usam; o resto do inventário é detalhe para quem precisa. Ele não interpreta HTML, não gera CSS, não possui sessão, não escolhe ORM, não cria rota mágica e não possui protocolo agêntico.

Por que esse recorte é o mais barato e o menos invasivo:

- a tese define ótimo como **custo de contexto por decisão correta**, não tamanho de prompt, e exige que a pergunta de exclusão altere contrato e gerador (`../AIOA-thesis/tese/00-resumo-executivo.md:12-38`);
- `html-auy` é bytes determinísticos, sem I/O, sem VDOM, sem hidratação, não é framework HTTP (`../html-auy/README.md:96-107`, `../html-auy/MODULE.md:55`);
- `css-auy` é folha canônica, não abre navegador, não calcula layout, e sua integração com HTML é unidirecional (`../css-auy/README.md:20-24,44-60`);
Logo, qualquer camada `auy` que reimplemente resposta HTTP, sintaxe de HTML ou emissão de CSS cria uma **segunda verdade**. Engines alternativos, protobuf, MCP/WebMCP, CDN multi-provedor, SEO profundo e pipelines de MIME ficam no consumidor, atrás de ADR medida; o framework guarda só o caminho único.

```mermaid
flowchart LR
  U["Consumidor: regras de negócio + UI/UX"] --> K["auy: módulos, operations, root, CLI/gates"]
  K --> H["html-auy: Page / Markup / Form / SemanticNode"]
  K --> C["css-auy: StyleSheet / Composition / audit::document"]
  C -->|"feature document, unidirecional"| H
  K --> A["adaptador HTTP fechado"]
  A --> B["navegador / teclado / AT / sniff"]
```

A única seta entre os dois crates é `css-auy → html-auy`, atrás da feature `document` (`../css-auy/AGENTS.md:46-55`; fonte lida por scout em `../css-auy/docs/design/10-integracoes.md:3-8`). `auy` depende dos dois; nenhum dos dois depende de `auy`.

## 1. Filosofia aplicada e protocolo de decisão

Todo item do inventário abaixo responde três perguntas antes de virar mecanismo (`../AIOA-thesis/SKILL.md:17-25`):

1. **Custo** — reduz descoberta, decisão ou verificação? Medição antes/depois; se não muda, sai.
2. **Exclusão** — quem fica de fora, nesta camada, para esta população? A resposta muda contrato e gerador; não vira campo `a11y.*`, `universal.*` nem checklist.
3. **Autoridade** — quem pode agir, sobre qual dado, com que autoridade? Texto lido é dado; contrato nomeia, adaptador valida, destino autoriza por requisição.

Conversão obrigatória de sinal em regra: **sinal observável → gate barato → erro acionável → medição de linha de base e resultado** (`../AIOA-thesis/tese/02-principios.md:35-41`). Gate cuja remoção por um run não muda diff, erro, custo ou uso sai da matriz. A exceção são gates de produto: remover o suporte a teclado muda o produto, não apenas o custo (`../AIOA-thesis/tese/02-principios.md:24`).

Status usados no inventário:

| Status | Sentido |
|---|---|
| `derivado` | Vem diretamente da tese ou do contrato de um dos dois crates; reabrir exige ADR ligada ao diff. |
| `recomendado` | Default informado pela leitura dos contratos; ainda precisa ser registrado como decisão. |
| `aberto` | Precisa de evidência (micro-benchmark, contagem, teste com pessoas) antes de fechar. |
| `diferido` | Entra apenas quando um gatilho medido dispara; não é promessa de roadmap. |

## 2. Inspirações e referências (vereditos)

O corpus `draft/reference/` é apoio, não verdade. Os vereditos abaixo são propostas de incorporação; a norma continua em `tese/`. Citações relativas a `/home/one/projects/one/AIOA-thesis/draft/reference/` (lidas por scout).

| Inspiração | O que responde | Veredito proposto | Fonte |
|---|---|---|---|
| Regra de conversão sinal → gate → erro → medição | Evita disciplina cerimonial e gate órfão | **incorpora** como critério único de todo mecanismo do `auy` | `tradeoffs/01-matriz-de-tradeoffs.md:39-50` |
| Matriz de custos deslocados | Força a nomear quem paga a indireção | **incorpora** na tabela de decisão; **condiciona** escolhas complexas | `tradeoffs/01-matriz-de-tradeoffs.md:7-24` |
| Procedural / transaction script | Fluxo curto, baixa indireção | **condiciona** como caminho de ouro do caso de uso curto; regra repetida precisa de dono e teste | `analise-por-referencia/03-procedural-vs-tese.md:63-69,106-109` |
| Pureza funcional | Determinismo e replay | **incorpora** pureza negativa (`now`/`rand`/I/O fora do caso de uso); **rejeita** mônadas/currying por elegância | `analise-por-referencia/02-funcional-e-pureza-vs-tese.md:112-122,128-130` |
| DDD-lite (linguagem ubíqua, contexto delimitado) | Um token em contrato, rota, tabela, evento, teste | **incorpora** nome canônico e fronteira; **rejeita** agregado/repository por dogma | `architectural-styles/01-ddd.md:15-17`, `analise-por-referencia/04-ddd-vs-tese.md:31,45-48` |
| Hexagonal / portas | Núcleo acionável por HTTP, CLI, job e teste | **incorpora** com orçamento de três costuras; persistência só com `seam` e ADR | `architectural-styles/02-hexagonal.md:9-15,36-43` |
| Clean / Onion | Setas de dependência para dentro | **condiciona** como regra local de papel; **rejeita** círculos globais e IoC mágico | `architectural-styles/03-clean-e-onion.md:155-163` |
| Monólito modular / fatias verticais | Transação e deploy únicos, verificação rápida | **incorpora** como forma padrão, fiscalizada por `surface.exports`/`boundary.imports`/`boundary.data` | `analise-por-referencia/08-monolito-modular-vs-tese.md:119-124,135` |
| CQRS / Event Sourcing / EDA | Leitura separada, reatividade, replay | **rejeita** como pacote default; **condiciona** a ADR com evidência | `architectural-styles/04-cqrs-event-sourcing-event-driven.md:26-28,142-151` |
| Despacho por dado | `op.id → run/error/terminal`, eventos com `listeners/order` | **incorpora** registro de funções fechado; **rejeita** DSL aberta | `analise-por-referencia/09-sintese-de-incorporacao.md:34-40` |
| Contexto de requisição | Preferências e idioma como dados do root | **incorpora** `RequestContext` imutável e orçado, resolvido antes da pintura | `analise-por-referencia/09-sintese-de-incorporacao.md:32`; `universal-design/05-questoes-para-debate.md:37-40` |
| HTML como projeção semântica | `semantic → visual → HTML`, nativo antes de ARIA | **incorpora**; **rejeita** template que reimplementa regra ou cria saída `a11y` | `universal-design/04-integracao-na-arquitetura-ai-first.md:100-112,131-144` |
| Design universal / WCAG | Piso observável e semântica na raiz | **incorpora** semântica como condição de existência; **rejeita** `a11y.capabilities` e "modo acessível" | `universal-design/02-padroes-e-avaliacao.md:17-30,196-205` |
| Testes colocalizados + `verify` | Prova barata por módulo/verbo | **incorpora** falha agregada `{processed, failed, errors[]}`; axe/sniff são evidência, não projeção | `examples/complete-order-pipeline/README.md:74-83` |
| CLI/codegen | Um escritor para derivados | **incorpora** `gen.only_path`, `index.fresh`, golden determinístico; **rejeita** scaffold inseguro e fonte duplicada | `analise-por-referencia/09-sintese-de-incorporacao.md:29,40` |
| Envelope de erro estruturado | Um parser para todos os verbos | **incorpora** `{code,message,reproduce,hint?,retryable?}`, exits congelados, dica redigida | `seguranca/04-sintese-e-recorte.md:47` |
| Segurança por construção | Texto é dado, efeito é allowlist, proveniência é hash | **incorpora** invariante transversal e `secrets.absent`; **rejeita** `security.*` e ferramenta aberta | `seguranca/README.md:9-14`; `seguranca/04-sintese-e-recorte.md:18-24` |

O que a tese já decidiu e nenhuma referência pode reabrir sem ADR: monólito modular como linha de base (`../AIOA-thesis/tese/03-modelo-de-modulo.md:127-138`), `semantic` como projeção-base (`../AIOA-thesis/tese/06-universalidade.md:66-87`), e os 14 gates de base em ordem fixa (`../AIOA-thesis/AGENTS.md:107-129`).

## 3. Mapa de donos

| Responsabilidade | Consumidor | `auy` | `html-auy` | `css-auy` | Navegador / AT |
|---|---|---|---|---|---|
| Regras de negócio e invariantes | **dono** | só declara e verifica | — | — | — |
| Módulo, `MODULE.md`, token, dono | **dono** | índice e gates | — | — | — |
| Portas e composition root | define portas; root da app | root do framework | — | — | — |
| Transporte HTTP, status, headers, cookies | escolhe adaptador | adaptador fechado | não faz I/O | não faz I/O | — |
| Roteamento | declara operações | projeta rota da operação | valida `LUrl` interno | — | — |
| Sessão, autenticação, autorização | dono do fluxo | porta `Session`/`Csrf` + validação por requisição | emite CSRF no tipo | — | — |
| `SemanticNode` e projeções | produz o nó | reusa e exige | **dono do nó canonical** | nó próprio para CSS, convertido | — |
| HTML do documento | escreve `View`/`Msg` | compõe `Page` | **dono de bytes/escape** | nunca reexportado aqui | — |
| CSS da folha | escreve `StyleSheet`/tokens | compõe e audita | não conhece CSS | **dono da folha** | — |
| Assets, ETag, CSP, cache | configura build | serve em ordem canônica | coleta `Assets` | emite bytes canônicos | — |
| Contraste composto, alvo, foco, reflow | dono do gate | fornece comando e golden | não promete | não promete | **mede** (`axe`/`sniff`/AT) |
| CLI e `verify` | executa | **dono do caminho único** | tem seu `repo` | tem seu `run.sh` | — |
| Medição e evidência humana | amostragem com pessoas | instrumenta e publica | instrumenta | instrumenta | participação real |

## 4. Inventário de decisões

### A. Identidade e forma do projeto

| ID | Pergunta | Opções consideradas | Recomendação | Status / gatilho |
|---|---|---|---|---|
| A1 | O que `auy` é, exatamente? | (a) um crate que reexporta tudo; (b) fachada sobre `auy-core` + `auy-http`; (c) macro-framework | (b), mas começando como **workspace de um único crate**; separar só quando houver dono ou versionamento independente medido | `recomendado`; separar exige ADR (`../AIOA-thesis/tese/16-adocao-e-limites.md:64-76`) |
| A2 | Como html-auy e css-auy são "partes integrantes"? | (a) fork; (b) cópia de código; (c) dependências versionadas com reexport explícito | (c): reexportar `prelude` e os tipos de folha sob features, sem redefinir tipo, sem fork, com pin de versão e CI de skew | `recomendado` |
| A3 | Licença do `auy` | MIT OR Apache-2.0 · Apache-2.0 · MIT | MIT OR Apache-2.0, por paridade com `../html-auy/README.md:175-179`; registrar em decisão a paridade pendente do css-auy (`../css-auy/README.md:119-121`) | `aberto` (depende de decisão alheia) |
| A4 | Toolchain | edition 2024 / MSRV 1.92 / toolchain pinada | igualar aos dois crates; não subir MSRV sem necessidade medida | `derivado` (`../html-auy/AGENTS.md:142`, `../css-auy/README.md:115-119`) |
| A5 | Superfície pública | `pub` livre · `prelude` fechado + contrato declarado | `prelude` fechado; `pub` fora do contrato falha `surface.exports` | `derivado` (`../AIOA-thesis/tese/03-modelo-de-modulo.md:70-80`) |
| A6 | Versionamento | 0.x com minor para breaking · 1.x estável | 0.x; contrato de html-auy/css-auy fixado por intervalo compatível; mudança de contrato publicada por diff | `recomendado` |
| A7 | Configuração global | `auy.toml` como verdade · manifesto por módulo + valores injetados | manifesto por módulo é a única verdade; config de deploy fica no adaptador, nunca no caso de uso | `derivado` (`../AIOA-thesis/tese/03-modelo-de-modulo.md:100`) |

### B. Unidade de aplicação e domínio

| ID | Pergunta | Opções consideradas | Recomendação | Status / gatilho |
|---|---|---|---|---|
| B1 | Unidade de trabalho do consumidor | feature por pasta · módulo AIOA com dono/token/fronteira | módulo AIOA; um dono, um token, uma fronteira; crossing só por contrato publicado | `derivado` (`../AIOA-thesis/tese/03-modelo-de-modulo.md:3-14`) |
| B2 | Como papéis aparecem em Rust | `api/use-cases/adapters/tests` por dogma · arquivos na raiz do módulo | `MODULE.md` + `contract.rs` + `<verbo>.rs` com `#[cfg(test)]` colocalizado + `world.rs` só com I/O; pastas só com gatilho medido | `recomendado`; `tests/` abre por volume, não por estilo (`../AIOA-thesis/tese/03-modelo-de-modulo.md:59-68`) |
| B3 | Caso de uso puro | traits injetados · service locator · construtor direto | traits injetadas no root; proibidos `new`/`resolve`/`SystemTime`/`rand`/SQL no caso de uso | `derivado`; como fiscalizar em Rust (lint customizado vs. AST no `verify`) é `aberto` |
| B4 | Relógio e id | diretos · portas da plataforma | portas `Clock`/`IdGen`; implementações reais só no root; determinísticos em teste | `derivado` (`../AIOA-thesis/tese/03-modelo-de-modulo.md:92-100`) |
| B5 | Persistência | ORM no core · adaptador interno do papel mundo | core sem ORM; adaptador de transação por requisição no `auy-http`; tabelas e dono no manifesto; leitura entre módulos por contrato/view | `recomendado` + `derivado` (`../AIOA-thesis/tese/03-modelo-de-modulo.md:102-118`); driver SQL é `aberto` |
| B6 | Eventos entre módulos | diretos em memória · broadcast livre · eventos declarados | `schema: event/1`, `listeners`, `order`, `operation.id`; `event_id = trace.signature`; reemissão não gera segundo efeito; outbox só com ADR | `derivado` (`../AIOA-thesis/draft/ai-optimized-architecture/18-global-review-and-minimal-core.md:189-201`) |
| B7 | Despacho por dado | `if`/`match` espalhado · registro de funções | tabela `operations` com `id/validate/execute/error/terminal`; `adapters`, `policies`, `events`; desconhecido falha alto; entra só com variação real | `derivado` (`../AIOA-thesis/tese/13-despacho-por-dado.md`) |
| B8 | Regra repetida e modelo de leitura | duplicar · `rules`/`read_models` derivados com dono | derivados com `id`/`owner`/`test`, só após medição de voltas antes/depois | `derivado` (`../AIOA-thesis/tese/16-adocao-e-limites.md:34-37`) |
| B9 | Orçamento de costuras | quantas quiser · três | três: relógio/id, integração intermodular, uma adicional; quarta exige `seam` + ADR | `derivado` (`../AIOA-thesis/tese/03-modelo-de-modulo.md:84-90`) |

### C. Transporte, roteamento e ciclo de requisição

| ID | Pergunta | Opções consideradas | Recomendação | Status / gatilho |
|---|---|---|---|---|
| C1 | Runtime HTTP | axum/hyper · actix · poem · core agnóstico + adapter trait | `auy` sem dependência HTTP; `auy-http` expõe adapter trait fechado; primeira implementação atrás de feature | `aberto`: qual implementação default. Fechar com micro-benchmark, contagem de dependências e CI. `[INFERENCE]`: não inspecionei o código desses crates nesta fase |
| C2 | Roteamento | macro de atributo · tabela declarativa · rota livre no adaptador | rota é projeção da `operation.id`: leitura `GET`, comando `POST`; registro fechado; 404/405 falham com lista de operações; parâmetro nunca nomeia destino | `recomendado`; deriva do token canônico (`../AIOA-thesis/tese/02-principios.md:7-22`) |
| C3 | Ciclo de requisição | middleware chain livre · ordem fixa explícita | `contexto → autenticação/autorização → operação → projeção semântica → documento → resposta`; extensões por porta declarada | `recomendado`; gate proposto `preferences.resolved` (H4) |
| C4 | `RequestContext` | montar na view · resolver no root antes da primeira pintura | struct imutável com `lang`, `dir`, movimento, contraste, escala, meio de entrada; resolvido no root; nunca locale do painel | `derivado` (`../AIOA-thesis/tese/03-modelo-de-modulo.md:120-123`, `../AIOA-thesis/tese/06-universalidade.md:101`); precedência exata das fontes é `aberto` |
| C5 | Resposta | `String` · `Markup` + status/headers | `Page::into_markup` → bytes canônicos + status + headers; `ETag` = sha256 dos bytes; `Vary` por idioma/preferências; compressão fora do core | `recomendado`; fontes lidas por scout: `../html-auy/docs/design/01-arquitetura.md:95-98` |
| C6 | Atualização parcial | motor HTMX próprio · JS inline · tipos já existentes | usar `Partial`/`Swap`/`RequestClass::vary`/`Sync`/`HtmxConfig` do html-auy; framework só escolhe a projeção | `derivado`; fonte lida por scout: `../html-auy/crates/html-auy/src/response.rs:119-185,260` |
| C7 | Erro HTTP | prosa · envelope + tabela de status · `problem+json` paralelo | um envelope `{code,message,reproduce,hint?,retryable?}` + tabela fechada: `400/422` inválido, `404` não encontrado, `409` conflito, `500` interno; formulário re-renderiza com `FieldState` e região viva | `aberto` o mapeamento exato; fontes lidas por scout: `../html-auy/docs/usage/06-formularios.md:217-219` |
| C8 | Sessão e cookies | framework dono do store · porta fechada com implementação padrão | porta `Session` no root, cookie assinado `HttpOnly/Secure/SameSite` como default; valor nunca escolhido pelo request; autorização por requisição | `recomendado`; store em DB é `aberto` (jurisdição) |
| C9 | Assets | inline `<style>/<script>` · arquivos com hash + `<link>` | build com hash, ordem determinística via `Assets`, `/assets/<hash>` com `ETag` e cache imutável; `style-src 'self'`, `script-src 'self'` | `recomendado`; fontes lidas por scout: `../html-auy/docs/usage/08-shell-assets-e-tema.md:119-124`, `../css-auy/docs/design/10-integracoes.md:60-72` |
| C10 | Streaming / SSE / WebSocket | incluir agora · diferir até gatilho | **diferido**: documento completo por padrão; sem VDOM, hidratação ou estado serializado | `derivado` (`../html-auy/README.md:96-99`) |
| C11 | Orçamento por requisição | implícito · declarado no contrato | teto de contexto, tempo, custo e ações no contrato; timeout no adaptador; custo de container entra na medição | `derivado` (`../AIOA-thesis/tese/00-resumo-executivo.md:68-79`) |

### D. Semântica e projeções

| ID | Pergunta | Opções consideradas | Recomendação | Status / gatilho |
|---|---|---|---|---|
| D1 | Dono do `SemanticNode` da superfície | html-auy · `auy` cria o seu · nó por módulo | `html_auy::SemanticNode` + `ProjectionKind::ALL` são canônicos; `try_new` é a única porta; `auy` não redefine o nó | `derivado` (`../html-auy/MODULE.md:66-70`, `../html-auy/crates/html-auy/src/semantic.rs:448`) |
| D2 | Relação com o nó semântico do css-auy | unificar em um crate · manter e converter · ignorar o do CSS | manter os dois módulos e exigir conversão explícita (`From`/adapter) para a projeção `semantic`; nenhum nó `a11y` paralelo | `aberto`: decisão estrutural com ADR e teste de conversão |
| D3 | Conjunto de projeções | aberto · registro exaustivo | `semantic` é base; `json/summary/trace/visual/voice/cli/telemetry` derivam; `kind` novo sem projetor falha `semantic.exhaustive` | `derivado` (`../AIOA-thesis/tese/06-universalidade.md:66-87`) |
| D4 | Golden | dump de DOM · árvore semântica canônica | golden da árvore semântica; sidecar com exatamente oito chaves; sem PII, timestamp, id aleatório ou path absoluto | `derivado` (`../AIOA-thesis/SKILL.md:202-211`) |
| D5 | Redação | no output · antes da primeira projeção | redigir na entrada; marcador `<redacted:credential>`; `value_echoed:false` | `derivado` (`../AIOA-thesis/SKILL.md:190-200`) |
| D6 | Proveniência e replay | política corrente · política selada na trilha | `hydrate(trace)` lê `trace.policy`; divergência falha `policy.mismatch`; dependências fixadas por hash/commit | `derivado` / condicional (`../AIOA-thesis/SKILL.md:155-161,197-198`) |
| D7 | Como fiscalizar a pergunta de exclusão | campo `universal.*` · ADR + proxy estrutural | sem campo novo: ADR obrigatória quando a fronteira muda; `semantic.contract` é proxy estrutural, não prova de exclusão; amostragem com pessoas decide | `aberto`: como tornar executável sem criar o campo proibido |

### E. HTML e interação

| ID | Pergunta | Opções consideradas | Recomendação | Status / gatilho |
|---|---|---|---|---|
| E1 | Porta de markup | `format!`/String · `html!` com valores tipados | apenas `html!`; nenhum `raw_html`, `Raw`, `PreEscaped`, `\|safe` ou sink implementável pelo consumidor | `derivado` (`../html-auy/AGENTS.md:91-105`) |
| E2 | Shell por requisição | cada view monta seu documento · `ShellData`/`View` uma vez | `ShellData::new(title, heading, lang)`, um `<main>`, um `<h1>`, skip link, região viva, `Regions`, `Assets` coletados de `Option<Asset>` | `derivado`; fonte lida por scout: `../html-auy/SKILL.md:64-115,277-288` |
| E3 | Formulário → operação | handler livre · `Form::open` + CSRF tipado | `Form::open`, `Method::Post(CsrfToken)`, `Field`/`FieldState`; framework gera e valida token na porta `Csrf`; decide `303`/`422`/`409`; ids e `aria-*` nunca manuais | `derivado` + `aberto` (dono do token: recomendado `auy-http` no root) |
| E4 | Validação e erro de campo | border vermelha · `:user-invalid` + `aria-invalid` | `:user-invalid` e `aria-invalid` sincronizados, erro em `aria-describedby`, região viva única, foco no primeiro campo inválido | `derivado` (`../AIOA-thesis/tese/06-universalidade.md:89-103`) |
| E5 | Texto e i18n | String solta · catálogo `Msg` | `#[derive(Msg)]` + `#[msg("…")]` por módulo; `Text::msg` para estático, `Text::new` para dinâmico; locale resolvido no root; `lang`/`hreflang`/`dir` da superfície; plural/CLDR fora | `derivado`; formato do catálogo e fallback são `aberto` |
| E6 | Diálogos e primitivos | `role="dialog"` + trap manual · `<dialog>` + `showModal()` | nativo; sem `aria-modal`, focus trap próprio, handler de `Esc` ou `accesskey` | `derivado` (`../AIOA-thesis/tese/06-universalidade.md:93-96`) |
| E7 | Auditoria de documento | sanitizer em runtime · `audit::check` em CI/teste | `feature = "audit"` em teste; 13 regras de documento; `axe`/`sniff`/teclado/AT no consumidor; `evidence.semantic` permanece `pending/manual` sem amostragem | `derivado` (`../html-auy/MODULE.md:81-83`, `../html-auy/SKILL.md:119-131`) |
| E8 | Tema e atributos de root | `<style>` inline · `RootAttributes` + classes + tokens | `RootAttributes`, `Dir`, `Class`/`ClassList` canônicos; tokens vêm do css-auy; `style=` só escape hatch auditado e com CSP | `derivado`; fontes lidas por scout: `../html-auy/docs/usage/08-shell-assets-e-tema.md:159,170` |
| E9 | Navegação | `<a href>` livre · `Href`/`LUrl`/`ExternalUrl` | tipos do html-auy; rotas internas literais validadas; nunca `javascript:`/`data:` | `derivado` (`../html-auy/SKILL.md:172-189`) |

### F. CSS e temas

| ID | Pergunta | Opções consideradas | Recomendação | Status / gatilho |
|---|---|---|---|---|
| F1 | Porta de CSS | string/template · `StyleSheet` tipado | `StyleSheet` tipado; sem `From<&str>`, `!important`, `CssIdent` cru; unidades no tipo (`Length<U>`); `calc` só via `Expr<T>` | `derivado` (`../css-auy/AGENTS.md:57-85`) |
| F2 | Ordem de camadas | ordem de declaração · `LayerOrder` | `tokens, reset, base, components, state, utilities, a11y, print`; `a11y` sempre último; `without_a11y()` não existe; camada do consumidor (Tailwind) antes de `a11y` | `derivado`; fontes lidas por scout: `../css-auy/crates/css-auy/src/layer.rs:1-2,58-95,130` |
| F3 | Integração com documento | html-auy conhece CSS · unidirecional `css → html` | `css-auy --(document)--> html-auy + audit`; framework compõe com `Composition` e roda `audit::document` com `DocumentContext` no CI | `derivado` (`../css-auy/AGENTS.md:46-55`; scout: `../css-auy/crates/css-auy/src/document.rs:200,346`) |
| F4 | Fonte de tokens/temas | Rust · TOML versionado gerado em tipos | uma fonte neutra de tokens e temas, gerada por ferramenta com marcador; sem `build.rs`; seleção do tema por requisição no root | `recomendado`; formato da fonte é `aberto` |
| F5 | Contraste de texto | mediator em runtime · `TextPair` const | `TextPair::new` exige AAA 7:1 em `const fn`; `aa()` desce explicitamente; `large()` exige `FontSize`/`Weight`; nenhuma regra de pintura composta vira tipo | `derivado`; fonte lida por scout: `../css-auy/crates/css-auy/src/color.rs:175-231` |
| F6 | Tailwind | utilities no `StyleSheet` · autoria do consumidor | `tw!` valida em compilação; utilities não entram na folha; preflight desligado; pipeline pinado por hash; `TwClass` implementa `html_auy::ClassToken` sob `document`, sem blanket impl | `derivado` (`../css-auy/README.md:56-60`; scout: `../css-auy/crates/css-auy/src/tw.rs:11-28`) |
| F7 | Gate de pintura | framework promete contraste · dono do consumidor | `sniff`/axe e amostragem ficam no consumidor; framework fornece comando e golden semântico; não promete contraste composto, alvo, reflow ou foco obscurecido | `derivado` (`../css-auy/AGENTS.md:87-98`) |
| F8 | FOUC | estilo aplicado depois · preferências no root | atributos determinísticos no `<html>` e baseline `a11y` emitida por último; movimento só sob `prefers-reduced-motion: no-preference` | `derivado` (`../AIOA-thesis/tese/06-universalidade.md:93-102`) |

### G. Segurança e confiança

| ID | Pergunta | Opções consideradas | Recomendação | Status / gatilho |
|---|---|---|---|---|
| G1 | Linguagem da requisição | parâmetro escolhe verbo · registro fechado | params/query/headers/body/cookies são dados; só `operations` declaradas definem verbo; fora delas, falha alto com opções válidas | `derivado` (`../AIOA-thesis/tese/00-resumo-executivo.md:40-50`) |
| G2 | Autoridade | contrato autoriza · adaptador valida e destino autoriza | contrato nomeia a operação; adaptador valida; destino autoriza por requisição, menor privilégio | `derivado` (`../AIOA-thesis/tese/03-modelo-de-modulo.md:100`) |
| G3 | Autenticação utilizável | framework entrega login pronto · só contratos de estado | paste/autofill, ≥64 caracteres, ≥10 tentativas, ≥2 meios, sem KBA, biometria única ou SMS único; estados no `SemanticNode`; fluxos são do consumidor | `derivado` (`../AIOA-thesis/SKILL.md:190-200`); implementação default no framework é `aberto` |
| G4 | Efeitos consequentes | header implícito · etapa explícita | `dry-run` com diff nomeado e confirmação; no HTTP, campo `confirm` tipado na operação como etapa de formulário; na CLI, `--dry-run` | `recomendado`; como propagar confirmação sem segundo schema é `aberto` |
| G5 | CSRF e cookies | token por sessão · token por requisição | token por requisição via porta `Csrf`; `HttpOnly`/`Secure`/`SameSite`; geração e validação no adaptador, não no caso de uso | `recomendado`; fonte lida por scout: `../html-auy/docs/usage/06-formularios.md:46-48` |
| G6 | Segredos e PII | dica com valor · redação na entrada | `secrets.absent` quando há golden/CLI; golden, `ctx`, erro, log e URL sem segredo, e-mail, caminho absoluto, timestamp gerado ou UUID | `derivado` (`../AIOA-thesis/SKILL.md:181-200`) |
| G7 | Proveniência | confiar na fonte · hash/commit | prompt, descritor e dependência externa fixados; saída de run não vira verdade; protocolo injetado público | `derivado` (`../AIOA-thesis/SKILL.md:155-161`) |
| G8 | Ferramentas | registro aberto · registro fechado | nenhum `shell`, URL livre, caminho livre, credencial ou destino escolhidos pelo chamador no registro de funções | `derivado` (`../AIOA-thesis/AGENTS.md:28-44`) |
| G9 | Headers de segurança | opt-in · default seguro | `default-src 'self'`, `style-src 'self'`, `script-src 'self'`, `frame-ancestors 'none'`, `X-Content-Type-Options`, `Referrer-Policy` no adaptador; renúncia exige ADR com população afetada | `recomendado` |

### H. Verificação, ferramentas e medição

| ID | Pergunta | Opções consideradas | Recomendação | Status / gatilho |
|---|---|---|---|---|
| H1 | CLI | vários binários · um único `auy` | `auy` com `gen`, `index`, `ctx`, `test`, `verify`, `run`, `replay`, `measure`; envelope idêntico; exits `2/3/4/5/6/7/8/70`; `EPIPE → 0`; `stdout` dado, `stderr` log; conjuntos fechados; varredura global exige `--all` | `derivado` (`../AIOA-thesis/SKILL.md:137-154`) |
| H2 | Relação com `repo` e `run.sh` dos crates | reimplementar gates · delegar e agregar | `auy verify` agrega `html-auy/repo verify` e `css-auy/run.sh verify --all --strict` como etapas nomeadas; nenhum gate duplicado | `recomendado`; subprocess vs. biblioteca é `aberto` (custo de CI) |
| H3 | Gates de base | inventário novo · 14 fixos + condicionais | ordem fixa e relatório acumulado; condicionais `secrets.absent`, `semantic.contract`, `semantic.exhaustive`, `evidence.semantic`; gate novo só com sinal/erro/população/teste de remoção/medição | `derivado` (`../AIOA-thesis/AGENTS.md:107-129`) |
| H4 | Gates específicos do framework | criar agora · propor e podar | **proposta, não aprovada**: `route.contract` (rota fora do registro), `preferences.resolved` (root sem lang/movimento/contraste/escala), `form.csrf` (POST sem CSRF tipado), `boundary.http` (caso de uso importa HTTP), `response.canonical` (bytes/ETag instáveis), `asset.order`, `css.document.audit`, `browser.evidence`. Começar com os quatro primeiros; os demais condicionais e sujeitos ao teste de remoção | `aberto`: todo gate entra com comando que o prova e medição antes/depois |
| H5 | Golden e sidecar | JSON livre · oito chaves em ordem fixa | `golden/<modulo>/<verbo>.json` + `.meta.json`; `format=golden.meta/1`, `generator=auy gen`, marcador, `input_fingerprint`, `golden_sha256`; `--check` compara bytes | `derivado` (`../AIOA-thesis/SKILL.md:202-211`) |
| H6 | `ctx` | tudo sempre · `--brief` default e orçado | ≤ 12.288 bytes, < 1 s, termina com `auy verify module=X`, declara `included`/`dropped`/`reason`; corte nunca remove `lang` ou meios de uso | `derivado` (`../AIOA-thesis/tese/00-resumo-executivo.md:68-79`) |
| H7 | Medição | autorrelato · execução real | `auy measure` com runner declarado, testes+gates+golden dentro do tempo; `agent-measure/1` não publica razão sem tokens e decisões corretas | `derivado` (`../AIOA-thesis/SKILL.md:256-274`) |
| H8 | ADR | relatório separado · anexada ao diff | uma página por gatilho: nova costura, contrato público, meio renunciado, extração de serviço, DSL/gerador/padrão/gate novo | `derivado` (`../AIOA-thesis/SKILL.md:228-240`) |
| H9 | Testes | `test_ok` · nome comportamental | vermelho → menor edição → verde → `verify` duas vezes; fixtures determinísticas, banco descartável, efeito real nunca usado como fixture | `derivado` (`../AIOA-thesis/tese/01-tese.md:22-32`) |
| H10 | Evidência humana | gate concede selo · amostragem contínua | NVDA/Chrome, VoiceOver/Safari, TalkBack, teclado alternativo, ampliador; divergência volta ao contrato e ao golden semântico | `derivado` (`../AIOA-thesis/tese/06-universalidade.md:121-131`) |

### I. Operação, adoção e limites

| ID | Pergunta | Opções consideradas | Recomendação | Status / gatilho |
|---|---|---|---|---|
| I1 | Forma de deployment | monólito clássico · monólito modular · microsserviços | monólito modular: transação e deploy únicos, fronteira fiscalizada; extração só com gatilho medido e ADR | `derivado` (`../AIOA-thesis/tese/16-adocao-e-limites.md:48-76`) |
| I2 | Primeiro vertical | framework completo antes do uso · um caso real | um módulo, uma operação, um `GET`, um `POST` com CSRF, uma folha tipada, um golden, `verify` verde duas vezes | `recomendado` (`../AIOA-thesis/tese/16-adocao-e-limites.md:7-22`) |
| I3 | Fases de adoção | L0–L4 com fase separada de acessibilidade | L1 manifesto/envelope → L2 caso de uso/root → L3 derivação/gates → L4 vertical real; universalidade construída em L1–L4, nunca fase própria | `derivado` (`../AIOA-thesis/tese/16-adocao-e-limites.md:48-62`) |
| I4 | Observabilidade | logs livres · nome estável e texto acessível | `module.operation` correlaciona span, log e telemetria; `lang` e fuso explícitos; alertas com texto e destinatário; telemetria escalar ou nula, sem PII | `derivado` (`../AIOA-thesis/tese/06-universalidade.md:8-12`) |
| I5 | Jurisdição e custo | implícito · registrado por tabela no índice | tabela → dono → jurisdição; teto de custo e ações por requisição; degradação em rede lenta e hardware antigo | `derivado` (`../AIOA-thesis/tese/06-universalidade.md:7-14`) |
| I6 | Compatibilidade entre versões | range amplo · pin + CI de skew | pinar `html-auy`/`css-auy`; CI reprova skew; mudança de contrato publicada por diff, não por conversa | `recomendado`; fonte lida por scout: `../css-auy/docs/design/decisoes.md` D12 |
| I7 | Limites não prometidos | —— | correção de domínio, uso real por todas as populações, resistência a ataque, conformidade regulatória, consistência distribuída e CWV/INP/CLS sem navegador não são prometidos | `derivado` (`../AIOA-thesis/tese/25-limites-e-verificacao-humana.md`) |
| I8 | Orçamento da spec do próprio projeto | documentos indefinidos · quatro artefatos com dono | tese é a filosofia; um `MODULE.md` por crate publicado; decisões em `decisions/<id>.md`; derivados nunca editados à mão; nenhum documento repete o mesmo contrato | `recomendado` (`../AIOA-thesis/draft/ai-optimized-architecture/18-global-review-and-minimal-core.md:21-33`) |

### J. Entrega otimizada — DoD do pacote final

| ID | Pergunta | Opções consideradas | Recomendação | Status / gatilho |
|---|---|---|---|---|
| J1 | O que significa "página minificada"? | minifier em runtime · bytes canônicos pela construção | minificada **por construção**: whitespace ignorado, ordem estável, sem knobs de byte; minificar depois do render é proibido | `derivado` (`../html-auy/docs/design/09-desempenho-e-cache.md:37-40`, `../html-auy/docs/design/13-decisoes.md:156`) |
| J2 | O que "anonimizada" remove — e o que preserva? | esconder tudo · remover só identificadores de infraestrutura | removem-se build id, hash de binário, sessão, nonce, `data-version`, path absoluto, fingerprint e comentário; preservam-se `id`/`for`/`aria-describedby` e `@id` de JSON-LD | `recomendado`; ocultar conteúdo visível é cloaking, não anonimização |
| J3 | Comentários no pacote final | Manter para depuração · proibir em HTML e CSS | proibidos: o macro não emite comentário HTML e o emissor CSS não emite comentário | `derivado` (`../html-auy/docs/design/02-tipos-e-contextos.md:70`, `../css-auy/docs/design/04-determinismo.md:18,38`) |
| J4 | Como SEO entra no framework? | meta ad hoc por página · projeção de `SemanticNode` + registro de operações | ordem fixa do `<head>`, `canonical`/`hreflang` absolutos, Open Graph, `JsonLd::try_graph`, sitemap e robots derivados do registro | `recomendado` (`../html-auy/docs/design/06-shell-e-tema.md:48-59`) |
| J5 | O que SEO pode prometer? | rich result garantido · dado honesto e verificável | dado estruturado representa conteúdo visível e completo; Google não garante rich result; nada de texto oculto ou irrelevante | `derivado` (`https://developers.google.com/search/docs/appearance/structured-data/sd-policies`) |
| J6 | Como entregar imagem AVIF/WebP/JPEG de 360 px a 2k? | redimensionar por request · digestão no build | derivados no build, nome com hash, `<picture>` com `<source type>` + `SrcSet`/`Sizes`, `Alt`, `width`/`height`; o browser negocia | `recomendado` (`../html-auy/spec/elements.toml:560-575`) |
| J7 | Como medir "mínima perda de qualidade visual"? | promessa verbal · métrica objetiva + orçamento de bytes | limiar de SSIM/PSNR/VMAF e teto de bytes declarados por projeto; sem limiar não há gate | `aberto`: nenhum limiar normativo na tese; `[INFERENCE]` |
| J8 | Como tratar PWA e mobile? | manifesto hasheado e instalação forçada · URL fixa e consentimento do navegador | `/sw.js` e `/manifest.webmanifest` sem hash com `no-cache` + ETag; instalação por affordance tipada com fallback acessível — depende de U1 e U2 em `docs/design/02-limitacoes-upstream.md`; sem workaround no auy | `bloqueado` até mudança no `html-auy` (`../html-auy/docs/design/07-js-e-assets.md:218-242`) |

| J9 | E áudio, PDF, CSV, tabelas e docs? | converter por request · pipeline de build com adaptadores tipados | derivados imutáveis por adaptador de MIME, com hash, legenda/transcrição obrigatória e compressão no build; sem transcode em runtime | `aberto`: quais adaptadores entram na primeira versão |
| J10 | Como provar performance extrema? | selo interno · campo e laboratório | LCP ≤ 2,5 s, INP ≤ 200 ms, CLS ≤ 0,1 no p75 segmentado; lab usa TBT como proxy de INP; RUM de campo obrigatório | `recomendado` (`https://web.dev/articles/vitals`); o framework não promete resultado de campo |

## K. CDN, assets imutáveis e instâncias regionais

Detalhe executável, contrato de prova e perguntas em aberto em [`03-cdn-e-edge.md`](03-cdn-e-edge.md). "Edge" aqui significa instâncias do mesmo binário em servidores regionais próximos ao usuário, não a sequência `edge.in`/`edge.out` da tese.

| ID | Pergunta | Recomendação | Status / gatilho |
|---|---|---|---|
| K1 | Como uma instância regional participa do sistema? | mesmo binário e manifesto por região; escrita com região dona derivada de `owner`/jurisdição, leitura por contrato publicado; idempotência reusa `event_id = trace.signature` | `proposta`; ADR de registro único por agregado |
| K2 | Como o binário permanece pequeno na borda? | `auy-core` sem HTTP e compatível com `no_std`, `auy-http` atrás de feature, CLI/gates fora da imagem de produção | `proposta`; medir dependências, bytes e cold start no alvo |
| K3 | Quem paga uma requisição carregada? | teto de corpo, prazo, chamadas de porta e bytes de resposta no contrato, fiscalizado no adaptador | `proposta`; extensão medida de C11/I5, erro `6` |
| K4 | Como o ETag nasce e quando muda? | `sha256` dos bytes canônicos, por variante pré-comprimida; proibido minificar depois do render | `derivado` de C5/J1; gate `response.canonical` após teste de remoção |
| K5 | Como o cache compartilhado decide o que guardar? | `public.cache: shared\|private\|none` no manifesto; padrão `private` na leitura e `none` no comando; `CacheKey`/`Vary` derivadas, nunca escritas pelo consumidor | `proposta`; `shared` exige ADR que prova ausência de sessão e PII ([`decisions/K-public-cache.md`](../decisions/K-public-cache.md)) |
| K6 | Como uma revalidação chega ao CDN? | `If-None-Match` e `HEAD` resolvidos no adaptador **antes** do caso de uso; `304` sem banco e sem render | `proposta`; fixture conta chamadas de porta |
| K7 | Quais cabeçalhos por classe de artefato? | assets com hash imutáveis; documento `private, no-cache` + ETag + `Vary`; `/sw.js` e manifesto `no-cache` + ETag | `recomendado`; tabela em `03` |
| K8 | Como o CDN é configurado sem trabalho manual? | `auy gen` emite manifesto de assets (com `integrity` e `crossorigin`) e regras de cache; o adaptador traduz, o consumidor não escreve regex ou TTL | `proposta`; prova com gerador pendente; gate `cdn.rules` sujeito a teste de remoção |
| K9 | Como provar que a borda ficou rápida? | `auy measure` com alvo, binário, dependências, cold start, p50/p95 e runner declarado; RUM escalar sem PII | `proposta`; substitui números de referência não reproduzidos |
| K10 | O que fica fora por enquanto? | U1/U2 bloqueiam PWA; sem fila offline, interface otimista ou consistência distribuída; sem publicar benchmarks de terceiros | `bloqueado`/`derivado` (`../AIOA-thesis/tese/25-limites-e-verificacao-humana.md:45`) |
| K11 | Como o SRI vira contrato e não detalhe de UI? | digest `sha384` calculado no gerador sobre bytes canônicos; `html-auy` exige `Integrity` + `CrossOrigin` em asset externo; `css-auy` só garante os bytes | `aceita` ([`decisions/K11-sri-external.md`](../decisions/K11-sri-external.md)); gate `sri.external` após teste de remoção; prova com gerador pendente |

## L. Desempenho, orçamento e defesa

Detalhe executável e divisão de responsabilidade em [`05-desempenho-e-resiliencia.md`](05-desempenho-e-resiliencia.md). "Defesa" aqui é falha barata e verificável; não é promessa de resistência a ataque real.

| ID | Pergunta | Recomendação | Status / gatilho |
|---|---|---|---|
| L1 | Como uma requisição cara deixa de consumir a instância? | orçamento declarado por operação (corpo, prazo, chamadas de porta, bytes de resposta) fiscalizado no adaptador, com erro `6` e `retryable` explícito; fila limitada e backpressure no adaptador | `proposta`; gate `budget.enforced` só após teste de remoção e medição |
| L2 | Como o CDN deixa de ser envenenado ou fragmentado? | `CacheKey` e `Vary` derivadas de conjunto fechado; `shared` opt-in com ADR que prova ausência de sessão/PII; `304`/`HEAD` antes do caso de uso | `proposta`; `shared` exige ADR; gate `cache.key` sujeito a teste de remoção |
| L3 | Onde a rejeição acontece em query, URL, formulário, header e requisição de saída? | registry fechado, `TypedPath`/newtypes, `Input` validado no adaptador, CSRF no tipo, headers/cookies canônicos, nenhum `shell`/URL livre/credencial escolhida pelo chamador | `proposta`; `route.contract` e `form.csrf` em `00:198` têm prioridade |
| L4 | Como evitar infecção do pipeline e dos derivados? | `Cargo.lock` e hashes fixados, `gen.only_path`, marcador `@generated`, `auy gen --check` byte a byte, `cargo deny/audit/machete`, ADR para dependência nova | `proposta`; gate `supply.pinned` pilota no CI, nunca no runtime |
| L5 | Como telemetria e IA não vazam nem envenenam o conjunto? | allowlist fail-closed antes de qualquer layer, `#[instrument(skip_all)]`, HMAC para pseudônimo, OTLP via Collector com `redactionprocessor`; tenant antes da busca, prompt/descritor por hash, saída de modelo como dado | `proposta`; gates `telemetry.fail_closed` e `vector.tenant` só com incidente ou medição observável |
| L6 | protobuf entra no núcleo do framework? | `.proto` gerado a partir do contrato por `auy gen`; adaptador `wire-proto` opcional em `auy-http`, JSON continua como padrão, OTLP via Collector já usa protobuf sem virar contrato | `proposta`; só com gatilho medido e ADR de schema derivado |
## M. Integração agêntica: WebMCP e MCP

Divisão e ameaças em [`06-webmcp-e-mcp.md`](06-webmcp-e-mcp.md). As duas superfícies derivam da mesma tabela `operations`: WebMCP é nativa da página e mantém o humano no loop; MCP de backend é serviço, não substitui a UI.

| ID | Pergunta | Recomendação | Status / gatilho |
|---|---|---|---|
| M1 | Agente precisa atuar na página sem adivinhar o DOM? | `auy gen` emite `toolname`/`tooldescription`/`toolparamdescription` a partir do contrato em `html-auy`; `registerTool` imperativo só quando não há formulário | `proposta`; WebMCP é experimental; gate `webmcp.attrs.sealed` depende de teste de remoção |
| M2 | Como expor operação a plataforma de IA sem abrir ferramenta livre? | adaptador opcional `mcp-auy` sobre `rmcp`, `tools/list` derivado de `operations`, Streamable HTTP stateless e OAuth com `aud`/`resource` fixados | `proposta`; ADR de licença/versão e gate `mcp.tools.closed` pendentes |
| M3 | Como impedir envenenamento de descrição, saída e sobre-parametrização? | descrição por hash do contrato e orçamentos do gerador, `untrustedContentHint` para UGC, schema só com parâmetros declarados, nenhum campo `security.*` | `proposta`; gates `webmcp.budget.enforced` e `webmcp.output.untrusted` sem medição |
| M4 | Quem autoriza efeito consequente? | mesmo caso de uso para UI e ferramenta; `dry-run` + confirmação no destino; `exposedTo`/`fromOrigins` do manifesto, só origens seguras | `proposta`; dono da política e consentimento em ADR |
| M5 | Como provar que o agente entende a ferramenta? | testes determinísticos do gerador e da UI + evals versionadas com modelo/semente fixados e `expectedCall` | `proposta`; `agent.eval.baseline` nunca é gate único |


## 5. Núcleo mínimo verificado

O modelo mais simples que cobre todas as decisões acima é **uma operação, um contexto, um documento, uma folha, um verify**:

- **uma operação** por caso de uso, registrada em `operations`, com dono, porta, evento e erro nomeados;
- **um contexto** imutável por requisição, resolvido no root antes da primeira pintura;
- **um documento** por resposta, montado com `Page`/`ShellData`/`View` e com `SemanticNode` como única base de significado;
- **uma folha** composta por `Composition`, com `a11y` por último e auditoria de montagem no CI;
- **um verify** que prova os quatro anteriores e termina com o próximo comando.

Teste de suficiência — 15 perguntas que o modelo responde sem coluna, campo ou crate novo no `auy`; lacunas nos crates de origem ficam em `docs/design/02-limitacoes-upstream.md`:

1. Onde está a entrada pública de uma operação? → `MODULE.md` + contrato.
2. Qual comando prova a edição? → `auy verify module=X`.
3. Quais meios percebem o mesmo valor? → projeções de `SemanticNode`.
4. Quem é dono da tabela lida? → índice gerado.
5. Como um POST sem CSRF falha? → `form.csrf` + envelope estruturado.
6. Como o idioma da resposta é decidido? → `RequestContext` no root, antes da pintura.
7. Como o CSS chega ao documento sem `<style>`? → `Assets`/`<link>` + `Composition`.
8. Como uma resposta parcial é emitida? → `Partial`/`Swap` do html-auy.
9. Como um efeito consequente é autorizado? → operação declarada, adaptador valida, destino autoriza, `dry-run` + confirmação.
10. Como um erro sem segredo chega à pessoa? → envelope redigido + `SemanticNode` com `lang`.
11. Como um `kind` novo sem projetor falha? → `semantic.exhaustive`.
12. Como um módulo lê dado de outro? → contrato publicado ou view publicada; `boundary.data`.
13. Como um formulário inválido re-renderiza com foco correto? → `FieldState` + região viva; gate de navegador fora.
14. Como o golden muda? → `auy gen`, ADR ligada ao diff, sidecar de oito chaves.
15. Quem fica de fora se eu desligar este gate? → resposta no diff; gate sem resposta sai.

Alternativas rejeitadas neste corte, com a razão:

| Alternativa | Por que não entra |
|---|---|
| `auy` dono do roteador, de `Response` e de `IntoResponse` | Duplica o adaptador HTTP e transforma html-auy em dependência de framework, quebrando `no_std`/zero I/O |
| DI container com derive macro para todas as dependências | Esconde o composition root; `determinism.injected` perde o ponto auditável |
| ORM embutido e `Repository` como gate de forma | A tese rejeita agregado/repository por dogma; persistência é adaptador interno do papel mundo |
| VDOM, hidratação, template de runtime, estado serializado | html-auy define HTML como artefato; reintroduzir é regredir o contrato |
| CSS-in-Rust que substitua `StyleSheet` ou o pipeline Tailwind | css-auy já é o emissor canônico; segunda fonte de verdade |
| `a11y.*`, `security.*`, projeção paralela ou "modo acessível" | As propriedades nascem no contrato e no gerador; camada paralela diverge |
| Microsserviço, CQRS/ES, outbox e handoff persistentes como default | Exigem gatilho medido e ADR; aumentam descoberta, falha e custo de verificação |
| `auy.toml` como verdade de configuração | Metadado duplicado; o manifesto do módulo já é a única fonte |

Orçamento proposto para a spec final: quatro documentos com dono — (1) contrato do framework em `MODULE.md` por crate, (2) inventário de gates, (3) receitas de mudança, (4) `decisions/`; a tese permanece fora do repo como filosofia, não copiada. Derivado não armazena; uma consulta alimenta N renderers; um campo só entra se houver tela e consulta que o usem.

## 6. Lacunas e próximos passos

Estas perguntas não foram fechadas nesta fase porque a resposta exige medição ou decisão de outra pessoa. Cada linha nomeia o que a fecha.

| Lacuna | Por que ficou aberta | Evidência que fecha | Dono |
|---|---|---|---|
| Qual implementação HTTP é o default (`axum`/`actix`/`poem`/outro)? | Nenhum dos repos decide; o corpus só nomeia `entrypoints/`; `[INFERENCE]` não inspecionei esses crates | micro-benchmark de requerimento → resposta, contagem de dependências, tempo de `verify --strict` com o adapter | mantenedor do `auy` |
| Precedência exata de idioma e preferências (URL, sessão, cookie, `Accept-Language`, SO) | Toda escolha exclui alguém; a tese exige população nomeada no diff | ADR com populações afetadas e teste de primeira pintura sem flashing | consumidor + mantenedor |
| Dono único do `SemanticNode`: reutilizar o do html-auy ou unificar com o do css-auy? | Dois crates já têm nós próprios; unificar muda contrato publicado dos dois | ADR + teste de conversão bidirecional; `semantic.exhaustive` continua verde | donos dos três crates |
| Mapeamento envelope → status HTTP e corpo de formulário (`400` vs `422`, `problem+json`?) | O corpus não fixa; criar segundo schema é risco | tabela verbo × erro × status × corpo + golden por verbo | mantenedor do `auy-http` |
| Driver SQL e dono da transação | `seam` é abstrato no material; não há sqlx/diesel nos repos | troca/fake determinístico com `boundary.data` e golden estável | consumidor |
| Binding de formulário, CSRF, foco após submit e `aria-invalid` no ciclo | As regras gerais existem; o ciclo de requisição ainda não | teste e2e sem JavaScript + `sniff`/AT no mesmo campo | consumidor |
| Formato do golden Rust e harness que roda em segundos | Só há exemplo Python no corpus | `auy measure` com tempo real e `gen --check` byte-idêntico | mantenedor do `auy` |
| `semantic_id` derivado de `(id, token, kind)` ou campo explícito? | A tese diz derivado (`../AIOA-thesis/tese/06-universalidade.md:43-51`); o corpus de referência ainda pergunta | confirmar na API do html-auy e registrar; nenhum campo paralelo | dono do html-auy |
| CWV/INP/CLS e foco em atualizações parciais | Fora do material; exige navegador real | `sniff capture → check → diff` sobre a resposta parcial | consumidor |
| Paridade de licença do css-auy com o html-auy | Decisão aberta no próprio README do css-auy | decisão publicada antes do primeiro release do `auy` | dono do css-auy |
| Separação `auy-core` / `auy-http` | A decisão A1 recomenda começar junto | dois times ou necessidade de versionamento independente medida | mantenedor do `auy` |

Próxima ação da fase de desenho: transformar as linhas `recomendado` e `aberto` que forem aceitas em `decisions/<id>.md` anexadas ao mesmo diff, com gatilho medível, população afetada, alternativa real, escolha, consequência e gatilho de reavaliação (`../AIOA-thesis/SKILL.md:228-240`). Nenhum gate entra em `verify` antes do teste de remoção.
