# auy — CDN, assets imutáveis e instâncias regionais

> **Estado:** proposta de desenho; decisões marcadas `aceita` são norma deste repositório e exigem ADR anexada. As demais não autorizam implementação.
> **Norma:** `../AIOA-thesis/tese/`. O inventário canônico fica em `docs/design/00-rascunho-de-decisoes.md`; este arquivo detalha apenas a frente K e não repete as decisões A–J.
> **Definição de edge neste documento:** várias instâncias do mesmo binário em servidores regionais próximos ao usuário final. Não confundir com `edge.in`/`edge.out` da tese, que é a sequência de guardas no entrypoint (`../AIOA-thesis/tese/13-despacho-por-dado.md:24-27`).
> **Contrato de citação:** `caminho:linha` = trecho lido nesta fase; `aberto` = exige medição ou decisão com dono; `bloqueado` = depende de mudança em crate de origem.

## 0. Diagnóstico incorporado

A revisão anterior passa a integrar a proposta. Ela não cria pilar nem aumenta o vocabulário: transforma duas afirmações — "mínimo por design" e "perto do usuário final" — em requisitos com comando de prova.

| Achado | Evidência | Consequência para o desenho |
|---|---|---|
| Edge não era modelo de execução | `docs/design/00-rascunho-de-decisoes.md:130` define ETag e `Vary`, mas nenhum doc fixa `304`, chave de cache, alvo de compilação, cold start ou pegada do binário | A frente K passa a existir com dono, contrato de prova e medição |
| Mínimo era afirmado, não orçado | Hono "<14 kB e zero dependências" aparece só como citação de marketing em `docs/ref/00-quatro-referencias.md:76`; `docs/ref/91-nucleo-minimo.md:69` proíbe crate/coluna nova, mas não mede dependências nem voltas até a primeira edição correta | K2 e K9 medem pegada, tempo e decisões; nada entra em `verify` sem teste de remoção |
| Inventários concorrentes inflavam o custo de contexto | CLI com oito verbos em `docs/design/00-rascunho-de-decisoes.md:195` contra seis implementados nos rascunhos; golden com sidecar de oito chaves em `:199` contra golden único versionado; `seam` tratado como token em `:82,116` e eliminado na revisão da tese | A proposta adota um inventário por superfície; duplicata vira `background/`, não segunda verdade |
| Gates de entrega cresciam sem gatilho medido | Oito gates em `docs/design/00-rascunho-de-decisoes.md:198` e cinco em `docs/design/01-o-que-o-framework-resolve.md:199-204`, todos "proposta, não aprovada" | `cdn.rules` entra como proposta, com comando que o prova e teste de remoção; antes disso, `verify` não muda |

A métrica-modelo continua sendo `tokens_to_first_correct_edit` (`../AIOA-thesis/tese/01-tese.md:5`). "Barato" sem execução real continua sendo opinião; a conclusão da revisão da tese é que nenhuma medição antes/depois foi feita até agora.

## 1. Topologia de entrega

### K1 — Uma região é um deploy do mesmo binário

Cada região executa o mesmo binário com o mesmo manifesto de assets imutáveis. Não há gateway, broker, fila ou serviço auxiliar exigido pelo framework para que a instância funcione; a fronteira entre módulos continua sendo contrato em processo, não chamada de rede (`../AIOA-thesis/tese/03-modelo-de-modulo.md:138`).

A escrita tem **uma região dona por agregado**, derivada de `owner` e da jurisdição já registrada em `data.tables` (`../AIOA-thesis/tese/03-modelo-de-modulo.md:104`, `../AIOA-thesis/tese/16-adocao-e-limites.md:75`). As demais regiões servem leitura por projeção publicada. Repetição de comando não gera segundo efeito: a idempotência reusa `event_id = trace.signature` de `docs/design/00-rascunho-de-decisoes.md:117`, sem novo mecanismo.

Tradeoff assumido: uma escrita originada fora da região dona paga uma ida e volta. O que se compra com isso é a ausência de consenso, multi-master e protocolo de reconciliação dentro do framework — a tese não promete consistência distribuída (`../AIOA-thesis/tese/25-limites-e-verificacao-humana.md:45`).

### K2 — Pegada e escada de features

`auy-core` não depende de HTTP e permanece compatível com `no_std`/zero I/O, como exige a rejeição em `docs/design/00-rascunho-de-decisoes.md:267`. `auy-http` entra por feature com um adaptador fechado; a CLI e os gates ficam em binário separado, ausente da imagem de produção. O runtime default de C1 continua `aberto` e fecha com a tabela de medição de K9, não por preferência de ecossistema.

### K3 — Orçamento executável por requisição

C11 e I5 já declaram teto de contexto, tempo, custo e ações (`docs/design/00-rascunho-de-decisoes.md:136`, `../AIOA-thesis/tese/06-universalidade.md:11`); falta fiscalizar no adaptador. O contrato da operação passa a declarar prazo, limite de corpo, número de chamadas de porta e bytes de resposta. Estouro devolve o envelope canônico com código de timeout, sem efeito parcial.

Degradação em rede lenta usa os estados que já existem em `SemanticNode` — `saving`, `expiring`, `expired`, `recovery-available` — e `Partial`/`Swap`. Não entra fila offline de escrita, optimistic UI nem estado serializado no navegador.

## 2. Contrato de cache

### K4 — ETag é função de bytes canônicos

O ETag de um documento é `sha256` dos bytes canônicos produzidos por `html-auy`/`css-auy`; é o que C5 já define em `docs/design/00-rascunho-de-decisoes.md:130`. Cada artefato pré-comprimido tem seu próprio ETag, calculado sobre seus próprios bytes; `Vary: Accept-Encoding` acompanha a negociação. Minificar depois do render permanece proibido por J1 (`docs/design/01-o-que-o-framework-resolve.md:167-168`): o ETag deixaria de ser estável entre builds.

Gate proposto `response.canonical`: golden com fingerprint, id de sessão, nonce ou comentário falha; duas execuções de `auy gen --check` devem divergir se o gate for removido. Entra em `verify` só depois do teste de remoção.

### K5 — Política por operação, chave derivada do contexto

`RequestContext` contém idioma, direção, movimento, contraste, escala, meio e sessão (`docs/design/00-rascunho-de-decisoes.md:129`). Nem tudo pode fazer parte de uma chave pública de CDN. A operação declara `public.cache` no manifesto do módulo:

| Valor | Significado | Default |
|---|---|---|
| `none` | comando ou efeito consequente; nunca cacheado | comandos POST |
| `private` | resposta pode variar por pessoa; somente cache privado do navegador | leituras, até prova em contrário |
| `shared` | resposta é pública e pode ser guardada por CDN | opt-in com ADR que prova ausência de sessão e PII |

`CacheKey` e `Vary` são derivadas no adaptador a partir da operação e da parte pública do contexto — `lang`, `dir`, movimento, contraste, escala, meio — nunca escritas pelo consumidor. Presença de sessão, usuário ou dado sob jurisdição fixa força `private` ou roteamento por região; região é decisão de roteamento, não campo de `Vary`. A decisão tomada (`miss`, `revalidated`, `hit`) aparece na projeção `trace`, sem `kind` novo.

### K6 — Revalidação acontece antes do caso de uso

A ordem do adaptador passa a ser: resolver operação → aplicar política → resolver `CacheKey` → avaliar `If-None-Match`/`HEAD` → **se `304`, devolver sem caso de uso, sem banco e sem render** → caso de uso → projeção → resposta com ETag e cabeçalhos do manifesto. A prova é comportamental: um fake de porta conta chamadas; duas requisições com o mesmo ETag devem executar zero casos de uso.

Isto é a facilitação central pedida para CDN: o desenvolvedor não implementa revalidação, não escolhe header e não escreve regra de purge.

### K7 — Cabeçalhos por classe de artefato

| Classe | Cabeçalho | ETag |
|---|---|---|
| Asset com hash no caminho | `public, max-age=31536000, immutable` | derivado dos bytes do arquivo |
| Documento HTML | `private, no-cache` + `Vary` derivado | `sha256` do documento canônico |
| `/sw.js`, `/manifest.webmanifest` | `no-cache` | `sha256` dos bytes, URL sem hash |
| Comando ou efeito | `no-store` | nenhum |

A tabela é do framework; o consumidor não a replica em configuração própria.

## 3. Assets imutáveis e integração com o CDN

### K8 — `auy gen` produz o manifesto e as regras

`auy gen` passa a emitir, além de índice e golden, um manifesto de entrega com: caminho content-addressed de cada asset, `sha256`, bytes, MIME, ordem determinística, variantes derivadas no build, arquivos pré-comprimidos, classe de cache, jurisdição quando houver residência fixada, `integrity` (`sha384`) e `crossorigin`. Derivados são gerados no build — nunca redimensionamento, transcode ou compressão por requisição (`docs/design/00-rascunho-de-decisoes.md:228-229`).

O mesmo gerador emite um artefato de regras para o CDN (`cdn.manifest.json`), com `format: cdn.manifest/1`, `generator: auy gen`, fingerprint das entradas, padrões de caminho, `cache-control`, `vary`, `etag_source` e `immutable`. Regra escrita à mão no provedor é segunda verdade: o adaptador traduz o manifesto, e nenhuma regex, TTL ou lista de bypass vive no projeto do consumidor. `gen.only_path` e `auy gen --check` cobrem os dois arquivos por bytes **quando o gerador existir**; hoje essa prova está pendente.

Gate proposto `cdn.rules`: falha quando asset com hash não tem entrada no manifesto ou quando o documento referencia caminho fora dele. Teste de remoção obrigatório antes de entrar em `verify`.

Origem cruzada não é bloqueio upstream: `html-auy` já tipa `CrossOrigin::{Anonymous, UseCredentials}` (`../html-auy/crates/html-auy/src/hint.rs:106-116`), `link` aceita `crossorigin` na spec (`../html-auy/spec/elements.toml:230`) e existe tipo `Integrity` para SRI (`../html-auy/crates/html-auy/src/value/integrity.rs:9-11`). Quando o asset sai da origem, a regra gerada exige `crossorigin` e `integrity` no documento; o CDN responde com CORS explícito. Até `auy gen` existir, `SRI_FROM_BUILD` é uma constante gerada no build do consumidor; depois disso, nenhum atributo é escrito à mão. `UseCredentials` exige origem explícita e `Access-Control-Allow-Credentials: true`; com `Access-Control-Allow-Origin: *` o SRI não é verificado.

### K11 — Integrity é contrato de camada, não atributo de UI (`aceita`; ADR [`decisions/K11-sri-external.md`](../decisions/K11-sri-external.md))

O hash no nome do arquivo não é SRI. A cadeia tem quatro donos: `css-auy` garante bytes canônicos e não calcula digest (D45); `auy gen` calcula `sha384` dos bytes finais e grava no manifesto; `html-auy` carrega `Integrity` e `CrossOrigin` em `Asset` e emite os dois em `<link>`/`<script>`; o adaptador CDN responde CORS e aplica as regras geradas. Construtor externo sem SRI não compila: `Asset::external_*` exige os dois valores, e `with_integrity` permite opt-in em asset interno.

Gate proposto `sri.external` (ADR ligada acima): falha quando o manifesto tem origem externa sem `integrity`, quando o documento emite `link`/`script` externo sem `integrity`+`crossorigin`, ou quando o digest não casa com os bytes do manifesto. Teste de remoção obrigatório antes de entrar em `verify`.

Prova planejada, com gerador pendente: `auy gen --check` compara manifesto e regras byte a byte; `auy test module=<id> --edge` inclui assets externos com SRI e CORS; `auy measure` declara o algoritmo por artefato. Nenhum digest é calculado em requisição.

### K9 — Medição da borda

`auy measure` passa a declarar `target_triple`, `binary_bytes`, `deps_normal`, `cold_start_ms`, `p50_ms`, `p95_ms`, `response_bytes`, decisões de cache da carga sintética, `runner` e `git_sha`. RUM de campo entra como escalar sem PII e com `lang` declarado; `LCP`/`INP`/`CLS` seguem sendo metas medidas no p75, não selo (`docs/design/01-o-que-o-framework-resolve.md:207`). Números de benchmark das referências não são publicados (`docs/ref/91-nucleo-minimo.md:13`).

A medição precisa ser comportamental. O verificador do dossiê hoje confere existência de arquivo e intervalo de linha, e uma linha verbatim por bloco (`docs/ref/verificar.py`), não conteúdo nem execução; esse padrão não pode ser repetido no harness do framework.

### K10 — Bloqueios e limites

PWA instalável segue bloqueada por U1/U2 (`docs/design/02-limitacoes-upstream.md:14-19`); a correção acontece no `html-auy`, sem markup cru no `auy`. Fora do contrato: fila offline de escrita, optimistic UI, consistência distribuída, resistência a ataque real e promessa de CWV de campo. Cada item mantém dono e próximo comando, como manda `../AIOA-thesis/tese/25-limites-e-verificacao-humana.md`.

## 4. Contrato de prova

```text
auy gen --check                      # manifesto de assets e regras byte-idênticos
auy test module=<id> --edge          # fixtures: If-None-Match, HEAD, porta falha, relógio lento, sessão variada
auy verify module=<id> --strict      # gates em ordem fixa, após teste de remoção
auy measure --target <triple>        # binário, deps, cold start, p50/p95 e runner declarado
```

`--edge` e `--target` são sinais propostos, não verbos existentes. As asserções exigidas são: `304` não executa caso de uso; resposta com sessão diferente não compartilha cache; ETag é idêntico entre duas execuções de `gen --check`; todo asset referenciado tem entrada no manifesto; nenhuma requisição executa transformação de imagem ou compressão em runtime.

## 5. O que não vira mecanismo

- Router próprio, `Response` próprio ou DSL de cache: o adaptador já projeta operação em rota e regras.
- Campo `offline.*`, `security.*` ou `a11y.*`: degradação e confiança nascem no contrato e no gerador.
- Segunda tabela de configuração de CDN: o manifesto gerado é a única fonte; o provedor é feature do adaptador.
- `CacheKey` escrita em código de UI ou parâmetro de URL: chave é derivada, não escolhida pelo chamador.
- Minifier em runtime, purge manual como contrato e publicação de benchmarks alheios.

## 6. Perguntas abertas do debate

| Pergunta | Recomendação | Tradeoff | Evidência que fecha |
|---|---|---|---|
| Qual CDN atendemos primeiro? | Adaptador genérico de cabeçalhos + manifesto; um provedor por feature, traduzindo o mesmo artefato | Cada feature adiciona CI, mas nenhuma adiciona verdade | `auy measure` com o provedor real e diff de regras geradas |
| `shared` deve ser opt-in ou default? | Opt-in com ADR que prova ausência de PII e sessão | Menos hit rate de CDN; mais segurança por default | Teste com sessão variada provando que nenhum dado privado entra em cache |
| Quais variantes e compressões entram no build? | AVIF/WebP/JPEG nas larguras já listadas em J6, mais `.br` e `.gz` | Build mais lento e artefatos maiores; zero custo por requisição | Tempo de build e bytes do manifesto medidos antes/depois |
| Como tratar assinatura de manifesto? | `sha256` das entradas no próprio manifesto; `auy gen --check` compara bytes | Hash não é integridade adversária sem chave; não prometer assinatura criptográfica | ADR com ameaça nomeada e comando de verificação |
| Single-writer por agregado é suficiente? | Sim para a primeira versão; multi-master só com ADR e gatilho medido | Escrita remota paga RTT; evita motor de consistência no framework | Medição de latência de escrita cross-region e incidentes de conflito |
