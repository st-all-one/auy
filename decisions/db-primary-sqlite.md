# db-primary-sqlite — SQLite + SQLx é o referencial primário

## Gatilho
A frente de sistemas precisava escolher um storage para o núcleo mínimo SSR/edge. SurrealDB atrai pela engine multi-modelo e vetorial, mas usa SurrealQL em runtime e licença BSL 1.1; Turso atrai pela compatibilidade SQLite e MVCC, mas ainda não é 1.0 e sua API async não é o driver sobre o qual SQLx faz checagem.

## População afetada
Desenvolvedores que precisam de erro antes da requisição, operadores de instâncias regionais, usuários em rede lenta/hardware antigo e quem responde por licenças e jurisdição de dados.

## Alternativa real
- **SurrealDB como default:** uma engine para documento, grafo e vetores, com permissões nativas; rejeitado como default porque troca checagem em compile time por validação em runtime e introduz BSL 1.1.
- **Turso como default:** MIT, SQLite-compatible, MVCC e CDC; rejeitado como default porque o projeto ainda caminha para 1.0 e a checagem `query!` do SQLx não é automaticamente válida sobre o engine async da Turso.
- **Postgres remoto como default:** maduro e robusto; rejeitado porque exige serviço separado, contrariando o produto perto do usuário.

## Escolha
SQLite com [`sqlx`](https://docs.rs/sqlx/latest/sqlx/) é o referencial primário: `query!`/`query_as!` checam SQL e tipos no build, `:memory:` dá determinismo em teste e `.sqlx` versionado preserva o build sem banco vivo. `db-auy` possui o contrato (`QuerySpec`, `Tx`, `RecordRef`, `StoreError`) e nunca um ORM. Vetores entram por [`sqlite-vec`](https://github.com/asg017/sqlite-vec). SurrealDB e Turso ficam como adaptadores opcionais, atrás da mesma porta, com ADR própria para cada ativação.

## Consequência
O projeto perde grafo, permissões de storage e busca híbrida nativos no default; ganha checagem em compile time, ausência de servidor no caminho comum, golden determinístico e licença de domínio público. Sincronização multi-região deixa de ser implícita: é efeito consequente, com região dona por agregado e `dry-run`/diff. Antes de habilitar Turso, é preciso provar que a estratégia de checagem do SQLx continua válida sobre o engine escolhido.

## Gatilho de reavaliação
Necessidade medida de grafo ou busca híbrida; Turso 1.0 com compatibilidade comprovada de checagem; incidentes de conflito de sync que exijam engine com MVCC; ou mudança de licença do SQLx/SQLite que invalide a premissa.
