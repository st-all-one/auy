# K-public-cache — cache compartilhado é opt-in e derivado do contrato

## Gatilho
`RequestContext` carrega `lang`, direção, movimento, contraste, escala, meio e sessão. `Vary` por idioma/preferências, definido em C5, não distingue resposta pública de resposta personalizada; uma CDN compartilhada poderia guardar dado de uma pessoa e entregá-lo a outra.

## População afetada
Usuários em regiões remotas ou rede lenta, que ganham com hit de CDN; usuários com dado sensível, que perdem se o cache vazar; operadores de CDN e desenvolvedores, que hoje precisariam escrever regra de cache à mão.

## Alternativa real
Derivar "cacheável" de `GET` é barato, mas inseguro: uma leitura pode conter dado pessoal. Marcar tudo como `no-store` é seguro, mas elimina o benefício de CDN para conteúdo público.

## Escolha
A operação declara `public.cache: shared|private|none` no manifesto do módulo. Leitura nasce `private`, comando nasce `none`, e `shared` só entra com ADR que prova ausência de sessão e PII na resposta. `CacheKey` e `Vary` são derivadas no adaptador a partir da parte pública do contexto; a decisão (`miss`, `revalidated`, `hit`) aparece na projeção `trace`, sem `kind` novo.

## Consequência
Menos hit rate de CDN enquanto `shared` não for provado. Nenhuma regex, TTL ou lista de bypass vive no projeto do consumidor. O campo `public.cache` é a única extensão do manifesto proposta pela frente K; nenhuma tabela, crate ou projeção nova é criada. O gate correspondente entra em `verify` somente após teste de remoção.

## Gatilho de reavaliação
Medição mostrar hit rate abaixo do orçamento com o default `private`, ou surgir requisito de personalização que force separar conteúdo público de conteúdo por pessoa.
