# MANIFEST — samples byte-idênticos

Cada linha: `sample | origem | por que é crítico`. O hash é SHA-256 do arquivo baixado; `docs/ref/verificar.py` confere o hash e, com `--online`, refaz o download e compara bytes com `cmp`. Nunca edite um sample.

| sample | origem | hash SHA-256 | por que é crítico |
|---|---|---|---|
| `hono-context.md` | `https://raw.githubusercontent.com/honojs/website/main/docs/api/context.md` | `44017aa16555dc6184a2d4d2fe22217bd799b3144c771461e5e4ee1843cb196f` | Define `Context` por requisição, `c.set/c.get/c.var`, `c.json/c.html/c.status` — a inspiração principal de ergonomia |
| `hono-best-practices.md` | `https://raw.githubusercontent.com/honojs/website/main/docs/guides/best-practices.md` | `902e7cd93559cbfeaee516d44e73985259ccc013659f0a180baa62220b1f5269` | Mostra validação antes do handler, middleware ao lado do handler e `app.route()` por recurso |
| `topcoat-llms.txt` | `https://raw.githubusercontent.com/tokio-rs/topcoat/main/llms.txt` | `d9464a7cc9c547aff5d32c47fe914acc7bd0b141c1ad93f67bb97d370b05c805` | Índice normativo de `Cx`, roteamento por módulo, `href!`, `#[memoize]`, sessão e runtime |
| `leptos-server-functions.md` | `https://raw.githubusercontent.com/leptos-rs/book/main/src/server/25_server_functions.md` | `db3e05224bb741d5ad0bbf902b79d2900b2f382738fe4bb42f789556988a164b` | Prova que `#[server]` é API pública gerada e co-localização por feature, não mágica de segurança |
| `laravel-validation.md` | `https://raw.githubusercontent.com/laravel/rust-framework/0.x/docs/validation.md` | `981cd064bbef4e434ef2ff5fce362e0fc7a9e36ad0a3761fbcfb61c9a76cd358` | Mostra validação e autorização declaradas no input antes do handler e campos não declarados ignorados |

Fontes adicionais citadas por `URL:linha` sem sample local (páginas dinâmicas ou índices): `https://hono.dev/docs`, `https://hono.dev/docs/api/routing`, `https://hono.dev/docs/guides/rpc`, `https://hono.dev/docs/concepts/middleware`, `https://hono.dev/docs/concepts/stacks`, `https://book.leptos.dev/`, `https://laravel.com/rust`, `https://laravel.com/blog/introducing-laravel-for-rust`, `https://docs.rs/laravel-rust/latest/laravel/`, `https://tokio.rs/blog/2026-07-22-announcing-topcoat`, `https://docs.rs/topcoat/latest/topcoat`. Para estas, o contrato de citação continua `URL:linha` lido via leitor de texto; numeração pode mudar entre fetchs e está marcada como tal.
