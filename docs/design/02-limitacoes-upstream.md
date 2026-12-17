# Limitações upstream — o que precisa mudar em `html-auy` e `css-auy`

## 0. Regra de fronteira

Quando o DoD de entrega exige uma capacidade que o vocabulário tipado dos crates ainda não tem, a
resposta é **atualizar o crate**, não contornar a limitação dentro do `auy`. Um item pendente aqui
mantém o gate correspondente em `bloqueado`; ele não é aprovado por workaround, markup cru, script
inline ou string livre no consumidor. A tese diz que quando um achado muda fronteira ele volta ao
contrato e ao gerador, não para um relatório separado — este documento é o índice da fronteira, e a
mudança real acontece em `spec/`, `docs/design/` e testes do crate de origem.

## 1. Lacunas encontradas

| ID | Limite observado | Evidência | Impacto no DoD | Mudança necessária no crate | Verificação | Estado |
|---|---|---|---|---|---|---|
| U1 | PWA tipada incompleta: `theme-color`, `apple-mobile-web-app-capable`, ícones 192/512 com `purpose` e referência ao `/sw.js` são roadmap, não API | `../html-auy/docs/design/07-js-e-assets.md:230-242` e `../html-auy/docs/design/26-d29-consumidor.md:96` | J8, PWA instalável e mobile-first | `html-auy`: `ShellData::pwa(Pwa)` com `theme_color`/`background_color` derivados de token, dois `<meta name="theme-color">` light e dark nessa ordem, `apple-mobile-web-app-capable` no enum de `meta.name`, `Icon { sizes, purpose }` com `purpose` ∈ `any`, `maskable`, `monochrome`, e referência tipada ao service worker em URL fixa com `no-cache` + ETag | golden com os dois `meta` na ordem; teste reprova ícone `maskable` sem `purpose` e `/sw.js` hasheado | `fechado nos crates` (ADR 0015 em `html-auy`); prova com `auy gen --check` pendente até o gerador existir |
| U2 | Não existe affordance tipada de instalação: `<install>` ausente da spec e script inline executável é proibido | `../html-auy/spec/elements.toml:235-243` e `../html-auy/docs/design/07-js-e-assets.md:252-256` | J8, instalação com consentimento do navegador e acessível | `html-auy`: elemento `install` ou projeção `Pwa::install()` que emite `<install>` quando suportado e `<button>` nativo com `aria-disabled` e `role="status"` como fallback; a chamada a `navigator.install()` deve vir de módulo hasheado do próprio crate, nunca de string no consumidor | teste de suporte detectado antes de exibir; teste de ativação dentro do handler de clique; teste de fallback oculto em navegador sem suporte | `bloqueado por decisão`: ADR 0016 em `html-auy` registra o conflito com as regras duras; sem `<install>`, script inline ou workaround |
| U3 | `source.type` e `media_source.type` são MIME livre; não há enum de formato de imagem ou áudio | `../html-auy/spec/elements.toml:1067-1070` e `../html-auy/docs/design/02-tipos-e-contextos.md:42` | J6 e J9, derivados AVIF/WebP/JPEG/Opus sem string solta | `html-auy`: `enum ImageFormat { Avif, WebP, Jpeg }` com `mime()`, `enum AudioFormat { Opus, Mp4Aac }` e construtores tipados em `Variant`/`MediaSource`; `srcset` continua gerado por `SrcSet::from_variants` | golden com `<source type="image/avif">`; formato desconhecido falha na compilação, não no runtime | `fechado nos crates` (ADR 0014 em `html-auy`) |
| U4 | `robots` é aceito como texto livre em `meta.name`, sem enum de diretivas | `../html-auy/spec/elements.toml:1063` | J5, SEO honesto e `noindex` em rascunho | `html-auy`: `enum RobotsDirective { Index, NoIndex, Follow, NoFollow, NoArchive }` projetado por `ShellData::robots(...)`; conteúdo de `meta name="robots"` deixa de ser string arbitrária | teste de golden com `noindex`; teste de diretiva inválida reprovada | `fechado nos crates` (ADR 0014 em `html-auy`) |
| U5 | `integrity` não chegava a `link`/`script`: `Asset` externo não carregava SRI/CORS e `Integrity::parse` validava só o alfabeto | `../html-auy/crates/html-auy/src/shell.rs` · `../html-auy/crates/html-auy/src/value/integrity.rs` · `docs/design/03-cdn-e-edge.md:90-96` | K11, CDN em origem cruzada, gate `sri.external` | `html-auy`: `Asset` com `Integrity`/`CrossOrigin`, construtores `external_*` exigem ambos, `with_integrity` para asset interno e digest com comprimento/padding canônicos; `css-auy`: D45 mantém bytes canônicos e não calcula digest | testes de emissão e validação em `tests/page.rs`, `tests/hints.rs` e `tests/values.rs`; `repo verify module=html-auy --strict`; prova com `auy gen --check` pendente até o gerador existir | fechado nos crates; gate `sri.external` segue proposto no framework até teste de remoção |

## 2. O que não é limitação dos crates — verificado, não assumido

- **Minificação**: `html-auy` já emite bytes canônicos e proíbe minificar em runtime
  (`../html-auy/docs/design/09-desempenho-e-cache.md:37-40`,
  `../html-auy/docs/design/13-decisoes.md:156`); `css-auy` emite uma folha canônica sem comentários
  (`../css-auy/docs/design/04-determinismo.md:18,38`).
- **Anonimização de infraestrutura**: build id, sessão, nonce e `data-version` já são proibidos na
  página (`../html-auy/docs/design/09-desempenho-e-cache.md:34-36`).
- **SEO de cabeçalho**: ordem fixa do `<head>`, `canonical`, `hreflang` absoluto, Open Graph,
  manifest e `JsonLd::try_graph` já existem
  (`../html-auy/docs/design/06-shell-e-tema.md:48-59`,
  `../html-auy/docs/design/02-tipos-e-contextos.md:50`).
- **Imagem responsiva**: `picture`, `source` com `srcset`/`sizes`, `img.fetchpriority`, `width` e
  `height` já são tipados e validados
  (`../html-auy/spec/elements.toml:547-575`).
- **Acessibilidade de mídia**: `Alt`, `track` com `kind` e `srclang`, `video` com legendas
  obrigatórias já existem (`../html-auy/spec/elements.toml:586-610`).
- **Sitemap e robots.txt** são artefatos HTTP do registro de operações do `auy`, não vocabulário de
  HTML; não entram como pendência dos crates.

## 3. Critério de fechamento

Um item sai da tabela apenas quando a mudança estiver no crate de origem com spec, golden e teste
que prova a nova invariante. O `auy` referencia a capacidade publicada; ele não reimplementa,
não injeta markup cru e não adiciona `data-*` para compensar. Enquanto U1 e U2 estiverem abertos,
o gate `delivery.pwa` permanece `bloqueado` e nenhum projeto é marcado como entregue.
