# K11-sri-external — integrity é contrato de camada, não atributo de UI

## Gatilho
`Asset::external_*` do `html-auy` emitia `<link>` e `<script>` sem `integrity` e sem `crossorigin`, e `Integrity::parse` validava apenas o alfabeto base64. Sem CORS, o navegador trata o recurso como opaco e nunca verifica o SRI; o hash no nome do arquivo não serve como `integrity`.

## População afetada
Usuários servidos por CDN ou por região distante, pessoas em rede lenta ou hardware antigo (um bytes trocado falha silenciosamente), operadores de CDN e consumidores que antes precisavam escrever o digest à mão.

## Alternativa real
Deixar o SRI como decisão manual do consumidor: mais flexível, mas cria segunda verdade e aceita digest desatualizado detectado só em runtime. Usar o hash do nome do arquivo foi rejeitado por escopo diferente. Calcular sha384 dentro dos crates foi rejeitado em D45: dependência de cripto em árvore `no_std` e risco de mudar bytes canônicos.

## Escolha
`css-auy` garante bytes canônicos sem digest próprio. `auy gen` calcula `sha384` dos bytes finais e grava `integrity`/`crossorigin` no manifesto. `html-auy` carrega ambos em `Asset`, exige os dois nos construtores `external_*` e oferece `with_integrity` para opt-in em asset interno. `Integrity::parse` valida comprimento e padding por algoritmo. O gate `sri.external` é proposto, não ativo: entra em `verify` somente com teste de remoção e medição antes/depois.

## Consequência
A assinatura pública dos construtores externos muda: quebra em `0.x` exige minor e ADR anexada (`0013-sri-em-assets.md` no crate). Até `auy gen` existir, a constante `SRI_FROM_BUILD` é gerada no build do consumidor e precisa acompanhar o artefato. `CrossOrigin::UseCredentials` exige origem explícita e `Access-Control-Allow-Credentials: true`; com `Access-Control-Allow-Origin: *` o SRI não é verificado. A prova `auy gen --check` sobre manifesto com `integrity` fica pendente até o gerador existir.

## Gatilho de reavaliação
Gerador `auy gen` implementado, incidente de digest desatualizado, ou medição mostrando que o gate `sri.external` não muda diff, erro ou custo no teste de remoção.
