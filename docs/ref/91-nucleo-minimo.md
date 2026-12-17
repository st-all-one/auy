# 91 — Núcleo mínimo verificado

Este arquivo fecha o dossiê. Ele não acrescenta referência: transforma o que foi lido em um recorte testável contra os artefatos do `auy`.

## 1. Lacunas do próprio dossiê

| Lacuna | Por que não foi testada | Como volta ao dossiê |
|---|---|---|
| Inferência de tipos em projeto grande | Nenhum benchmark com agentes em contexto limpo | `agent-measure/1` com `ctx_bytes`, voltas e `correct_decisions` |
| Custo de `href!`/`app.route`/`path!` quando a rota muda | Somente APIs lidas, não medidas | contar arquivos abertos e voltas até a primeira edição correta |
| Compatibilidade real de `Partial`/`Swap` com os quatro modelos de interação | html-auy modela, mas não foi integrado | teste e2e sem JavaScript + `sniff` na resposta parcial |
| Sessão com hash de token em cada referência | Topcoat e Laravel Rust descrevem; não há implementação no `auy` | fake determinístico de `Session` com troca e falha simulada |
| Números de performance das referências | São afirmações internas, não medições reproduzidas | não publicar; usar `auy measure` com runner declarado |

## 2. Contrato por artefato-alvo

| Superfície do desenvolvedor | Dado exibido | Interação real | Exigência de modelo |
|---|---|---|---|
| Rota | Nome da operação e parâmetros tipados | Chamada GET/POST, link interno, 404/405 | Uma tabela `operations`; rota é projeção, não fonte |
| Contexto da requisição | `lang`, `dir`, movimento, contraste, escala, usuário | Leitura no handler antes da primeira pintura | Um `RequestContext` imutável resolvido no root |
| Entrada validada | Campos do caso de uso e quem pode submetê-los | Submissão de formulário ou chamada CLI | Um `Input` por operação, validado no adaptador antes do caso de uso |
| Autenticação | Estado no `SemanticNode` (`locked`, `expired`, `logged-out`) | Login por pelo menos dois meios, recuperação | Uma porta `Session`, uma política declarada por operação, token em hash |
| Documento HTML | `Page`, `Markup`, `SemanticNode` | Teclado, ponteiro, voz, CLI projetam a mesma operação | `html-auy` como único emissor; `semantic` como base |
| Folha CSS | Tokens, camadas, baseline `a11y` | Pintura medida no navegador | `css-auy` como único emissor; `audit::document` no CI |
| Erro | `code`, `message`, `reproduce`, `hint?`, `retryable?` | Correção em uma edição, sem segredo repetido | Um envelope, uma tabela de status, `lang` no nó semântico |
| Prova | Golden semântico e gates em ordem fixa | `auy verify module=X` verde duas vezes | Um comando, sidecar de oito chaves, teste de remoção por gate |

Oito artefatos, um núcleo. Nenhum exige modelo próprio além de `Operation`, `RequestContext`, `Artifact` e `Verify`.

## 3. Modelo escolhido

**`Operation + RequestContext + Artifact + Verify`**: a operação nomeia o que pode acontecer; o contexto torna o request determinístico; o artefato é HTML ou CSS como bytes canônicos; o verify prova os três. Tudo o resto é adaptador.

Rejeitados explicitamente:

| Alternativa | Por que não |
|---|---|
| Router próprio com DSL de rotas | Segunda verdade ao lado da tabela `operations` |
| `Context` mutável estilo `c.set/c.get` como autoridade | Contrato dá vocabulário, não poder (`../AIOA-thesis/tese/00-resumo-executivo.md:42`) |
| `#[server]` que esconde endpoint público | A própria documentação do Leptos chama isso "syntax sugar for defining a public API" |
| ORM, filas, workflows e Inertia no núcleo | Aumentam o que o consumidor precisa saber antes da regra de negócio |
| Hidratação, ilhas, runtime de expressões | `html-auy` é artefato determinístico, sem VDOM ou estado serializado |
| JSX com HTML cru | Sink cru e segunda sintaxe de HTML |
| `c.always()/app.use()` global como autorização | Ordem de registro não é política; autorização é por requisição |

## 4. Teste de suficiência

1. Onde a operação é declarada? → `operations` + `MODULE.md`.
2. Qual comando a executa? → `auy run op=<id>`.
3. Qual comando prova? → `auy verify module=X`.
4. Como o idioma é decidido? → `RequestContext` no root, antes da pintura.
5. Como o usuário chega ao handler? → política declarada na operação + adaptador valida.
6. Como um POST inválido falha? → validação no adaptador, `422`, `FieldState` e foco no primeiro campo.
7. Como um link interno é gerado? → construtor tipado a partir da operação, nunca string solta.
8. Como o CSS entra sem `<style>`? → `Assets`/`<link>` e `Composition` com `a11y` por último.
9. Como uma resposta parcial é feita? → `Partial`/`Swap` do html-auy, escolhidos pelo adaptador.
10. Como um efeito consequente é autorizado? → operação declarada, `dry-run`, diff e confirmação.
11. Como um erro sem segredo chega à pessoa? → envelope redigido + `SemanticNode` com `lang`.
12. Como um módulo lê dado alheio? → contrato publicado ou view publicada, nunca tabela.
13. Como um `kind` novo sem projetor falha? → `semantic.exhaustive`.
14. Como o golden muda? → `auy gen`, ADR ligada ao diff, sidecar de oito chaves.
15. Quem fica de fora se o gate sair? → resposta no diff; sem resposta, o gate sai.
16. Como a página nasce minificada? → bytes canônicos do `html-auy` e do `css-auy` com `auy gen --check`; nunca minifier em runtime.
17. Como o HTML deixa de expor infraestrutura? → golden sem build id, sessão, nonce e comentário; sem remover `for` ou `@id`.
18. Como o SEO é gerado? → `SemanticNode` + `ShellData` + `JsonLd::try_graph`; sitemap e robots pelo registro de operações.
19. Como a imagem de 2k chega ao celular? → derivados AVIF/WebP/JPEG no build e `<picture>`/`SrcSet`/`Sizes` tipados; nunca redimensionamento por request.
20. Como uma lacuna dos crates vira bloqueio? → item em `docs/design/02-limitacoes-upstream.md`; gate fica `bloqueado`; sem workaround no `auy`.

Nenhuma pergunta exige coluna ou crate novo no `auy`; lacunas nos crates de origem são tratadas em `docs/design/02-limitacoes-upstream.md`.

As perguntas de CDN e instâncias regionais não alteram este recorte: são respondidas em [`03-cdn-e-edge.md`](../design/03-cdn-e-edge.md) com o mesmo modelo (`Operation`, `RequestContext`, `Artifact`, `Verify`). A única extensão proposta é `public.cache` no manifesto do módulo, com ADR [`decisions/K-public-cache.md`](../decisions/K-public-cache.md) ligada ao diff; ela não cria tabela, crate ou projeção nova.

## 5. Orçamento da spec

Cinco artefatos com dono, não documentos infinitos:

1. `docs/design/00-rascunho-de-decisoes.md` — inventário de decisões do framework.
2. `docs/design/01-o-que-o-framework-resolve.md` — trabalhos do desenvolvedor e decisões de ergonomia.
3. `docs/ref/00-quatro-referencias.md` — dossiê auditável das quatro referências.
4. `MODULE.md` por crate publicado — manifesto, não README paralelo.
5. `decisions/<id>.md` — uma página por gatilho, anexada ao diff.

Este arquivo (`91`) é o fechamento, não um sexto documento de verdade. Derivados (`index.json`, golden, samples gerados) não são editados à mão; samples de referência são byte-idênticos e fiscalizados por `verificar.py`.
